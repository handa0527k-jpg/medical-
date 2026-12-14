import json
D='/tmp/claude-0/s/745602630672/scratchpad/b3/'
def mk():
  P=[]
  def a(t,ids,view,x,y,reg=None,hole=False,clip=None):P.append({'t':t,'ids':ids,'view':view,'x':x,'y':y,'reg':reg,'hole':hole,'clip':clip})
  return P,a
# ---- upper
P,a=mk()
C=['clav'];a('胸骨端',C,'sup',88,74);a('体',C,'sup',45,50);a('肩峰端',C,'sup',12,27);a('円錐靱帯結節',C,'inf',25,76)
a('菱形靱帯線',C,'inf',15,70);a('肋鎖靱帯圧痕',C,'inf',82,24);a('胸骨関節面',C,'ant',93,57);a('肩峰関節面',C,'ant',3,37)
S=['scap'];a('肋骨面',S,'ant',58,45);a('肩甲下窩',S,'ant',60,55);a('上縁',S,'ant',57,17);a('内側縁',S,'ant',78,55);a('外側縁',S,'ant',43,62)
a('上角',S,'ant',72,11);a('下角',S,'ant',58,94);a('外側角',S,'ant',30,32);a('関節窩',S,'lat',58,25);a('関節上結節',S,'lat',57,14);a('関節下結節',S,'lat',55,38)
a('烏口突起',S,'lat',74,15);a('肩峰',S,'lat',60,5);a('肩甲切痕',S,'ant',52,20);a('肩甲棘',S,'post',45,23);a('棘上窩',S,'post',30,18);a('棘下窩',S,'post',40,55);a('背側面',S,'post',50,45)
HP=[0.78,1];HD=[0,0.22];Hm=['hum']
a('骨頭',Hm,'ant',66,20,HP);a('解剖頚',Hm,'ant',55,42,HP);a('外科頚',Hm,'ant',30,85,HP);a('大結節',Hm,'ant',14,25,HP);a('小結節',Hm,'ant',36,40,HP)
a('結節間溝',Hm,'ant',27,45,HP);a('大結節稜',Hm,'ant',20,70,HP);a('小結節稜',Hm,'ant',40,62,HP)
a('体',Hm,'ant',47,50);a('三角筋粗面',Hm,'lat',47,38);a('橈骨神経溝',Hm,'post',49,45)
a('内側上顆',Hm,'ant',92,68,HD);a('外側上顆',Hm,'ant',8,65,HD);a('上腕骨滑車',Hm,'ant',62,88,HD);a('上腕骨小頭',Hm,'ant',28,78,HD);a('上腕骨顆',Hm,'ant',45,75,HD)
a('鈎突窩',Hm,'ant',50,57,HD);a('橈骨窩',Hm,'ant',32,57,HD);a('肘頭窩',Hm,'post',47,55,HD);a('尺骨神経溝',Hm,'post',18,72,HD);a('遠位端',Hm,'ant',50,82,HD)
FA=['rad','uln'];R=['rad'];Ul=['uln']
a('橈骨頭',FA,'ant',50,10);a('頚',FA,'ant',50,15);a('関節環状面',FA,'ant',47,12);a('橈骨粗面',FA,'ant',52,21);a('体',R,'ant',45,55) if False else None
a('骨間縁',FA,'ant',48.5,50);a('骨間縁',FA,'ant',52.5,50)
a('茎状突起',R,'ant',22,95,[0,0.2]);a('尺骨切痕',R,'med',62,72,[0,0.2]);a('遠位端',R,'ant',50,80,[0,0.2])
UP=[0.78,1]
a('滑車切痕',Ul,'lat',48,30,UP);a('鈎状突起',Ul,'lat',80,38,UP);a('肘頭',Ul,'lat',35,6,UP);a('橈骨切痕',Ul,'lat',68,45,UP);a('尺骨粗面',Ul,'ant',40,62,UP);a('回外筋稜',Ul,'lat',52,62,UP)
a('尺骨体',FA,'ant',56,55);a('尺骨頭',FA,'post',45,90);a('茎状突起',FA,'post',48,95)
HA=['scaph','lun','triq','pisi','trpm','trpd','capi','ham','mc1','mc2','mc3','mc4','mc5'];a('有鈎骨鈎',HA,'ant',72,26)
json.dump(P,open(D+'pk_upper.json','w'),ensure_ascii=False)
# ---- skull
P,a=mk()
ALL=["front","parR","parL","occ","tempR","tempL","sphen","ethm","maxR","maxL","nasR","nasL","zygR","zygL","lacR","lacL","palR","palL","concR","concL","vomer"]
a('眼窩',ALL,'ant',33,65);a('梨状口',ALL,'ant',50,76);a('鼻腔',ALL,'ant',49,72);a('眼窩上孔',ALL,'ant',32,53);a('額',ALL,'ant',50,25)
a('外耳孔',ALL,'right',47,68);a('頰骨弓',ALL,'right',63,72);a('乳様突起',ALL,'inf',23,60);a('茎状突起',ALL,'right',49,82)
a('頭蓋冠',ALL,'sup',50,30);a('矢状縫合',ALL,'sup',48,40);a('冠状縫合',ALL,'sup',30,61);a('ブレグマ',ALL,'sup',48,60)
a('ラムダ',ALL,'post',50,31);a('ラムダ縫合',ALL,'post',35,45);a('外後頭隆起',ALL,'post',50,74);a('上項線',ALL,'post',38,78);a('下項線',ALL,'post',40,86)
a('大後頭孔',ALL,'inf',48,74);a('後頭顆',ALL,'inf',42,63);a('後鼻孔',ALL,'inf',45,46);a('歯槽弓',ALL,'inf',35,20);a('蝶形骨翼状突起',ALL,'inf',40,44)
a('下顎窩',ALL,'inf',27,52);a('頸静脈孔',ALL,'inf',36,63);a('頚動脈管外口',ALL,'inf',37,58);a('茎乳突孔',ALL,'inf',28,60);a('破裂孔',ALL,'inf',42,55)
CL=0.42
a('前頭蓋窩',ALL,'sup',35,80,clip=0.56);a('中頭蓋窩',ALL,'sup',28,55,clip=CL);a('後頭蓋窩',ALL,'sup',35,25,clip=CL);a('鶏冠',ALL,'sup',50,76,clip=0.56);a('篩板',ALL,'sup',48,81,clip=0.56)
a('斜台',ALL,'sup',50,47,clip=CL);a('内耳孔',ALL,'sup',37,42,clip=CL);a('棘孔',ALL,'sup',35,56,clip=CL);a('横洞溝',ALL,'sup',25,24,clip=CL);a('S状洞溝',ALL,'sup',24,37,clip=CL)
a('上矢状洞溝',ALL,'sup',50,8,clip=CL);a('静脈洞交会',ALL,'sup',50,13,clip=CL);a('錐体上縁',ALL,'sup',33,45,clip=CL);a('三叉神経圧痕',ALL,'sup',40,51,clip=CL);a('弓状隆起',ALL,'sup',30,46,clip=CL)
a('鼓室蓋',ALL,'sup',28,51,clip=CL);a('錐体尖',ALL,'sup',43,50,clip=CL);a('舌下神経管',ALL,'sup',43,37,clip=CL)
M=['mand']
a('関節頭',M,'right',8,5);a('関節突起',M,'right',10,18);a('筋突起',M,'right',52,18);a('下顎切痕',M,'right',38,25);a('下顎枝',M,'right',25,40);a('下顎角',M,'right',13,62)
a('下顎体',M,'right',55,78);a('咬筋粗面',M,'right',18,55);a('オトガイ孔',M,'right',79,80);a('オトガイ',M,'ant',50,82);a('翼突筋窩',M,'ant',12,25)
a('下顎孔',M,'post',84,42);a('顎舌骨筋神経溝',M,'post',80,50);a('顎舌骨筋線',M,'post',68,62);a('下顎管',M,'right',45,72)
json.dump(P,open(D+'pk_skull.json','w'),ensure_ascii=False)
