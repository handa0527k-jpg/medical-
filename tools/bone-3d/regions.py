# Build highlight regions for terms that are areas / lines / openings -> region_{unit}.json
import sys,json,numpy as np,trimesh
sys.path.insert(0,'.')
from rgeo import load,smooth_project,enc
from scipy.sparse.csgraph import connected_components
from scipy.ndimage import label as cclabel
from scipy.spatial import cKDTree
import os; ROOT=os.environ.get('B3ROOT','./')
U=sys.argv[1]
meta,B=load(U);S=meta['s'];mm=lambda v:np.asarray(v,float)/S
TJ=json.load(open(ROOT+'site/terms.json'))[U]['terms']
PIN={};PINB={}
for t in TJ:
    if t['k']=='p':PIN.setdefault(t['t'],(t['b'],np.array(t['p'])));PINB[(t['t'],t['b'])]=np.array(t['p'])
def pin(t):
    if '@' in t:a,b=t.split('@');return PINB[(a,b)]
    return PIN[t][1]
def pb(t):
    if '@' in t:return t.split('@')[1]
    return PIN[t][0]
X=np.array([1.,0,0]);Y=np.array([0,1.,0]);Z=np.array([0,0,1.])
nz=lambda v:np.asarray(v,float)/np.linalg.norm(v)

class R:
    def __init__(s,m=None,l=None,f=None,x=None):s.m=m or {};s.l=l or [];s.f=f or [];s.x=x or []
    def __or__(a,b):
        m=dict(a.m)
        for k,v in b.m.items():m[k]=m[k]|v if k in m else v
        return R(m,a.l+b.l,a.f+b.f,a.x+b.x)
    def __and__(a,b):return R({k:a.m[k]&b.m[k] for k in a.m if k in b.m},a.l,a.f,a.x)
    def __sub__(a,b):return R({k:(a.m[k]&~b.m[k]) if k in b.m else a.m[k] for k in a.m},a.l,a.f,a.x)

def ptof(p):return pin(p) if isinstance(p,str) else np.asarray(p,float)
def normal_at(b,p):i,_=B[b].near(p,6);n=B[b].N[i].sum(0);return nz(n)
def disc(t,r,cone=None,b=None,p=None,axis=None):
    b=b or pb(t);p=ptof(p if p is not None else t);bo=B[b]
    D=bo.geo(p,mm(r));m=D<=mm(r)
    i,_=bo.near(p,3);m[i]=True
    if cone is not None:
        n=nz(axis) if axis is not None else normal_at(b,p);m&=bo.N@n>=np.cos(np.radians(cone))
    return R({b:m})
def sph(p,r,bones,cone=None,axis=None):
    p=ptof(p);out={}
    for b in bones:
        bo=B[b];m=np.linalg.norm(bo.W-p,axis=1)<=mm(r)
        if cone is not None:m&=bo.N@nz(axis)>=np.cos(np.radians(cone))
        if m.any():out[b]=m
    return R(out)
def whole(bones):return R({b:np.ones(len(B[b].W),bool) for b in bones})
def where(bones,fn):
    out={}
    for b in bones:
        bo=B[b];m=fn(bo.W*S,bo.N)
        if m.any():out[b]=m
    return R(out)
def pca(b):
    W=B[b].W;c=W.mean(0);_,_,vt=np.linalg.svd(W-c,full_matrices=False);a=vt[0];t=(W-c)@a;return c,a,t
def axband(b,ref,lo,hi):
    c,a,t=pca(b);r=(ptof(ref)-c)@a
    f=(t-t.min())/(t.max()-t.min())
    if r<(t.min()+t.max())/2:pass
    else:f=1-f
    return R({b:(f>=lo)&(f<=hi)})
def slab(b,p,w,axis=None):
    c,a,t=pca(b);a=nz(axis) if axis is not None else a;p=ptof(p)
    return R({b:np.abs((B[b].W-p)@a)<=mm(w)})
def ring(b,p,r,w):
    D=B[b].geo(ptof(p),mm(r+w));return R({b:(D>=mm(r-w))&(D<=mm(r+w))})
def voronoi(b,seeds):
    names=list(seeds);D=np.stack([B[b].geo(np.array([ptof(q) for q in seeds[n]])) for n in names],1);lab=D.argmin(1)
    return {n:R({b:lab==i}) for i,n in enumerate(names)}
def suture(a,b,w):
    out={}
    for x,y in ((a,b),(b,a)):
        d,_=B[y].kd.query(B[x].W);out[x]=d<=mm(w)
    return R(out)
def line(pts,bones=None,smooth=2):
    bones=[B[k] for k in (bones or B)];P=smooth_project(np.array(pts),bones,it=smooth)
    return R(l=[P])
def gpath(b,pts,smooth=2):
    pts=[ptof(p) for p in pts];P=[]
    for a,c in zip(pts[:-1],pts[1:]):
        seg=B[b].path(a,c);P+=list(seg if not P else seg[1:])
    return line(P,[b],smooth)
def ridge(b,a,c,d,near=15,n=24,lo=0,hi=1,smooth=1,avg=2):
    a=ptof(a);c=ptof(c);d=nz(d);W=B[b].W;ax=c-a;L=np.linalg.norm(ax);u=ax/L
    t=(W-a)@u/L;perp=np.linalg.norm((W-a)-np.outer(t*L,u),axis=1)
    P=[]
    for k in np.linspace(lo,hi,n):
        m=(np.abs(t-k)<=(hi-lo)/n*.75)&(perp<=mm(near))
        if m.any():i=np.nonzero(m)[0][np.argmax(W[m]@d)];P.append(W[i])
    P=np.array(P)
    for _ in range(avg):
        if len(P)>2:P=np.vstack([P[:1],(P[:-2]+P[1:-1]+P[2:])/3,P[-1:]])
    return line(P,[b],smooth)
def section(b,p,n,maxd,closed=True):
    p=ptof(p);n=nz(n);segs=trimesh.intersections.mesh_plane(B[b].tm,n,p)
    if not len(segs):return R()
    mid=segs.mean(1);segs=segs[np.linalg.norm(mid-p,axis=1)<=mm(maxd)]
    pts=segs.reshape(-1,3);u=nz(np.cross(n,[0.3,1,0.2]));v=np.cross(n,u);c=pts.mean(0)
    ang=np.arctan2((pts-c)@v,(pts-c)@u);o=np.argsort(ang);P=pts[o]
    P=P[::max(1,len(P)//60)]
    if closed:P=np.vstack([P,P[:1]])
    return R(l=[P])
def ray(p,d,bones=None):
    best=None
    for k in (bones or B):
        loc,_,_=B[k].tm.ray.intersects_location([p],[d])
        if len(loc):
            t=(loc-p)@d;j=np.argmin(t)
            if best is None or t[j]<best[0]:best=(t[j],loc[j],k)
    return best
def opening(c,d,u,R_,thr,bones,step=.8,band=True,fill=True,pick_center=None,close=0,amax=None):
    # rays along d over a square window centred at c (mm); aperture = no hit or hit deeper than thr (mm beyond c)
    c=mm(c);d=nz(d);u=nz(u-np.dot(u,d)*d);v=np.cross(d,u);bones=bones
    n=int(2*R_/step)+1;g=np.linspace(-R_,R_,n)
    O=[];idx=[]
    for i,a in enumerate(g):
        for j,bb in enumerate(g):O.append(c+mm(a)*u+mm(bb)*v-d*mm(150));idx.append((i,j))
    O=np.array(O);Dd=np.tile(d,(len(O),1));H=np.full(len(O),np.inf);P=np.zeros((len(O),3))
    for k in bones:
        loc,ri,_=B[k].tm.ray.intersects_location(O,Dd,multiple_hits=False)
        for p,r in zip(loc,ri):
            t=(p-O[r])@d
            if t<H[r]:H[r]=t;P[r]=p
    depth=(H-mm(150))*S   # mm beyond centre plane
    ap=(depth>thr).reshape(n,n)
    if amax is not None:ap[g>amax,:]=False
    if close:
        from scipy.ndimage import binary_closing
        ap=~binary_closing(~ap,iterations=close)
    lab,_=cclabel(ap);ci=lab[n//2,n//2]
    if ci==0:
        # nearest aperture cell to centre
        ii=np.argwhere(ap);k=np.argmin(((ii-n//2)**2).sum(1));ci=lab[tuple(ii[k])]
    comp=lab==ci
    edge=np.zeros_like(comp)
    for sh in ((1,0),(-1,0),(0,1),(0,-1)):edge|=np.roll(comp,sh,axis=(0,1))&~comp
    E=np.argwhere(edge);Pts=P.reshape(n,n,3)[E[:,0],E[:,1]];ok=np.isfinite(depth.reshape(n,n)[E[:,0],E[:,1]])
    Pts=Pts[ok];E=E[ok]
    cc=np.argwhere(comp).mean(0)
    ang=np.arctan2(E[:,1]-cc[1],E[:,0]-cc[0])
    loop=[]
    for k in np.linspace(-np.pi,np.pi,73)[:-1]:
        m=np.abs(((ang-k+np.pi)%(2*np.pi))-np.pi)<np.pi/72*1.5
        if m.any():
            dd=((E[m]-cc)**2).sum(1);loop.append(Pts[m][np.argmin(dd)])
    loop=np.array(loop)
    # light smoothing (circular)
    L=(np.roll(loop,1,0)+2*loop+np.roll(loop,-1,0))/4
    out=R()
    if band:out.l=[np.vstack([L,L[:1]])]
    if fill:out.f=[L]
    return out

REG={}
def put(t,r):REG[t]=r

# ======================================================================= lower
if U=='lower':
    H='hipR'
    put('寛骨臼',disc('寛骨臼',30,cone=75))
    put('寛骨臼窩',disc('寛骨臼窩',12,cone=60))
    put('寛骨臼切痕',disc('寛骨臼切痕',9))
    put('月状面',disc('寛骨臼',28,cone=75)-disc('寛骨臼窩',13)-disc('寛骨臼切痕',10))
    # ilium / ischium / pubis by geodesic voronoi
    V=voronoi(H,{'il':['腸骨翼','腸骨体','上前腸骨棘','上後腸骨棘','腸骨稜','腸骨窩'],'is':['坐骨体','坐骨結節','坐骨棘'],'pu':['恥骨体','恥骨上枝','恥骨結節','恥骨結合面']})
    put('腸骨',V['il']);put('坐骨',V['is']);put('恥骨',V['pu'])
    put('腸骨体',V['il']&disc('寛骨臼',45));put('腸骨翼',V['il']-disc('寛骨臼',45))
    put('坐骨体',V['is']&disc('寛骨臼',42));put('坐骨枝',V['is']-disc('寛骨臼',42)-disc('坐骨結節',22))
    put('恥骨体',V['pu']&(disc('恥骨結合面',30)));put('恥骨上枝',V['pu']-disc('恥骨結合面',30)-disc('恥骨下枝',25))
    put('恥骨下枝',(V['pu']&disc('恥骨下枝',30))-disc('恥骨結合面',18))
    lat=normal_at(H,pin('殿筋面'));med=normal_at(H,pin('腸骨窩'))
    put('殿筋面',(V['il']-disc('寛骨臼',45))&where([H],lambda W,N:N@lat>0.35))
    put('腸骨窩',(V['il']-disc('寛骨臼',45))&where([H],lambda W,N:N@med>0.35)-disc('耳状面',25))
    put('耳状面',disc('耳状面',24,cone=55))
    put('閉鎖孔',opening(pin('閉鎖孔')*S,lat,Y,45,6,[H]))
    put('腸骨稜',ridge(H,'上後腸骨棘','上前腸骨棘',Y,near=60,lo=-.05,hi=1.05))
    put('坐骨結節',disc('坐骨結節',20));put('坐骨棘',disc('坐骨棘',8));put('上前腸骨棘',disc('上前腸骨棘',9))
    put('下前腸骨棘',disc('下前腸骨棘',9));put('上後腸骨棘',disc('上後腸骨棘',9));put('恥骨結節',disc('恥骨結節',7))
    put('大坐骨切痕',disc('大坐骨切痕',18));put('恥骨結合面',disc('恥骨結合面',16,cone=60))
    put('仙骨',whole(['sacrum']));put('岬角',disc('岬角',10))
    # symphysis: both pubic symphyseal surfaces
    pR=pin('恥骨結合面');pL=pR*np.array([-1,1,1])
    put('恥骨結合',disc(None,16,b='hipR',p=pR,cone=60)|disc(None,16,b='hipL',p=pL,cone=60,axis=-normal_at('hipR',pR)*np.array([-1,1,1])))
    # pelvic inlet: plane through promontory & top of symphysis, containing X
    Pp=pin('岬角');Sy=pin('恥骨結合');top=B['hipR'].W[np.argmax(np.where(np.abs(B['hipR'].W[:,0]-pR[0])<mm(6),B['hipR'].W@nz([0,1,.3]),-9))]
    Sy=np.array([0,top[1],top[2]]);ctr=(Pp+Sy)/2;ps=nz(Sy-Pp);nin=nz(np.cross(X,ps))
    if nin[1]<0:nin=-nin
    put('骨盤上口',opening(ctr*S,-nin,ps,130,25,['hipR','hipL','sacrum'],step=1.2,close=6))
    inl=REG['骨盤上口'].l[0]
    put('分界線',R(l=[inl]))
    # pelvic outlet polygon: symphysis bottom -> rami -> tuberosities -> sacral apex
    W=B['hipR'].W;sb=W[np.argmin(np.where(np.linalg.norm(W-pR,axis=1)<mm(25),W[:,1],9))]
    sbm=np.array([0,sb[1],sb[2]]);tub=pin('坐骨結節');tubL=tub*np.array([-1,1,1])
    sw=B['sacrum'].W;apex=sw[np.argmin(sw[:,1]+0.3*sw[:,2])]
    rR=B['hipR'].path(sb,tub);rL=B['hipL'].path(sb*np.array([-1,1,1]),tubL)
    poly=np.vstack([[sbm],rR,[apex],rL[::-1],[sbm]])
    put('骨盤下口',R(l=[smooth_project(rR,[B['hipR']],1),smooth_project(rL,[B['hipL']],1)],f=[poly[:-1]]))
    # subpubic angle: inferior rami from symphysis bottom
    aR=rR[:max(3,int(len(rR)*.6))];aL=rL[:max(3,int(len(rL)*.6))]
    put('恥骨下角',R(l=[smooth_project(aR,[B['hipR']],1),smooth_project(aL,[B['hipL']],1)],f=[np.vstack([[sbm],aR[1:],aL[::-1][:-1]])]))
    # greater / lesser pelvis: inner walls above / below inlet plane
    pc=ctr
    def inner(W,N):return ((pc*S-W)*N).sum(1)>0
    fosR=REG['腸骨窩'].m[H];mir=B[H].W[fosR]*np.array([-1,1,1]);dL,_=cKDTree(mir).query(B['hipL'].W)
    put('大骨盤',R({H:fosR,'hipL':(dL<mm(16))&(B['hipL'].N[:,0]<-.2)}))
    put('小骨盤',where(['hipR','hipL','sacrum'],lambda W,N:inner(W,N)&(((W-pc*S)@nin)<-2)))
    # lines on hip
    # arcuate line / pecten = parts of the inlet rim lying on ilium / pubis of the right hip
    _,d_,_=trimesh.proximity.closest_point(B[H].tm,inl);_,i_=B[H].kd.query(inl);onH=d_<mm(3)
    ze=pin('寛骨臼')[2]+mm(8);il_=onH&(inl[:,2]<=ze);pu_=onH&(inl[:,2]>ze)&(inl[:,0]<-mm(8))
    arc_=inl[il_];
    if len(arc_):
        e0,e1=arc_[0],arc_[-1];st_=e0 if np.linalg.norm(e0-pin('耳状面'))<np.linalg.norm(e1-pin('耳状面')) else e1
        if st_ is e1:arc_=arc_[::-1]
        pre=gpath(H,['耳状面',st_]).l[0];arc_=np.vstack([pre[len(pre)//3:],arc_])
    put('弓状線',R(l=[arc_]));put('恥骨櫛',R(l=[inl[pu_]]))
    put('殿筋線',disc('殿筋線',10))
    # femur
    F='femur';c,a,t=pca(F);hd=pin('大腿骨頭');
    if (hd-c)@a<0:a=-a                 # a: distal->proximal
    prox=c+a*(t.max());dist_=c-a*(-t.min()) if False else c+a*t.min()
    post=-Z;medv=X*(1 if pin('内側上顆')[0]>c[0] else -1)
    lp=lambda f:dist_+(prox-dist_)*f
    put('大腿骨頭',disc('大腿骨頭',32));put('大腿骨頭窩',disc('大腿骨頭窩',6))
    put('大転子',disc('大転子',24));put('小転子',disc('小転子',13));put('転子窩',disc('転子窩',9))
    asp=ridge(F,lp(.35),lp(.65),post,near=25,n=12,avg=3);put('粗線',asp);am=asp.l[0][len(asp.l[0])//2]
    put('内側唇',gpath(F,[pin('小転子')+mm(-a*14*S/S),am+mm(medv*2),'内転筋結節']))
    put('外側唇',gpath(F,['殿筋粗面',am-mm(medv*2),'外側上顆']))
    put('恥骨筋線',gpath(F,['小転子','恥骨筋線',lp(.66)]))
    put('殿筋粗面',disc('殿筋粗面',16))
    put('内側上顆',disc('内側上顆',14));put('外側上顆',disc('外側上顆',14))
    put('顆間窩',disc('顆間窩',13))
    put('膝窩面',ridge(F,lp(.06),lp(.25),post,near=30) if False else disc('膝窩面',32,cone=55))
    put('膝蓋面',disc('膝蓋面',22,cone=60));put('内転筋結節',disc('内転筋結節',8))
    put('膝蓋骨',whole(['patella']))
    T='tibia';c,a,t=pca(T);top_=pin('顆間隆起')
    if (top_-c)@a<0:a=-a
    tp=lambda f:c+a*t.min()+a*(t.max()-t.min())*f
    put('内果',disc('内果',16));put('外果',disc('外果',16))
    put('内側顆@tibia',disc('内側顆@tibia',26));put('外側顆@tibia',disc('外側顆@tibia',26))
    put('内側顆@femur',disc('内側顆@femur',26));put('外側顆@femur',disc('外側顆@femur',26))
    put('顆間隆起',disc('顆間隆起',11));put('外側顆後面',disc('外側顆後面',10));put('腓骨関節面',disc('腓骨関節面',8))
    put('脛骨粗面',disc('脛骨粗面',16))
    put('脛骨体の前縁',ridge(T,tp(.18),tp(.82),Z,near=20,n=24))
    latv=-medv
    put('骨間縁',ridge(T,tp(.2),tp(.82),latv,near=20,n=24))
    put('ヒラメ筋線',gpath(T,[tp(.83)+mm([latv[0]*12,0,-12]),'ヒラメ筋線',tp(.62)+mm([medv[0]*14,0,-6])]))
    put('内果溝',disc('内果溝',7));put('腓骨切痕',disc('腓骨切痕',15))
    put('外果関節面',disc('外果関節面',11));put('腓骨頭関節面',disc('腓骨頭関節面',8));put('腓骨頭',disc('腓骨頭',18))

# ======================================================================= upper
if U=='upper':
    C='clav'
    put('胸骨端',axband(C,'胸骨端',0,.18));put('肩峰端',axband(C,'肩峰端',0,.18));put('体@clav',axband(C,'胸骨端',.2,.8))
    put('円錐靱帯結節',disc('円錐靱帯結節',7));put('肋鎖靱帯圧痕',disc('肋鎖靱帯圧痕',9))
    put('胸骨関節面',disc('胸骨関節面',9,cone=60));put('肩峰関節面',disc('肩峰関節面',7,cone=60))
    a1=pin('円錐靱帯結節');a2=pin('菱形靱帯線');put('菱形靱帯線',gpath(C,[a1,a2,a2+(a2-a1)*.8]))
    SC='scap';_c,_a,_t=pca(SC);_W=B[SC].W;_,_,vt=np.linalg.svd(_W-_W.mean(0),full_matrices=False);ant=vt[2]*(1 if vt[2][2]>0 else -1);pst=-ant
    sa,ia,la=pin('上角'),pin('下角'),pin('外側角')
    put('上角',disc('上角',11));put('下角',disc('下角',11));put('外側角',disc('外側角',20))
    put('関節窩',disc('関節窩',16,cone=55));put('関節上結節',disc('関節上結節',6));put('関節下結節',disc('関節下結節',8))
    put('烏口突起',disc('烏口突起',24));put('肩峰',disc('肩峰',28));put('肩甲切痕',disc('肩甲切痕',6))
    body=disc('肋骨面',400)-disc('烏口突起',26)-disc('肩峰',34)-disc('外側角',22)
    put('肋骨面',body&where([SC],lambda W,N:N@ant>.45));put('肩甲下窩',REG['肋骨面'])
    inplane=nz(np.cross(ant,ia-sa))      # perpendicular to medial border inside scapular plane
    if (la-sa)@inplane<0:inplane=-inplane
    put('内側縁',ridge(SC,sa,ia,-inplane,near=25,lo=.02,hi=.98))
    put('外側縁',ridge(SC,pin('関節下結節'),ia,inplane,near=25,lo=.05,hi=.97))
    put('上縁',ridge(SC,sa,pin('肩甲切痕'),nz(sa-ia),near=30,lo=0,hi=1.0,n=16))
    # spine: crest = most dorsal points from medial border to acromion base
    sp0=pin('肩甲棘');sm=sa+(ia-sa)*.28
    crest=ridge(SC,sm,pin('肩峰'),pst,near=22,lo=0,hi=.8)
    put('肩甲棘',crest|R(m={SC:B[SC].geo(crest.l[0],mm(9))<=mm(9)}))
    dors=(body&where([SC],lambda W,N:N@pst>.35))-REG['肩甲棘']
    sl=crest.l[0];
    def above(W,N):
        # side of spine crest line, measured toward superior angle
        k=np.argmin(((W[:,None,:]-sl[None]*S)**2).sum(2),1);q=sl[k]*S
        return ((W-q)@nz(sa-ia))>0
    put('棘上窩',dors&where([SC],above));put('棘下窩',dors-where([SC],above));put('背側面',dors|REG['肩甲棘'])
    HU='hum';c,a,t=pca(HU);hd=pin('骨頭')
    if (hd-c)@a<0:a=-a
    hp=lambda f:c+a*t.min()+a*(t.max()-t.min())*f
    medH=X*(1 if pin('内側上顆')[0]>c[0] else -1)
    put('骨頭',disc('骨頭',27));put('解剖頚',section(HU,'解剖頚',nz(pin('骨頭')-pin('解剖頚')),32))
    put('外科頚',section(HU,'外科頚',a,25))
    put('大結節',disc('大結節',15));put('小結節',disc('小結節',10))
    gc=ridge(HU,hp(.9),hp(.72),nz(Z-medH*.9),near=18,n=14);lc=ridge(HU,hp(.9),hp(.75),nz(Z+medH*.9),near=18,n=12)
    put('大結節稜',gc);put('小結節稜',lc)
    put('結節間溝',gpath(HU,[hp(.92)+mm(Z*5),'結節間溝',hp(.74)+mm(Z*8)]))
    put('体@hum',axband(HU,'骨頭',.2,.8));put('三角筋粗面',disc('三角筋粗面',16))
    put('橈骨神経溝',gpath(HU,[hp(.68)+mm(-Z*10+medH*4),'橈骨神経溝',hp(.42)+mm(-Z*4-medH*12)]))
    put('内側上顆',disc('内側上顆',12));put('外側上顆',disc('外側上顆',11))
    put('上腕骨滑車',disc('上腕骨滑車',15));put('上腕骨小頭',disc('上腕骨小頭',11))
    put('上腕骨顆',axband(HU,'骨頭',.9,1.0));put('遠位端',axband(HU,'骨頭',.85,1.0))
    put('鈎突窩',disc('鈎突窩',8,cone=60));put('橈骨窩',disc('橈骨窩',7,cone=60));put('肘頭窩',disc('肘頭窩',12,cone=55))
    put('尺骨神経溝',disc('尺骨神経溝',8))
    RA='rad';UL='uln'
    cR,aR,tR=pca(RA);cU,aU,tU=pca(UL)
    toU=nz((cU-cR)-((cU-cR)@aR)*aR);toR=-toU
    rp=lambda f:cR+aR*tR.min()+aR*(tR.max()-tR.min())*f
    up=lambda f:cU+aU*tU.min()+aU*(tU.max()-tU.min())*f
    put('橈骨頭',disc('橈骨頭',12));put('頚',section(RA,'頚',aR,12));put('関節環状面',disc('関節環状面',8))
    put('橈骨粗面',disc('橈骨粗面',11))
    put('骨間縁@rad',ridge(RA,rp(.2),rp(.8),toU,near=14,n=24))
    put('骨間縁@uln',ridge(UL,up(.2),up(.8),toR,near=14,n=24))
    put('茎状突起@rad',disc('茎状突起@rad',9));put('茎状突起@uln',disc('茎状突起@uln',6))
    put('尺骨切痕',disc('尺骨切痕',7,cone=55));put('遠位端@rad',axband(RA,'橈骨頭',.86,1))
    put('滑車切痕',disc('滑車切痕',15,cone=55));put('鈎状突起',disc('鈎状突起',11));put('肘頭',disc('肘頭',14))
    put('橈骨切痕',disc('橈骨切痕',7,cone=55));put('尺骨粗面',disc('尺骨粗面',8))
    rn=pin('橈骨切痕');put('回外筋稜',gpath(UL,[rn,'回外筋稜',pin('回外筋稜')+(pin('回外筋稜')-rn)*.7]))
    put('尺骨体',axband(UL,'肘頭',.2,.8));put('尺骨頭',disc('尺骨頭',11))
    put('有鈎骨鈎',disc('有鈎骨鈎',7))

# ======================================================================= skull
if U=='skull':
    HO=json.load(open(ROOT+'hole_skull.json'))
    for h in HO['holes']:
        a=np.array(h['ta']);r=h['r']*S;t=h['t']
        if a[0]<0 and t not in REG:REG[t]=sph(pin(t),r+3,[k for k in B if k!='mand'] if t!='下顎孔' else ['mand'])
    put('オトガイ孔',disc('オトガイ孔',5))
    CR=['front','parR','parL','occ','tempR','tempL','sphen','ethm']
    ALL=[k for k in B if k!='mand']
    put('眼窩',opening([-33,0,78],-Z,Y,32,14,ALL))
    put('梨状口',opening([0,-22,72],-Z,Y,30,12,['maxR','maxL','nasR','nasL','front']))
    def nasal(W,N):return (np.abs(W[:,0])<17)&(W[:,1]>-48)&(W[:,1]<12)&(W[:,2]>36)&(W[:,2]<74)
    put('鼻腔',where(['concR','concL','vomer','ethm','maxR','maxL','palR','palL','nasR','nasL','sphen'],nasal)|R(f=REG['梨状口'].f))
    _vx=B['vomer'].W[:,0].mean()
    _c=pin('後鼻孔')*S;_ch=None
    for _sx in (-1,1):
        _cc=np.array(_c,float);_cc[0]=_vx*S+_sx*12
        _o=opening(_cc,nz([0,.35,1]),Y,16,28,[k for k in ALL if k not in ('concR','concL','ethm','nasR','nasL','front','lacR','lacL')],amax=5)
        _ch=_o if _ch is None else _ch|_o
    put('後鼻孔',_ch)
    put('大後頭孔',opening([0,-40,-28],Y,Z,30,25,ALL))
    put('額',disc('額',32,cone=50))
    put('頰骨弓',sph('頰骨弓',16,['zygR','tempR']))
    put('乳様突起',disc('乳様突起',13));put('茎状突起',disc('茎状突起',9));put('下顎窩',disc('下顎窩',10))
    cw=np.vstack([B[k].W for k in ['front','parR','parL','occ']]);yc=(cw[:,1].min()+(cw[:,1].max()-cw[:,1].min())*.5)*S
    put('頭蓋冠',where(['front','parR','parL','occ','tempR','tempL'],lambda W,N:W[:,1]>yc))
    put('矢状縫合',suture('parR','parL',2.2))
    put('冠状縫合',suture('front','parR',2.2)|suture('front','parL',2.2))
    put('ラムダ縫合',suture('occ','parR',2.2)|suture('occ','parL',2.2))
    put('ブレグマ',sph('ブレグマ',6,['front','parR','parL']));put('ラムダ',sph('ラムダ',6,['occ','parR','parL']))
    put('外後頭隆起',disc('外後頭隆起',9))
    OW=B['occ'].W*S;ON=B['occ'].N
    def lateral(y,side,face):
        m=(np.abs(OW[:,1]-y)<4)&(ON@nz(face)>.3)
        i=np.nonzero(m)[0];j=i[np.argmax(OW[i,0]*side)];return OW[j]/S
    def nline(p0,y,face):
        p0m=p0.copy()
        out=R()
        for sd in (-1,1):
            q=lateral(y,sd,face)
            out=out|gpath('occ',[p0,q])
        return out
    e=pin('外後頭隆起');su=pin('上項線');il=pin('下項線')
    put('上項線',nline(e,su[1]*S-4,[0,0,-1]))
    m0=ray(mm([0,il[1]*S,-150]),Z,['occ'])
    put('下項線',nline(m0[1] if m0 else il*np.array([0,1,1]),il[1]*S-3,[0,-.6,-.8]))
    put('大後頭孔',REG['大後頭孔']);put('後頭顆',disc('後頭顆',12))
    put('歯槽弓',where(['maxR','maxL'],lambda W,N:W[:,1]<pin('歯槽弓')[1]*S+7))
    put('蝶形骨翼状突起',disc('蝶形骨翼状突起',15))
    # cranial fossae: upward-facing internal base surfaces (ray upward meets the vault)
    base=['front','ethm','sphen','tempR','tempL','occ','parR','parL']
    def inside(W,N):
        m=(N[:,1]>.2)&(W[:,1]<20)
        idx=np.nonzero(m)[0];ok=np.zeros(len(W),bool)
        if len(idx):
            O=mm(W[idx])+N[idx]*mm(.5);Dd=np.tile(Y,(len(idx),1));hit=np.full(len(idx),-1e9)
            for k in CR:
                loc,ri,_=B[k].tm.ray.intersects_location(O,Dd,multiple_hits=False)
                for p,r in zip(loc,ri):
                    if hit[r]<-1e8 or p[1]<hit[r]:hit[r]=p[1]
            ok[idx]=hit*S>45
        return ok
    INT=where(base,inside)
    def zb_ant(W):return 16+0.3*np.abs(W[:,0])
    def zb_post(W):return np.where(np.abs(W[:,0])<14,4,4-0.72*(np.abs(W[:,0])-14))
    put('前頭蓋窩',INT&where(base,lambda W,N:W[:,2]>zb_ant(W)))
    put('中頭蓋窩',INT&where(base,lambda W,N:(W[:,2]<=zb_ant(W))&(W[:,2]>=zb_post(W))))
    put('後頭蓋窩',INT&where(base,lambda W,N:W[:,2]<zb_post(W)))
    put('鶏冠',disc('鶏冠',7));put('篩板',sph('篩板',9,['ethm'],cone=60,axis=Y));put('斜台',disc('斜台',16,cone=70,axis=[0,.75,-.66]))
    cf=pin('静脈洞交会');tr=pin('横洞溝');sg=pin('S状洞溝');jf=mm([-28,-26,-14])
    put('静脈洞交会',disc('静脈洞交会',9))
    put('横洞溝',gpath('occ',[cf,tr])|line([tr,(tr+sg)/2,sg],['occ','tempR','parR']))
    put('S状洞溝',line([sg,(sg+jf)/2+mm([-3,0,0]),jf],['tempR','occ']))
    # superior sagittal sulcus: inner midline of vault from frontal crest to confluence
    pts=[]
    for ph in np.radians(np.linspace(25,200,26)):
        d_=nz([0,np.sin(ph),np.cos(ph)])
        h=ray(mm([0,10,-10]),d_,['front','parR','parL','occ'])
        if h:pts.append(h[1])
    put('上矢状洞溝',line(pts,['front','parR','parL','occ']))
    ap=pin('錐体尖');pr=pin('錐体上縁');le=ray(mm([-52,10,-22]),-Y,['tempR'])[1]
    put('錐体上縁',gpath('tempR',[ap,pr,le]))
    put('三叉神経圧痕',disc('三叉神経圧痕',7));put('弓状隆起',disc('弓状隆起',9));put('鼓室蓋',disc('鼓室蓋',10));put('錐体尖',disc('錐体尖',7))
    # 追加：蝶形骨の孔・裂・窩、錐体神経溝（hole_skull.json の位置）
    put('上眼窩裂',opening([-21,0,38],-Z,Y,9,8,ALL))
    put('下眼窩裂',opening([-32,-23,38],-Z,Y,9,9,ALL))
    put('トルコ鞍',disc('トルコ鞍',8,cone=70,axis=Y));put('鞍背',disc('鞍背',5))
    GV=HO.get('grooves',{})
    for _g in GV:put(_g,line([np.array(p) for p in GV[_g]],['tempR','sphen']))
    M='mand'
    put('関節頭',disc('関節頭',9));put('関節突起',disc('関節頭',20));put('筋突起',disc('筋突起',16))
    put('下顎切痕',ridge(M,'筋突起','関節頭',Y,near=12,lo=.1,hi=.9))
    V=voronoi(M,{'ramus':['関節頭','筋突起','下顎孔','翼突筋窩'],'body':['オトガイ','オトガイ孔','下顎体']})
    put('下顎枝',V['ramus']-disc('関節頭',20)-disc('筋突起',16));put('下顎体',V['body'])
    put('下顎角',disc('下顎角',13));put('咬筋粗面',disc('咬筋粗面',16,cone=55));put('オトガイ',disc('オトガイ',13))
    put('翼突筋窩',disc('翼突筋窩',7))
    ml=pin('顎舌骨筋線')
    p1=ray(mm([0,ml[1]*S+9,ml[2]*S-22]),-X,[M]);p3=ray(mm([0,ml[1]*S-9,ml[2]*S+22]),-X,[M])
    put('顎舌骨筋線',gpath(M,[p1[1],ml,p3[1]]))
    mf=pin('下顎孔');mg=pin('顎舌骨筋神経溝')
    put('顎舌骨筋神経溝',gpath(M,[mf,mg,mg+(mg-mf)*.6]))
    # mandibular canal: midpoints between medial & lateral surfaces from mandibular foramen to mental foramen
    mo=pin('オトガイ孔');cn=[mf]
    for k in np.linspace(.15,.9,7):
        q=mf+(mo-mf)*k+mm([0,-4,0]);a_=ray(q+mm([60,0,0]),-X,[M]);b_=ray(q+mm([-60,0,0]),X,[M])
        if a_ and b_:cn.append((a_[1]+b_[1])/2)
    cn.append(mo);put('下顎管',R(x=[np.array(cn)]))

exec(open(ROOT+'mus_geo.py').read())
# ======================================================================= output
out={}
def encR(r):
    o={}
    mk_={}
    for b,m in r.m.items():
        if m.any():mk_[b]=enc(m[B[b].inv])
    if mk_:o['m']=mk_
    if r.l:o['l']=[np.round(np.asarray(L),4).ravel().tolist() for L in r.l if len(L)>1]
    if r.f:o['f']=[np.round(np.asarray(L),4).ravel().tolist() for L in r.f]
    if r.x:o['x']=[np.round(np.asarray(L),4).ravel().tolist() for L in r.x]
    return o
def anchor(r):
    # representative surface point (bone id, point) for a pin
    best=None
    for b,m in r.m.items():
        if m.sum()>(best[2] if best else 0):best=(b,m,m.sum())
    if best:
        b,m,_=best;W=B[b].W[m];c=W.mean(0);return b,W[np.argmin(np.linalg.norm(W-c,axis=1))]
    for L in r.l:
        L=np.asarray(L)
        if len(L):
            p=L[len(L)//2];bb=min(B,key=lambda k:B[k].kd.query(p)[0]);return bb,p
    return None,None
MUSOUT={}
for t,r in list(REG.items()):
    if t.startswith('M:'):
        P=[]
        for k,lab,rr in r:
            o=encR(rr);b,p=anchor(rr);q={'k':k,'n':lab}
            if o:q['rg']=o
            if b:q['b']=b;q['p']=np.round(p,4).tolist()
            P.append(q)
        MUSOUT[t[2:]]=P;del REG[t]
for t,r in REG.items():
    if r is None:continue
    o={}
    mk={}
    for b,m in r.m.items():
        if m.any():mk[b]=enc(m[B[b].inv])   # back to original vertex order
    if mk:o['m']=mk
    if r.l:o['l']=[np.round(np.asarray(L),4).ravel().tolist() for L in r.l]
    if r.f:o['f']=[np.round(np.asarray(L),4).ravel().tolist() for L in r.f]
    if r.x:o['x']=[np.round(np.asarray(L),4).ravel().tolist() for L in r.x]
    if o:out[t]=o
out['__mus']=MUSOUT
json.dump(out,open(ROOT+f'region_{U}.json','w'),ensure_ascii=False,separators=(',',':'))
print(U,len(out),'regions',sorted(set(PIN)-set(k.split('@')[0] for k in out)))
