import sys,json
from PIL import Image,ImageDraw,ImageFont
out,files,names=sys.argv[1],json.loads(sys.argv[2]),json.loads(sys.argv[3])
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12);fb=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
import os
N=len(files);P=int(os.environ.get('P','560'))
o=Image.new('RGB',(P*min(N,3),P*((N+2)//3)),'white')
for k,(fn,v,lab) in enumerate(files):
  im=Image.open(fn).convert('RGB').resize((P,P));d=ImageDraw.Draw(im)
  if not names:
    for i in range(0,101,5):
      x=i*P/100;c=(110,150,255) if i%10==0 else (215,228,255)
      d.line([(x,0),(x,P)],fill=c);d.line([(0,x),(P,x)],fill=c)
      if i%10==0:d.text((x+2,2),str(i),fill=(0,0,190),font=f);d.text((2,x+2),str(i),fill=(0,0,190),font=f)
  for (x,y),n in zip(lab,names):
    X,Y=x*P/100,y*P/100;d.text((X+6,Y-8),n,fill=(200,0,20),font=fb,stroke_width=2,stroke_fill='white')
  d.text((P-90,P-20),v,fill=(200,0,0),font=fb);d.rectangle([0,0,P-1,P-1],outline=(150,150,150))
  o.paste(im,((k%3)*P,(k//3)*P))
o.save(out)
