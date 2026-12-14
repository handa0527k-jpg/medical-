import json,struct,numpy as np,os,sys
D='/tmp/claude-0/s/745602630672/scratchpad/'
SRC=D+'bp3d/partof_BP3D_4.0_obj_99/'
OUT=D+'b3/site/'
os.makedirs(OUT+'m',exist_ok=True)
# id, FJ, 日本語, よみ, English
U={
'lower':[
 ('hipR','FJ3152','寛骨','かんこつ','hip bone'),('hipL','FJ3288','寛骨（左）','かんこつ','hip bone (left)'),
 ('sacrum','FJ3393','仙骨','せんこつ','sacrum'),
 ('femur','FJ3365','大腿骨','だいたいこつ','femur'),('patella','FJ3381','膝蓋骨','しつがいこつ','patella'),
 ('tibia','FJ3387','脛骨','けいこつ','tibia'),('fibula','FJ3366','腓骨','ひこつ','fibula'),
 ('talus','FJ3385','距骨','きょこつ','talus'),('calc','FJ3360','踵骨','しょうこつ','calcaneus'),
 ('navic','FJ3308','舟状骨','しゅうじょうこつ','navicular'),('cuboid','FJ3364','立方骨','りっぽうこつ','cuboid'),
 ('cunM','FJ3377','内側楔状骨','ないそくけつじょうこつ','medial cuneiform'),('cunI','FJ3370','中間楔状骨','ちゅうかんけつじょうこつ','intermediate cuneiform'),('cunL','FJ3373','外側楔状骨','がいそくけつじょうこつ','lateral cuneiform'),
],
'upper':[
 ('clav','FJ3362','鎖骨','さこつ','clavicle'),('scap','FJ3384','肩甲骨','けんこうこつ','scapula'),
 ('hum','FJ3368','上腕骨','じょうわんこつ','humerus'),('rad','FJ3349','橈骨','とうこつ','radius'),('uln','FJ3391','尺骨','しゃっこつ','ulna'),
 ('scaph','FJ3383','舟状骨','しゅうじょうこつ','scaphoid'),('lun','FJ3374','月状骨','げつじょうこつ','lunate'),('triq','FJ3390','三角骨','さんかくこつ','triquetrum'),('pisi','FJ3382','豆状骨','とうじょうこつ','pisiform'),
 ('trpm','FJ3388','大菱形骨','だいりょうけいこつ','trapezium'),('trpd','FJ3389','小菱形骨','しょうりょうけいこつ','trapezoid'),('capi','FJ3361','有頭骨','ゆうとうこつ','capitate'),('ham','FJ3367','有鈎骨','ゆうこうこつ','hamate'),
],
'skull':[
 ('front','FJ3200','前頭骨','ぜんとうこつ','frontal bone'),('parR','FJ3380','頭頂骨','とうちょうこつ','parietal bone'),('parL','FJ3274','頭頂骨（左）','とうちょうこつ','parietal bone (left)'),
 ('occ','FJ3309','後頭骨','こうとうこつ','occipital bone'),('tempR','FJ3386','側頭骨','そくとうこつ','temporal bone'),('tempL','FJ3281','側頭骨（左）','そくとうこつ','temporal bone (left)'),
 ('sphen','FJ3394','蝶形骨','ちょうけいこつ','sphenoid'),('ethm','FJ3199','篩骨','しこつ','ethmoid'),
 ('maxR','FJ3375','上顎骨','じょうがくこつ','maxilla'),('maxL','FJ3269','上顎骨（左）','じょうがくこつ','maxilla (left)'),
 ('nasR','FJ3378','鼻骨','びこつ','nasal bone'),('nasL','FJ3272','鼻骨（左）','びこつ','nasal bone (left)'),
 ('zygR','FJ3392','頰骨','きょうこつ','zygomatic bone'),('zygL','FJ3287','頰骨（左）','きょうこつ','zygomatic bone (left)'),
 ('lacR','FJ3371','涙骨','るいこつ','lacrimal bone'),('lacL','FJ3265','涙骨（左）','るいこつ','lacrimal bone (left)'),
 ('palR','FJ3379','口蓋骨','こうがいこつ','palatine bone'),('palL','FJ3273','口蓋骨（左）','こうがいこつ','palatine bone (left)'),
 ('concR','FJ3369','下鼻甲介','かびこうかい','inferior nasal concha'),('concL','FJ3263','下鼻甲介（左）','かびこうかい','inferior nasal concha (left)'),
 ('vomer','FJ3395','鋤骨','じょこつ','vomer'),('mand','FJ3289','下顎骨','かがくこつ','mandible'),
]}
# hand/foot: metacarpals, metatarsals, phalanges
idx={l.split('\t')[2]:l.split('\t')[0] for l in open(D+'bp3d/fj_index.tsv').read().strip().split('\n')}
ord_=['first','second','third','fourth','fifth']
for i,o in enumerate(ord_):
  U['upper'].append((f'mc{i+1}',idx[f'Right {o} metacarpal bone'],f'第{i+1}中手骨','ちゅうしゅこつ',f'metacarpal {i+1}'))
  U['lower'].append((f'mt{i+1}',idx[f'Right {o} metatarsal bone'],f'第{i+1}中足骨','ちゅうそくこつ',f'metatarsal {i+1}'))
fing=['thumb','index finger','middle finger','ring finger','little finger'];toe=['big toe','second toe','third toe','fourth toe','little toe']
for kind,jp,rd in [('Proximal','基節骨','きせつこつ'),('Middle','中節骨','ちゅうせつこつ'),('Distal','末節骨','まっせつこつ')]:
  for i in range(5):
    for unit,names,pre in [('upper',fing,'f'),('lower',toe,'t')]:
      k=f'{kind} phalanx of right {names[i]}'
      if k in idx: U[unit].append((f'{pre}{kind[0].lower()}{i+1}',idx[k],f'{jp}（第{i+1}{"指" if unit=="upper" else "趾"}）',rd,f'{kind.lower()} phalanx {i+1}'))
def load(fj):
  V=[];F=[]
  for l in open(SRC+fj+'.obj'):
    if l.startswith('v '):V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('f '):
      p=[int(x.split('/')[0])-1 for x in l.split()[1:]]
      for j in range(1,len(p)-1):F.append([p[0],p[j],p[j+1]])
  return np.array(V,np.float32),np.array(F,np.uint32)
for unit,bones in U.items():
  meshes=[(b,)+load(b[1]) for b in bones]
  allv=np.concatenate([m[1] for m in meshes]);lo=allv.min(0);hi=allv.max(0);ctr=(lo+hi)/2;sc=(hi-lo).max()/2
  buf=bytearray();meta=[]
  for (bid,fj,jp,rd,en),V,F in meshes:
    q=np.round((V-ctr)/sc*32767).astype(np.int16)
    off=len(buf);buf+=q.tobytes();buf+=F.astype(np.uint16 if len(V)<65536 else np.uint32).tobytes()
    while len(buf)%4:buf+=b'\0'
    meta.append({'id':bid,'ja':jp,'r':rd,'en':en,'o':off,'nv':len(V),'nf':len(F)})
  open(OUT+f'm/{unit}.bin','wb').write(buf)
  json.dump({'c':ctr.tolist(),'s':float(sc),'bones':meta},open(OUT+f'm/{unit}.json','w'),ensure_ascii=False)
  print(unit,len(meta),'bones',len(buf)//1024,'KB')
