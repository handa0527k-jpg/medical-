# Drill real-size foramina: outputs hole_skull.json {holes:[{t,a,b,r,cap}], pins:{term:{b,p}}} in model units
import sys,json,numpy as np,trimesh;sys.path.insert(0,'.')
from mesh import load
m,B=load('skull');s=m['s']
SK=[k for k in B if k!='mand']
def mk(ids):
    M=trimesh.util.concatenate([B[k] for k in ids]);lab=np.concatenate([[k]*len(B[k].faces) for k in ids]);return M,lab
MS,LS=mk(SK);MM,LM=mk(['mand'])
U=lambda v:np.array(v,float)/np.linalg.norm(v)
def ray(M,lab,o,d):
    o=np.array(o,float)/s;d=U(d);loc,ri,ti=M.ray.intersects_location([o],[d])
    if not len(loc):return None
    t=(loc-o)@d;j=np.argmin(t);return loc[j]*s,str(lab[ti[j]]),M.face_normals[ti[j]]
holes=[];pins={}
def surf(name,side,o,d,ax,r,L,out=1.5,cap=1,off=None,M=(MS,LS),pin=True):
    sx=np.array([side,1,1]);o=np.array(o)*sx;d=np.array(d)*sx;ax=U(np.array(ax)*sx)
    h=ray(*M,o,d)
    if h is None:print('MISS',name,side);return
    p,b,n=h;cs=[np.zeros(3)] if off is None else [np.array(off)*sx,-np.array(off)*sx]
    for c in cs:holes.append({'t':name,'a':((p+c-ax*out)/s).round(5).tolist(),'b':((p+c+ax*L)/s).round(5).tolist(),'r':round(r/s,5),'cap':cap,'ta':((p+c)/s).round(5).tolist(),'tb':((p+c+ax*L)/s).round(5).tolist(),'bn':b})
    if pin and side>0:pins[name]={'b':b,'p':(p/s).round(4).tolist()}
    print(name,side,b,p.round(1))
def thru(name,side,x,z,r,off=None,pin='bot',ytop=0,yr=None,py=None):
    # vertical through-hole in the cranial base: from below surface to cranial-cavity surface
    xs=x*side;rs=[]
    for k in range(8):
        a=k/8*2*np.pi;px,pz=xs+(r+1)*np.cos(a),z+(r+1)*np.sin(a)
        lo=ray(MS,LS,[px,-150,pz],[0,1,0]);hi=ray(MS,LS,[px,ytop,pz],[0,-1,0])
        if lo and hi:rs.append((lo[0][1],hi[0][1],lo[1],hi[1]))
    print(name,[(round(q[0],1),round(q[1],1),q[2],q[3]) for q in rs]);y0=min(q[0] for q in rs)-1.5;y1=max(q[1] for q in rs)+1.5
    if yr:y0,y1=yr
    cs=[np.zeros(3)] if off is None else [np.array([off[0]*side,0,off[1]]),-np.array([off[0]*side,0,off[1]])]
    for c in cs:
        q=np.array([xs,0,z])+c;lo=ray(MS,LS,[q[0],y0-1,q[2]],[0,1,0]);hi=ray(MS,LS,[q[0],y1+1,q[2]],[0,-1,0])
        ya=lo[0][1] if lo and lo[0][1]<y1 else y0+1.5;yb=hi[0][1] if hi and hi[0][1]>ya else y1-1.5
        holes.append({'t':name,'a':((np.array([xs,y0,z])+c)/s).round(5).tolist(),'b':((np.array([xs,y1,z])+c)/s).round(5).tolist(),'r':round(r/s,5),'cap':0,'ta':((np.array([xs,ya,z])+c)/s).round(5).tolist(),'tb':((np.array([xs,yb,z])+c)/s).round(5).tolist(),'bn':(lo or hi)[1]})
        print('  tube',name,round(ya,1),round(yb,1))
    if side>0:
        q=rs[0];pins[name]={'b':q[2] if pin=='bot' else q[3],'p':(np.array([xs,py if py else (y0+1.5 if pin=='bot' else y1-1.5),z])/s).round(4).tolist()}
    print(name,side,round(y0,1),round(y1,1))
for sd in (1,-1):
    # 眼窩上孔 φ約3mm: 眼窩上縁の内側1/3、管は後下方へ眼窩上壁に抜ける
    surf('眼窩上孔',sd,[-25,15,150],[0,0,-1],[0,-.5,-1],1.5,9,cap=0)
    # 外耳孔 約9×6.5mm、骨性外耳道は内側へ約15mm
    surf('外耳孔',sd,[-150,-27,-8],[1,0,0],[1,0,.05],3.3,14,out=4,off=[0,1.4,0])
    # 茎乳突孔 φ約2.5mm（茎状突起と乳様突起の間）
    surf('茎乳突孔',sd,[-42,-150,-11],[0,1,0],[0,1,0],1.25,8)
    # 頚動脈管外口 φ約6.5mm
    surf('頚動脈管外口',sd,[-27,-150,-2],[0,1,0],[.1,1,.15],3.2,9)
    # 内耳孔 φ約4.5mm、錐体後面→外側へ約10mm（盲端）
    surf('内耳孔',sd,[-8,-20,-20],[-1,0,.6],[-.75,-.15,.65],2.2,9,out=1)
    # 頸静脈孔 約14×8mm（後外側→前内側に長い）
    thru('頸静脈孔',sd,-30,-11,3.6,off=[-1.6,-1.2],yr=(-50,-20),py=-34)
    # 破裂孔 約8×6mm（乾燥骨）
    thru('破裂孔',sd,-13,10,3.0,yr=(-33,-10),py=-24)
    # 棘孔 φ約2.5mm
    thru('棘孔',sd,-30,11,1.25,pin='top')
    # 舌下神経管 φ約4.5mm：大後頭孔外側縁の上（内口）→後頭顆の前外側（外口）
    sx=np.array([sd,1,1]);pi=np.array([-18.7,-38.2,-18])*sx;pe=np.array([-22,-47.9,-10])*sx;dd=U(pe-pi)
    holes.append({'t':'舌下神経管','a':((pi-dd*2)/s).round(5).tolist(),'b':((pe+dd*2)/s).round(5).tolist(),'r':round(2.2/s,5),'cap':0,'ta':(pi/s).round(5).tolist(),'tb':(pe/s).round(5).tolist(),'bn':'occ'})
    if sd>0:pins['舌下神経管']={'b':'occ','p':(pi/s).round(4).tolist()}
    # 下顎孔 φ約4.5mm：下顎枝内側面の中央、管は前下方へ
    surf('下顎孔',sd,[0,-55,15],[-1,0,0],[-.8,-.35,.45],2.2,6,out=1,M=(MM,LM))
# 後鼻孔：硬口蓋後縁と鋤骨翼の中点（開口部の中央）
pins['後鼻孔']={'b':'vomer','p':[round(-5.4/s,4),round(-36.8/s,4),round(40.0/s,4)]}
json.dump({'holes':holes,'pins':pins},open('hole_skull.json','w'),ensure_ascii=False)
print(len(holes),'holes');print(pins.keys())
