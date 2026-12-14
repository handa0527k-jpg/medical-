import json
P=[]
def a(t,ids,view,x,y,reg=None,bone=None,hole=False):P.append({'t':t,'ids':ids,'view':view,'x':x,'y':y,'reg':reg,'hole':hole})
H=['hipR']
a('寛骨臼',H,'lat',55,64);a('月状面',H,'lat',46,62);a('寛骨臼窩',H,'lat',57,67);a('寛骨臼切痕',H,'lat',52,75)
a('閉鎖孔',H,'lat',56,83,hole=True);a('腸骨',H,'lat',45,18);a('坐骨',H,'lat',36,85);a('恥骨',H,'lat',75,74)
a('腸骨体',H,'lat',50,50);a('腸骨翼',H,'lat',55,15);a('殿筋面',H,'lat',42,28);a('殿筋線',H,'lat',58,30)
a('腸骨窩',H,'med',38,22);a('耳状面',H,'med',70,35);a('弓状線',H,'med',48,57)
a('腸骨稜',H,'lat',50,7);a('上前腸骨棘',H,'lat',80,29);a('下前腸骨棘',H,'lat',69,50);a('上後腸骨棘',H,'lat',20,28)
a('大坐骨切痕',H,'lat',37,46);a('坐骨棘',H,'lat',34,66);a('坐骨体',H,'lat',40,73);a('坐骨枝',H,'lat',50,93);a('坐骨結節',H,'lat',34,90)
a('恥骨上枝',H,'lat',70,69);a('恥骨下枝',H,'lat',68,86);a('恥骨体',H,'lat',79,76)
a('恥骨櫛',H,'med',30,71);a('恥骨結節',H,'ant',76,74);a('恥骨結合面',H,'med',21,73)
PV=['hipR','hipL','sacrum']
a('仙骨',PV,'ant',50,45);a('岬角',PV,'ant',50,34);a('恥骨結合',['hipR','hipL'],'ant',50,68);a('恥骨下角',PV,'ant',50,74,hole=True)
a('骨盤上口',PV,'sup',50,57,hole=True);a('骨盤下口',PV,'inf',50,30,hole=True);a('分界線',H,'med',38,65);a('大骨盤',PV,'ant',22,25);a('小骨盤',PV,'sup',62,62,hole=True)
F=['femur'];FP=[0.75,1];FD=[0,0.25]
a('大腿骨頭',F,'ant',68,18,FP);a('大腿骨頭窩',F,'med',46,22,FP);a('大転子',F,'ant',20,35,FP);a('小転子',F,'post',38,76,FP);a('転子窩',F,'post',62,29,FP)
a('粗線',F,'post',49,50);a('内側唇',F,'post',47.5,62);a('外側唇',F,'post',50.5,62);a('殿筋粗面',F,'post',55,20);a('恥骨筋線',F,'post',51,24)
a('内側上顆',F,'med',42,77,FD);a('外側上顆',F,'lat',60,78,FD);a('膝窩面',F,'post',50,40,FD);a('内側顆',F,'post',32,80,FD);a('外側顆',F,'post',72,80,FD)
a('顆間窩',F,'post',51,80,FD);a('膝蓋面',F,'ant',42,72,FD);a('内転筋結節',F,'med',60,62,FD)
a('膝蓋骨',['patella'],'ant',50,50)
T=['tibia']
a('内果',T,'ant',73,70,[0,0.2]) if False else None
TF=['tibia','fibula']
a('内果',TF,'ant',74,70,[0,0.2]);a('外果',TF,'ant',22,90,[0,0.2])
a('内側顆',T,'post',25,25,[0.8,1]);a('外側顆',T,'post',80,28,[0.8,1]);a('顆間隆起',TF,'sup',57,45,[0.78,1])
a('外側顆後面',T,'post',82,32,[0.8,1]);a('腓骨関節面',T,'post',87,34,[0.8,1]);a('脛骨粗面',T,'ant',50,13);a('脛骨体の前縁',T,'ant',49,45)
a('骨間縁',T,'lat',48,45);a('ヒラメ筋線',T,'post',51,19);a('内果溝',T,'post',26,80,[0,0.18]);a('腓骨切痕',T,'lat',56,58,[0,0.18])
FI=['fibula']
a('外果関節面',FI,'med',52,82,[0,0.2]);a('腓骨頭関節面',FI,'med',45,22,[0.85,1]);a('腓骨頭',FI,'post',45,15,[0.85,1])
json.dump(P,open('/tmp/claude-0/s/745602630672/scratchpad/b3/pk_lower.json','w'),ensure_ascii=False)
print(len(P))
