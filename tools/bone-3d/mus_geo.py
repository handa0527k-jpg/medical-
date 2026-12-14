# ---- muscle attachment footprints (exec'd inside regions.py namespace)
MU={}
def mpart(name,k,label,r):MU.setdefault(name,[]).append((k,label,r))
def snap(b,p,mask=None):
    W=B[b].W;i=np.arange(len(W)) if mask is None else np.nonzero(mask)[0]
    return W[i[np.argmin(np.linalg.norm(W[i]-ptof(p),axis=1))]]
def ext(b,d,mask=None):
    W=B[b].W;i=np.arange(len(W)) if mask is None else np.nonzero(mask)[0]
    return W[i[np.argmax(W[i]@nz(d))]]
def dsc(b,p,r,cone=None,axis=None):return disc(None,r,b=b,p=p,cone=cone,axis=axis)
def face(b,d,thr=.35):return R({b:B[b].N@nz(d)>thr})
def band(b,ref,lo,hi,d=None,thr=.3):
    r=axband(b,ref,lo,hi)
    return r&face(b,d,thr) if d is not None else r
def yband(b,lo,hi,d=None,thr=.3,top=True):
    # fraction along Y (0 = top end when top=True)
    W=B[b].W;f=(W[:,1].max()-W[:,1])/(np.ptp(W[:,1])) if top else (W[:,1]-W[:,1].min())/np.ptp(W[:,1])
    r=R({b:(f>=lo)&(f<=hi)});return r&face(b,d,thr) if d is not None else r
def zband(b,lo,hi,d=None,thr=.3):
    W=B[b].W;f=(W[:,2]-W[:,2].min())/np.ptp(W[:,2]);r=R({b:(f>=lo)&(f<=hi)})
    return r&face(b,d,thr) if d is not None else r
def nearl(b,pts,r):D=B[b].geo(np.asarray(pts),mm(r));return R({b:D<=mm(r)})
def subl(rl,f0,f1,k=0):
    P=np.asarray(rl.l[k]);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];d/=d[-1]
    return R(l=[P[(d>=f0-1e-9)&(d<=f1+1e-9)]])
def mk(r,b):return r.m.get(b,np.zeros(len(B[b].W),bool))
L_=nz([-1,0,0]);M_=nz([1,0,0])     # lateral / medial (right limb, right half of skull)

if U=='lower':
    H='hipR';F='femur';T='tibia';FI='fibula'
    glut=mk(REG['殿筋面'],H);crest=REG['腸骨稜'].l[0]
    sGM=snap(H,'上後腸骨棘',glut);sGm=snap(H,crest[len(crest)//2]-mm(Y*30),glut);sGs=snap(H,pin('寛骨臼')+mm(Y*28-Z*4),glut)
    VG=voronoi(H,{'max':[sGM],'med':[sGm],'min':[sGs]})
    gl=REG['殿筋面']
    sac=B['sacrum'].W
    mpart('大殿筋','o','腸骨翼の外面（後殿筋線の後方）',gl&VG['max'])
    mpart('大殿筋','o','仙骨の後面',where(['sacrum'],lambda W,N:(N@-Z>.4)&(W[:,0]<-8)))
    mpart('大殿筋','i','殿筋粗面',REG['殿筋粗面'])
    mpart('中殿筋','o','腸骨翼の外面（前・後殿筋線の間）',gl&VG['med'])
    GT=REG['大転子'];gtm=mk(GT,F)
    mpart('中殿筋','i','大転子の外側面',GT&face(F,L_,.55))
    mpart('小殿筋','o','腸骨翼の外面（前・下殿筋線の間）',gl&VG['min'])
    mpart('小殿筋','i','大転子の前面',GT&face(F,Z,.45))
    mpart('大腿筋膜張筋','o','上前腸骨棘',dsc(H,'上前腸骨棘',12)&face(H,L_+Z*.3,.1))
    tw=B[T].W;gerdy=ext(T,-X*.55+Z*.85,mk(yband(T,.03,.1),T))
    mpart('大腿筋膜張筋','i','脛骨外側顆（腸脛靱帯を介して）',dsc(T,gerdy,8))
    pin_s=where(['sacrum'],lambda W,N:(N@Z>.35)&(W[:,0]<-12)&(W[:,0]>-42))&yband('sacrum',.3,.75)
    mpart('梨状筋','o','仙骨の前面',pin_s)
    mpart('梨状筋','i','大転子の上縁',dsc(F,ext(F,Y,gtm),8))
    lp=REG['閉鎖孔'].l[0];ring_=R({H:np.min(np.linalg.norm(B[H].W[:,None]-lp[None],axis=2),1)<=mm(13)})
    mpart('内閉鎖筋','o','閉鎖膜の内面と閉鎖孔周囲（内面）',ring_&face(H,M_,.15))
    mpart('内閉鎖筋','i','転子窩',REG['転子窩'])
    mpart('外閉鎖筋','o','閉鎖膜の外面と閉鎖孔周囲（外面）',ring_-face(H,M_,.15))
    mpart('外閉鎖筋','i','転子窩',REG['転子窩'])
    tub=REG['坐骨結節'];tm_=mk(tub,H)
    mpart('上・下双子筋','o','坐骨棘（上双子筋）',dsc(H,'坐骨棘',7))
    mpart('上・下双子筋','o','坐骨結節の上部（下双子筋）',dsc(H,ext(H,Y,tm_),7))
    mpart('上・下双子筋','i','転子窩（内閉鎖筋の腱）',REG['転子窩'])
    mpart('大腿方形筋','o','坐骨結節の外側',tub&face(H,L_,.35))
    gtp=ext(F,-Z,gtm);mpart('大腿方形筋','i','転子間稜',gpath(F,[gtp,'小転子']))
    mpart('腸腰筋','o','腸骨窩（腸骨筋）',REG['腸骨窩'])
    mpart('腸腰筋','i','小転子',REG['小転子'])
    mpart('縫工筋','o','上前腸骨棘',dsc(H,'上前腸骨棘',8))
    pes=yband(T,.11,.2,M_+Z*.5,.45);mpart('縫工筋','i','脛骨粗面の内側（鵞足）',pes)
    mpart('大腿四頭筋','o','下前腸骨棘（大腿直筋）',dsc(H,'下前腸骨棘',9))
    sacet=snap(H,pin('寛骨臼')+mm(Y*24+L_*4));mpart('大腿四頭筋','o','寛骨臼の上縁（大腿直筋）',dsc(H,sacet,7))
    mpart('大腿四頭筋','o','大転子・粗線外側唇（外側広筋）',(GT&face(F,L_+(-Y)*.3,.4))|subl(REG['外側唇'],0,.55))
    mpart('大腿四頭筋','o','粗線内側唇（内側広筋）',subl(REG['内側唇'],.1,.9))
    mpart('大腿四頭筋','o','大腿骨体の前面・外側面（中間広筋）',band(F,'大腿骨頭',.28,.75,Z*.8+L_*.5,.45))
    mpart('大腿四頭筋','i','膝蓋骨底',dsc('patella',ext('patella',Y),12))
    mpart('大腿四頭筋','i','脛骨粗面（膝蓋靱帯）',REG['脛骨粗面'])
    mpart('恥骨筋','o','恥骨櫛',REG['恥骨櫛']);mpart('恥骨筋','i','恥骨筋線',REG['恥骨筋線'])
    ptub=pin('恥骨結節');al=snap(H,ptub-mm(Y*12)+mm(M_*4))
    mpart('長内転筋','o','恥骨体の前面（恥骨結節の下）',dsc(H,al,9,cone=70,axis=Z))
    mpart('長内転筋','i','粗線内側唇（中部1/3）',subl(REG['内側唇'],.4,.68))
    ir=REG['恥骨下枝']
    mpart('短内転筋','o','恥骨下枝',ir&face(H,Z,.2))
    mpart('短内転筋','i','恥骨筋線の下・粗線上部',subl(REG['内側唇'],.15,.42))
    mpart('大内転筋','o','恥骨下枝・坐骨枝',(ir|REG['坐骨枝'])&face(H,-Y*.5-Z*.2+L_*.3,0))
    mpart('大内転筋','o','坐骨結節',dsc(H,ext(H,-Y,tm_),10))
    mpart('大内転筋','i','粗線内側唇',subl(REG['内側唇'],.15,1))
    mpart('大内転筋','i','内転筋結節',REG['内転筋結節'])
    sym=pin('恥骨結合面')
    mpart('薄筋','o','恥骨下枝（恥骨結合の外側）',(ir|REG['恥骨体'])&dsc(H,snap(H,sym-mm(Y*14)),16)&face(H,Z-M_*.2,.15))
    mpart('薄筋','i','脛骨粗面の内側（鵞足）',pes)
    tb_c=B[H].W[tm_].mean(0)
    post_t=tub&face(H,-Z-Y*.3,.25)
    mpart('大腿二頭筋','o','坐骨結節（長頭）',post_t&R({H:B[H].W[:,0]>tb_c[0]}))
    mpart('大腿二頭筋','o','粗線外側唇（短頭）',subl(REG['外側唇'],.5,.85))
    mpart('大腿二頭筋','i','腓骨頭',REG['腓骨頭'])
    mpart('半腱様筋','o','坐骨結節',post_t&R({H:B[H].W[:,0]>tb_c[0]}))
    mpart('半腱様筋','i','脛骨粗面の内側（鵞足）',pes)
    mpart('半膜様筋','o','坐骨結節',post_t&R({H:B[H].W[:,0]<=tb_c[0]}))
    smi=ext(T,M_*.7-Z*.7,mk(yband(T,.02,.09),T));mpart('半膜様筋','i','脛骨内側顆の後面',dsc(T,smi,10))
    gm=ext(F,M_*.35-Z,mk(yband(F,.05,.11,top=False),F));gl_=ext(F,L_*.35-Z,mk(yband(F,.05,.11,top=False),F))
    calc=dsc('calc',ext('calc',-Z-Y*.25),15)
    mpart('腓腹筋','o','大腿骨内側顆の上部（内側頭）',dsc(F,gm,9))
    mpart('腓腹筋','o','大腿骨外側顆の上部（外側頭）',dsc(F,gl_,9))
    mpart('腓腹筋','i','踵骨隆起（アキレス腱）',calc)
    mpart('ヒラメ筋','o','ヒラメ筋線（脛骨）',REG['ヒラメ筋線'])
    mpart('ヒラメ筋','o','腓骨頭・腓骨後面の上部',yband(FI,0,.33,-Z,.25))
    mpart('ヒラメ筋','i','踵骨隆起（アキレス腱）',calc)
    sl=REG['ヒラメ筋線'].l[0]
    def above_sl(W,N):
        k=np.argmin(((W[:,None,:]-sl[None]*S)**2).sum(2),1);return W[:,1]>sl[k][:,1]*S+1
    mpart('膝窩筋','o','大腿骨外側顆の外側面',dsc(F,snap(F,pin('外側上顆')-mm(Y*11)),7))
    mpart('膝窩筋','i','脛骨後面（ヒラメ筋線より上）',yband(T,.07,.3,-Z,.35)&where([T],above_sl))
    mpart('前脛骨筋','o','脛骨外側面（上2/3）',yband(T,.1,.62,L_+Z*.15,.55))
    c1=B['cunM'].W;mt1=B['mt1'].W
    mpart('前脛骨筋','i','内側楔状骨・第1中足骨底（内側〜足底）',dsc('cunM',ext('cunM',M_*.8-Y*.5),8)|dsc('mt1',ext('mt1',-Z*.9+M_*.3-Y*.3),6))
    mpart('長腓骨筋','o','腓骨頭・腓骨外側面（上2/3）',yband(FI,0,.6,L_,.3))
    mpart('長腓骨筋','i','内側楔状骨・第1中足骨底（足底側）',dsc('cunM',ext('cunM',-Y-L_*.0+L_*.25),7)|dsc('mt1',ext('mt1',-Z*.8-Y*.6),6))
    mpart('短腓骨筋','o','腓骨外側面（下2/3）',yband(FI,.4,.85,L_,.3))
    mpart('短腓骨筋','i','第5中足骨粗面',dsc('mt5',ext('mt5',L_*.6-Z*.8),9))
    mpart('後脛骨筋','o','脛骨後面・骨間膜',yband(T,.25,.65,-Z+L_*.4,.45))
    mpart('後脛骨筋','o','腓骨の内側面・後面',yband(FI,.2,.65,M_-Z*.5,.3))
    mpart('後脛骨筋','i','舟状骨粗面',dsc('navic',ext('navic',M_-Y*.2),8))

if U=='upper':
    CL='clav';SCp='scap';HU='hum';RA='rad';UL='uln'
    sp_line=crest.l[0]
    mpart('三角筋','o','鎖骨の外側1/3（前縁）',axband(CL,'肩峰端',0,.36)&face(CL,Z*.8+Y*.3,.3))
    mpart('三角筋','o','肩峰（外側縁）',REG['肩峰']&face(SCp,L_,.3))
    mpart('三角筋','o','肩甲棘（下唇）',nearl(SCp,sp_line,7)&face(SCp,pst-Y*.4,.1))
    mpart('三角筋','i','三角筋粗面',REG['三角筋粗面'])
    mpart('僧帽筋','o','後頭骨・項靱帯・頸椎と胸椎の棘突起（この単元の外）',R())
    mpart('僧帽筋','i','鎖骨の外側1/3（後縁）',axband(CL,'肩峰端',0,.36)&face(CL,-Z*.7+Y*.5,.3))
    mpart('僧帽筋','i','肩峰（内側縁）',REG['肩峰']&face(SCp,Y+M_*.3,.35))
    mpart('僧帽筋','i','肩甲棘（上唇）',nearl(SCp,sp_line,7)&face(SCp,pst+Y*.5,.15))
    mpart('大胸筋','o','鎖骨の内側1/2（前面）',axband(CL,'胸骨端',0,.5)&face(CL,Z,.3))
    mpart('大胸筋','i','大結節稜',REG['大結節稜'])
    cor=REG['烏口突起'];cm=mk(cor,SCp);ctip=ext(SCp,Z,cm)
    mpart('小胸筋','o','第3〜5肋骨（この単元の外）',R())
    mpart('小胸筋','i','烏口突起（内側縁・上面）',dsc(SCp,ext(SCp,Z*.6+M_*.6+Y*.3,cm),8))
    mpart('鎖骨下筋','o','第1肋骨（この単元の外）',R())
    mpart('鎖骨下筋','i','鎖骨の下面（中部）',axband(CL,'胸骨端',.3,.7)&face(CL,-Y,.45))
    mb=REG['内側縁']
    mpart('肩甲挙筋','i','上角・内側縁の上部',dsc(SCp,'上角',12)|subl(mb,0,.25))
    mpart('菱形筋','i','内側縁（肩甲棘の高さ：小菱形筋）',subl(mb,.24,.34))
    mpart('菱形筋','i','内側縁（それより下：大菱形筋）',subl(mb,.34,1))
    mpart('前鋸筋','o','第1〜9肋骨（この単元の外）',R())
    mpart('前鋸筋','i','内側縁の肋骨面・上角・下角',(nearl(SCp,mb.l[0],9)&face(SCp,ant,.15))|(dsc(SCp,'下角',16)&face(SCp,ant,0)))
    mpart('広背筋','o','胸腰筋膜・下位胸椎の棘突起・腸骨稜・下位肋骨（この単元の外）',R())
    mpart('広背筋','i','結節間溝の底（小結節稜の内側）',REG['結節間溝'])
    mpart('大円筋','o','下角（背側面）',dsc(SCp,'下角',22)&face(SCp,pst,.2))
    mpart('大円筋','i','小結節稜',REG['小結節稜'])
    lb=REG['外側縁']
    GTm=mk(dsc(HU,'大結節',20),HU)
    mpart('小円筋','o','外側縁（背側面の上部）',nearl(SCp,subl(lb,.1,.6).l[0],11)&face(SCp,pst,.15))
    mpart('小円筋','i','大結節（下部）',dsc(HU,ext(HU,-Z*.9-Y*.35+L_*.2,GTm),7))
    mpart('棘上筋','o','棘上窩',REG['棘上窩']);mpart('棘上筋','i','大結節（上部）',dsc(HU,ext(HU,Y+L_*.15,GTm),7))
    mpart('棘下筋','o','棘下窩',REG['棘下窩']);mpart('棘下筋','i','大結節（中部）',dsc(HU,ext(HU,Y*.4-Z*.9+L_*.2,GTm),7))
    mpart('肩甲下筋','o','肩甲下窩',REG['肩甲下窩']);mpart('肩甲下筋','i','小結節',REG['小結節'])
    mpart('上腕二頭筋','o','関節上結節（長頭）',REG['関節上結節'])
    mpart('上腕二頭筋','o','烏口突起の先端（短頭）',dsc(SCp,ctip,7))
    mpart('上腕二頭筋','i','橈骨粗面',REG['橈骨粗面'])
    mpart('烏口腕筋','o','烏口突起の先端',dsc(SCp,ctip,7))
    mpart('烏口腕筋','i','上腕骨体の内側面（中央）',band(HU,'骨頭',.42,.58,M_,.4))
    mpart('上腕筋','o','上腕骨体の前面（下半）',band(HU,'骨頭',.5,.86,Z,.35))
    mpart('上腕筋','i','尺骨粗面・鈎状突起',REG['尺骨粗面']|(REG['鈎状突起']&face(UL,Z,.2)))
    rg_=REG['橈骨神経溝'].l[0]
    def above_rg(W,N):
        k=np.argmin(((W[:,None,:]-rg_[None]*S)**2).sum(2),1);return W[:,1]>rg_[k][:,1]*S
    post_h=face(HU,-Z,.3)
    mpart('上腕三頭筋','o','関節下結節（長頭）',REG['関節下結節'])
    mpart('上腕三頭筋','o','上腕骨後面・橈骨神経溝の上外側（外側頭）',post_h&band(HU,'骨頭',.16,.55)&where([HU],above_rg))
    mpart('上腕三頭筋','o','上腕骨後面・橈骨神経溝の下内側（内側頭）',post_h&band(HU,'骨頭',.3,.9)-where([HU],above_rg))
    mpart('上腕三頭筋','i','肘頭',REG['肘頭'])
    scr=ridge(HU,hp(.08),hp(.34),L_,near=20,n=12)
    mpart('腕橈骨筋','o','上腕骨の外側縁（外側顆上稜の上部）',subl(scr,.4,1))
    mpart('腕橈骨筋','i','橈骨茎状突起の基部',band(RA,'橈骨頭',.82,.93,L_,.4))
    mpart('長橈側手根伸筋','o','外側顆上稜（下部）',subl(scr,0,.45))
    def base(b,d,thr=.3):return yband(b,0,.22,d,thr)
    mpart('長橈側手根伸筋','i','第2中手骨底（背側）',base('mc2',-Z))
    mpart('短橈側手根伸筋','o','外側上顆',REG['外側上顆'])
    mpart('短橈側手根伸筋','i','第3中手骨底（背側）',base('mc3',-Z))
    mpart('尺側手根伸筋','o','外側上顆・尺骨の後縁',REG['外側上顆'])
    mpart('尺側手根伸筋','i','第5中手骨底（尺側）',base('mc5',M_-Z*.4,.2))
    mpart('円回内筋','o','内側上顆（上腕頭）',REG['内側上顆']&face(HU,Z+M_,.1))
    mpart('円回内筋','o','鈎状突起の内側（尺骨頭）',REG['鈎状突起']&face(UL,M_,.2))
    mpart('円回内筋','i','橈骨の外側面（中央）',band(RA,'橈骨頭',.38,.56,L_,.35))
    mpart('橈側手根屈筋','o','内側上顆',REG['内側上顆'])
    mpart('橈側手根屈筋','i','第2中手骨底（掌側）',base('mc2',Z))
    mpart('尺側手根屈筋','o','内側上顆・肘頭・尺骨の後縁',REG['内側上顆']|(REG['肘頭']&face(UL,M_,.2)))
    mpart('尺側手根屈筋','i','豆状骨・有鈎骨鈎・第5中手骨底',whole(['pisi'])|REG['有鈎骨鈎']|base('mc5',Z,.2))
    mpart('回外筋','o','外側上顆・回外筋稜（尺骨）',REG['外側上顆']|REG['回外筋稜'])
    mpart('回外筋','i','橈骨の上部（外側面・前面）',band(RA,'橈骨頭',.1,.34,L_+Z*.6,.25))
    mpart('方形回内筋','o','尺骨の下部1/4（前面）',band(UL,'肘頭',.76,.94,Z,.3))
    mpart('方形回内筋','i','橈骨の下部1/4（前面）',band(RA,'橈骨頭',.76,.93,Z,.3))

if U=='skull':
    TR='tempR';M='mand'
    arch=pin('頰骨弓');ea=pin('外耳孔');yA=arch[1]*S;zA=ea[2]*S+22
    def tfossa(W,N):return (N[:,0]<-.4)&(W[:,1]>yA+4)&((((W[:,2]-zA)/52)**2+((W[:,1]-yA)/62)**2)<1)
    mpart('側頭筋','o','側頭窩（下側頭線より下）',where([TR,'parR','front','sphen'],tfossa))
    mpart('側頭筋','i','筋突起',REG['筋突起'])
    mpart('咬筋','o','頰骨弓（下縁・内面）',sph('頰骨弓',18,['zygR',TR])&R({k:B[k].N@nz(-Y+L_*.2)>.15 for k in ['zygR',TR]}))
    mpart('咬筋','i','咬筋粗面（下顎枝・下顎角の外面）',dsc(M,'咬筋粗面',22,cone=60))
    pt_=pin('蝶形骨翼状突起')
    mpart('内側翼突筋','o','翼突窩（翼状突起外側板の内面）',dsc('sphen',pt_,9)&face('sphen',M_-Z*.4,.0))
    ang=mk(dsc(M,'下顎角',22),M)
    mpart('内側翼突筋','i','翼突筋粗面（下顎角の内面）',R({M:ang})&face(M,M_,.3))
    sp_=pin('棘孔')
    mpart('外側翼突筋','o','蝶形骨大翼の側頭下面（上頭）',sph(sp_+mm(L_*6+Z*6),11,['sphen'])&face('sphen',-Y,.5))
    mpart('外側翼突筋','o','翼状突起外側板の外面（下頭）',dsc('sphen',pt_,10)&face('sphen',L_,.2))
    mpart('外側翼突筋','i','翼突筋窩（下顎頚）',REG['翼突筋窩'])
    mst=pin('乳様突起')
    mpart('顎二腹筋','o','乳突切痕（後腹）',dsc(TR,snap(TR,mst+mm(M_*9+Y*3)),5))
    MW=B[M].W*S;MN=B[M].N
    cand=np.nonzero((np.abs(MW[:,0]+7)<4)&(MN[:,1]<-.4))[0];df=B[M].W[cand[np.argmax(MW[cand,2])]]
    mpart('顎二腹筋','o','二腹筋窩（前腹）',dsc(M,df,6))
    mpart('顎二腹筋','i','舌骨（中間腱：この単元の外）',R())
    mpart('顎舌骨筋','o','顎舌骨筋線',REG['顎舌骨筋線'])
    mpart('顎舌骨筋','i','舌骨体（この単元の外）',R())
    cand=np.nonzero((np.abs(MW[:,0])<4)&(MN[:,2]<-.35))[0];gs=B[M].W[cand[np.argmin(MW[cand,1])]]
    mpart('オトガイ舌骨筋','o','下オトガイ棘',dsc(M,gs,4.5))
    mpart('オトガイ舌骨筋','i','舌骨体（この単元の外）',R())
    nl=REG['上項線'];iR=0 if nl.l[0][-1][0]<nl.l[1][-1][0] else 1
    mpart('胸鎖乳突筋','o','胸骨柄・鎖骨の内側1/3（この単元の外）',R())
    mpart('胸鎖乳突筋','i','乳様突起・上項線の外側部',(REG['乳様突起']&face(TR,L_-Z*.3,.1))|subl(nl,.55,1,iR))
    mpart('僧帽筋','o','外後頭隆起・上項線の内側1/3',REG['外後頭隆起']|subl(nl,0,.36,0)|subl(nl,0,.36,1))
    mpart('僧帽筋','i','鎖骨の外側1/3・肩峰・肩甲棘（この単元の外）',R())

for name,parts in MU.items():
    REG['M:'+name]=parts
