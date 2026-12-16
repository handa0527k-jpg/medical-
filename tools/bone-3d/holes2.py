# 追加の孔（正円孔・卵円孔・視神経管・眼窩下孔）と、裂・窩のピン位置を hole_skull.json に追記
from probe import *
import json
HO=json.load(open('../hole_skull_bak.json'));holes=HO['holes'];pins=HO['pins']
U=lambda v:np.array(v,float)/np.linalg.norm(v)
def snap(p,bone,face=None):
    if face is None:
        q,_,_=trimesh.proximity.closest_point(B[bone],[np.array(p,float)/s]);return q[0]*s
    V=B[bone].vertices*s;N=B[bone].vertex_normals;ok=N@U(face)>.45
    i=np.nonzero(ok)[0];j=i[np.argmin(np.linalg.norm(V[i]-np.array(p),axis=1))];return V[j]
def tube(name,a,b,r,bone,cap=0,pin=None,sides=(1,-1)):
    for sd in sides:
        sx=np.array([sd,1,1]);A=np.array(a)*sx;Bb=np.array(b)*sx
        holes.append({'t':name,'a':(A/s).round(5).tolist(),'b':(Bb/s).round(5).tolist(),'r':round(r/s,5),'cap':cap,'ta':(A/s).round(5).tolist(),'tb':(Bb/s).round(5).tolist(),'bn':bone})
    if pin is not None:pins[name]={'b':bone,'p':(snap(pin,bone)/s).round(4).tolist()}
# 正円孔 φ約3mm：大翼の根元、前方（翼口蓋窩）へ向かう短い管
tube('正円孔',[-17,-9,25],[-17,-9,37],1.5,'sphen',pin=[-17,-10.6,34])
# 卵円孔 約7×4mm：中頭蓋窩の底を上下に貫く
for off in (-1.6,1.6):
    tube('卵円孔',[-23.5+off,-27,15.2+off*.25],[-23.5+off,-10,15.2+off*.25],2.0,'sphen')
top=hit([-23.5,10,15.2],[0,-1,0]);print('ovale top',top[:3])
pins['卵円孔']={'b':'sphen','p':(snap([-23.5,-17,17.6],'sphen',[0,1,0])/s).round(4).tolist()}
# 視神経管 φ約5mm：眼窩尖（前外側）から頭蓋腔（後内側、前床突起の内側）へ
tube('視神経管',[-15,3,40],[-9,3,27],2.5,'sphen',pin=[-9.8,2,28.5])
# 眼窩下孔 φ約4mm：眼窩下縁の約7mm下、管は後上方へ
f=hit([-24,-33,150],[0,0,-1])[0][1];print('infraorb surface',f)
p=np.array(f);ax=U([0,.3,-1])
tube('眼窩下孔',(p-ax*1.5).tolist(),(p+ax*9).tolist(),2.0,'maxR',pin=p.tolist())
# 裂・窩などのピン
pins['上眼窩裂']={'b':'sphen','p':(snap([-22,-1,36],'sphen',[0,0,1])/s).round(4).tolist()}
pins['下眼窩裂']={'b':'sphen','p':(snap([-31,-21,33],'sphen',[0,.2,1])/s).round(4).tolist()}
pins['トルコ鞍']={'b':'sphen','p':(snap([0,-7,19.5],'sphen',[0,1,0])/s).round(4).tolist()}
pins['鞍背']={'b':'sphen','p':(snap([0,1,10],'sphen')/s).round(4).tolist()}
json.dump({'holes':holes,'pins':pins},open('../hole_skull.json','w'),ensure_ascii=False)
print(len(holes),'holes');
for k in ['正円孔','卵円孔','視神経管','眼窩下孔','上眼窩裂','下眼窩裂','トルコ鞍','鞍背']:print(k,pins[k],(np.array(pins[k]['p'])*s).round(1))
# 大・小錐体神経溝：錐体前面。裂孔（弓状隆起の前内側）から前内側へ（大→破裂孔、小→卵円孔の方）
def top(x,z,bones=('tempR','sphen')):
    for p in hit([x,20,z],[0,-1,0]):
        if p[2] in bones:return np.array(p[1])
GP=[top(-35,0),top(-27,4),top(-19,7.5)];LP=[top(-38,3),top(-31,8),top(-26,12)]
print('GP',[g.round(1).tolist() for g in GP],'LP',[g.round(1).tolist() for g in LP])
pins['大錐体神経溝']={'b':'tempR','p':(snap(GP[1],'tempR',[0,1,0])/s).round(4).tolist()}
pins['小錐体神経溝']={'b':'tempR','p':(snap(LP[1],'tempR',[0,1,0])/s).round(4).tolist()}
NN={'上眼窩裂':[0,0,1],'下眼窩裂':[0,.15,1],'正円孔':[0,0,1],'眼窩下孔':[0,0,1],'卵円孔':[0,1,.15],'視神経管':[0,1,.45],'トルコ鞍':[0,1,.35],'鞍背':[0,1,-.25],'大錐体神経溝':[0,1,.3],'小錐体神経溝':[0,1,.3]}
for k,v in NN.items():pins[k]['nn']=U(v).round(3).tolist()
json.dump({'holes':holes,'pins':pins,'grooves':{'大錐体神経溝':[(g/s).round(4).tolist() for g in GP],'小錐体神経溝':[(g/s).round(4).tolist() for g in LP]}},open('../hole_skull.json','w'),ensure_ascii=False)
