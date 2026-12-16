import json,re
D='/tmp/claude-0/s/745602630672/scratchpad/'
F=json.load(open(D+'sk/furi_all.json'))
F.update({'体':'たい','外側顆後面':'がいそくかこうめん','脛骨体の前縁':'けいこつたいのぜんえん','頚':'けい','額':'ひたい','オトガイ':'','ブレグマ':'','ラムダ':'',
 '仙腸関節':'せんちょうかんせつ','距腿関節':'きょたいかんせつ','ショパール関節':'','リスフラン関節':'','脛腓関節':'けいひかんせつ','楔状骨':'けつじょうこつ','中足骨':'ちゅうそくこつ','趾骨':'しこつ',
 '腕橈関節':'わんとうかんせつ','腕尺関節':'わんしゃくかんせつ','上橈尺関節':'じょうとうしゃくかんせつ','下橈尺関節':'かとうしゃくかんせつ','橈骨手根関節':'とうこつしゅこんかんせつ','手根中央関節':'しゅこんちゅうおうかんせつ',
 '手根中手関節':'しゅこんちゅうしゅかんせつ','中手指節関節':'ちゅうしゅしせつかんせつ','指節間関節':'しせつかんかんせつ','中手骨':'ちゅうしゅこつ','長・短・大内転筋':'ちょう・たん・だいないてんきん','基節骨':'きせつこつ','中節骨':'ちゅうせつこつ','末節骨':'まっせつこつ','手根骨':'しゅこんこつ'})
def guide(u):
  if u=='lower':
    h=open(D+'lower_old.html').read();a=h.index('const G=')+8;b=h.index(';\n',a);return json.loads(h[a:b])
  return json.load(open(D+{'upper':'upg/guide.json','skull':'skg/guide.json'}[u]))
def ja(term): return re.split(r'\s+[A-Za-z(]',term.strip())[0].strip().replace(' ','')
def sents(u):
  out=[]
  for sec in guide(u):
    for it in sec['items']:
      t=it['t'];terms=[ja(x) for x in re.findall(r'\{([^}]+)\}',t)]
      out.append((sec['h'],terms,re.sub(r'\{([^}]+)\}',r'\1',t)))
  return out
BONES={
 'lower':{'寛骨':['hipR'],'仙骨':['sacrum'],'大腿骨':['femur'],'膝蓋骨':['patella'],'脛骨':['tibia'],'腓骨':['fibula'],'距骨':['talus'],'踵骨':['calc'],'舟状骨':['navic'],'立方骨':['cuboid'],
   '楔状骨':['cunM','cunI','cunL'],'中足骨':['mt1','mt2','mt3','mt4','mt5'],'趾骨':['tp1','tp2','tp3','tp4','tp5','tm2','tm3','tm4','tm5','td1','td2','td3','td4','td5']},
 'upper':{'鎖骨':['clav'],'肩甲骨':['scap'],'上腕骨':['hum'],'橈骨':['rad'],'尺骨':['uln'],'舟状骨':['scaph'],'月状骨':['lun'],'三角骨':['triq'],'豆状骨':['pisi'],'大菱形骨':['trpm'],'小菱形骨':['trpd'],
   '有頭骨':['capi'],'有鈎骨':['ham'],'中手骨':['mc1','mc2','mc3','mc4','mc5'],'基節骨':['fp1','fp2','fp3','fp4','fp5'],'中節骨':['fm2','fm3','fm4','fm5'],'末節骨':['fd1','fd2','fd3','fd4','fd5']},
 'skull':{'前頭骨':['front'],'頭頂骨':['parR','parL'],'後頭骨':['occ'],'側頭骨':['tempR','tempL'],'上顎骨':['maxR','maxL'],'鼻骨':['nasR','nasL'],'頰骨':['zygR','zygL'],'篩骨':['ethm'],'蝶形骨':['sphen'],
   '口蓋骨':['palR','palL'],'鋤骨':['vomer'],'下鼻甲介':['concR','concL'],'涙骨':['lacR','lacL'],'下顎骨':['mand'],'脳頭蓋':['front','parR','parL','occ','tempR','tempL','sphen','ethm'],
   '顔面頭蓋':['nasR','nasL','zygR','zygL','maxR','maxL','lacR','lacL','palR','palL','concR','concL','vomer','mand']}}
JOINTS={
 'lower':{'仙腸関節':['sacrum','hipR'],'恥骨結合':['hipR','hipL'],'距腿関節':['tibia','fibula','talus'],'脛腓関節':['tibia','fibula'],'ショパール関節':['talus','calc','navic','cuboid'],
   'リスフラン関節':['cunM','cunI','cunL','cuboid','mt1','mt2','mt3','mt4','mt5']},
 'upper':{'腕橈関節':['hum','rad'],'腕尺関節':['hum','uln'],'上橈尺関節':['rad','uln'],'下橈尺関節':['rad','uln'],'橈骨手根関節':['rad','scaph','lun','triq'],'手根中央関節':['scaph','lun','triq','trpm','trpd','capi','ham'],
   '手根中手関節':['trpm','trpd','capi','ham','mc1','mc2','mc3','mc4','mc5'],'中手指節関節':['mc1','mc2','mc3','mc4','mc5','fp1','fp2','fp3','fp4','fp5'],'指節間関節':['fp1','fp2','fp3','fp4','fp5','fm2','fm3','fm4','fm5','fd1','fd2','fd3','fd4','fd5']},
 'skull':{}}
MUS={
 'lower':[('腸腰筋','腸骨窩（腸骨筋）・腰椎（大腰筋）',['腸骨窩'],['小転子']),('大腿四頭筋','下前腸骨棘（大腿直筋）・粗線ほか（広筋群）',['下前腸骨棘','粗線'],['脛骨粗面']),
   ('大殿筋','後殿筋線の後方・仙骨外側縁',['殿筋面'],['殿筋粗面']),('中殿筋','前・後殿筋線の間',['殿筋線'],['大転子']),('小殿筋','前・下殿筋線の間',['殿筋面'],['大転子']),
   ('梨状筋','仙骨前面',['仙骨'],['大転子']),('内閉鎖筋','閉鎖孔内面をおおう閉鎖膜と周囲の骨',['閉鎖孔'],['転子窩']),('恥骨筋','恥骨櫛',['恥骨櫛'],['恥骨筋線']),
   ('長・短・大内転筋','恥骨体・恥骨下枝・坐骨枝',['恥骨体','恥骨下枝','坐骨枝'],['粗線']),('腓腹筋','大腿骨の内側顆・外側顆の直上部',['内側上顆','外側上顆'],[]),('ヒラメ筋','ヒラメ筋線・腓骨上半部の後面',['ヒラメ筋線','腓骨頭'],[])],
 'upper':[('上腕二頭筋','関節上結節（長頭）・烏口突起（短頭）',['関節上結節','烏口突起'],['橈骨粗面']),('上腕筋','上腕骨体の前面',['体'],['尺骨粗面']),('烏口腕筋','烏口突起',['烏口突起'],['体']),
   ('三角筋','鎖骨外側1/3・肩峰・肩甲棘',['肩峰端','肩峰','肩甲棘'],['三角筋粗面']),('棘上筋','棘上窩',['棘上窩'],['大結節']),('棘下筋','棘下窩',['棘下窩'],['大結節']),('小円筋','肩甲骨外側縁',['外側縁'],['大結節']),
   ('大円筋','肩甲骨下角',['下角'],['小結節稜']),('肩甲下筋','肩甲下窩',['肩甲下窩'],['小結節']),('上腕三頭筋','関節下結節（長頭）・上腕骨後面',['関節下結節','橈骨神経溝'],['肘頭'])],
 'skull':[('側頭筋','側頭窩（上・下側頭線より下）',[],['筋突起']),('咬筋','頰骨弓',['頰骨弓'],['咬筋粗面']),('内側翼突筋','翼状突起',['蝶形骨翼状突起'],['下顎角'])]}
BN={'lower':'下肢の骨','upper':'上肢の骨','skull':'頭蓋骨'}
out={}
for u in ['lower','upper','skull']:
  S=sents(u);H=json.load(open(D+f'b3/hit_{u}.json'));import os;HO=json.load(open(D+f'b3/hole_{u}.json')) if os.path.exists(D+f'b3/hole_{u}.json') else {'holes':[],'pins':{}}
  for q in H:
    if q['t'] in HO['pins']:q['hit']=HO['pins'][q['t']]
  meta=json.load(open(D+f'b3/site/m/{u}.json'))
  def ctx(t,bone=None):
    best=None
    for sec,terms,txt in S:
      if t in terms or t in txt:
        sc=(t in terms)*2+(1 if (bone and bone in sec) else 0)
        if not best or sc>best[0]:best=(sc,sec,txt)
    return (best[1],best[2]) if best else ('','')
  EXTRA={'トルコ鞍':('蝶形骨 Sphenoid','蝶形骨体の上面のくぼみをトルコ鞍 sella turcica と呼び、その中央の深い部分（下垂体窩 hypophysial fossa）に下垂体がおさまる。'),
   '鞍背':('蝶形骨 Sphenoid','トルコ鞍の後ろの壁を鞍背 dorsum sellae と呼ぶ。'),
   '視神経管':('蝶形骨 Sphenoid','小翼の根元を前外側へ貫く管を視神経管 optic canal と呼ぶ。視神経と眼動脈が通る。'),
   '上眼窩裂':('蝶形骨 Sphenoid','小翼と大翼の間の裂け目を上眼窩裂 superior orbital fissure と呼ぶ。動眼神経・滑車神経・眼神経・外転神経（と上眼静脈）が通る。'),
   '正円孔':('蝶形骨 Sphenoid','上眼窩裂の内側端の下で大翼の根元を前へ貫く孔を正円孔 foramen rotundum と呼ぶ。上顎神経が通る。'),
   '卵円孔':('蝶形骨 Sphenoid','中頭蓋窩の底、正円孔の後外側にある楕円形の孔を卵円孔 foramen ovale と呼ぶ。下顎神経が通る。そのすぐ後外側が棘孔。'),
   '下眼窩裂':('蝶形骨 Sphenoid','眼窩の外側壁と下壁の間（大翼と上顎骨の間）の裂け目を下眼窩裂 inferior orbital fissure と呼ぶ。眼窩下神経・頬骨神経が通る。'),
   '眼窩下孔':('上顎骨 Maxilla','眼窩下縁のすぐ下で上顎骨の前面に開く孔を眼窩下孔 infraorbital foramen と呼ぶ。眼窩下神経（上顎神経の枝）が通る。')}
  T=[];seen={}
  bja={b['id']:b['ja'].replace('（左）','') for b in meta['bones']}
  for q in H:
    if not q['hit']:continue
    b=q['hit']['b'];key=(q['t'],bja[b])
    if key in seen:continue
    seen[key]=1;sec,txt=EXTRA[q['t']] if q['t'] in EXTRA else ctx(q['t'],bja[b])
    T.append({'k':'p','t':q['t'],'r':F.get(q['t'],''),'b':b,'p':q['hit']['p'],'sec':sec,'s':txt,**({'nn':q['hit']['nn']} if 'nn' in q['hit'] else {})})
  for name,ids in BONES[u].items():
    sec,txt=ctx(name);T.append({'k':'b','t':name,'r':F.get(name,''),'ids':ids,'sec':sec,'s':txt})
  for name,ids in JOINTS[u].items():
    sec,txt=ctx(name);T.append({'k':'j','t':name,'r':F.get(name,''),'ids':ids,'sec':sec,'s':txt})
  import importlib.util,sys as _s;_s.path.insert(0,D+'b3');from mus_text import MT
  RGm=(json.load(open(D+f'b3/region_{u}.json')) if os.path.exists(D+f'b3/region_{u}.json') else {}).get('__mus',{})
  M=[]
  for name,grp,rd,act,nv,note in MT[u]:
    P=RGm.get(name,[])
    if not P:print('NO GEOM',u,name)
    M.append({'t':name,'r':rd or F.get(name,''),'g':grp,'act':act,'nv':nv,'note':note,'parts':P,
      'o':'・'.join(q['n'] for q in P if q['k']=='o'),'i':'・'.join(q['n'] for q in P if q['k']=='i')})
  miss=[x['t'] for x in T if x['r']=='' and not re.fullmatch(r'[ァ-ヶー]+',x['t']) and x['t'] not in ('オトガイ','ブレグマ','ラムダ')]
  print(u,len(T),'terms',sum(x['k']=='p' for x in T),'pins; no reading:',miss,' muscles',[m['t'] for m in M if not m['r']])
  out[u]={'terms':T,'mus':M}
  if HO['holes']:out[u]['holes']=HO['holes']
  RG=json.load(open(D+f'b3/region_{u}.json')) if os.path.exists(D+f'b3/region_{u}.json') else {}
  for x in T:
    if x['k']=='p':
      r=RG.get(x['t']+'@'+x['b']) or RG.get(x['t'])
      if r:x['rg']=r
json.dump(out,open(D+'b3/site/terms.json','w'),ensure_ascii=False,separators=(',',':'))
