from PIL import Image,ImageDraw,ImageFont
import os,sys,subprocess
X='/tmp/decathlon_work/'; ff=lambda n,z:ImageFont.truetype(subprocess.run(['fc-match','-f','%{file}',n],capture_output=True,text=True).stdout,z)
F1,F2,F3=ff('sans:bold',34),ff('sans:bold',20),ff('sans',19); BG=(16,20,24); W=1640
E={'s01':('100 METRES','30 90 100 150 250 300'),'s02':('LONG JUMP','70 125 155 175 195 260'),'s03':('SHOT PUT','40 95 110 117 124 200'),'s04':('HIGH JUMP','104 130 140 152 158 300'),'s05':('400 METRES','40 110 180 230 275 285'),'s06':('110 METRES HURDLES','40 72 100 130 150 220'),'s07':('DISCUS','72 115 130 150 172 185'),'s08':('POLE VAULT','200 214 226 240 276 284'),'s09':('JAVELIN','20 60 95 103 110 220'),'s10':('1500 METRES','140 215 240 300 463 560')}
def fit(p,w,h):
    im=Image.open(p).convert('RGB'); q=min(w/im.width,h/im.height); im=im.resize((round(im.width*q),round(im.height*q)),Image.LANCZOS); o=Image.new('RGB',(w,h),(6,8,10)); o.paste(im,((w-im.width)//2,(h-im.height)//2)); return o
def tag(d,x,y,t,c): w=d.textlength(t,font=F2); d.rectangle((x,y,x+w+14,y+27),fill=(0,0,0)); d.text((x+7,y+1),t,font=F2,fill=c)
for s in sys.argv[1:]:
    ti,fr=E[s]; fr=[int(f) for f in fr.split() if f.isdigit()]; R=X+('hj/real/' if s=='s04' else f'nine/{s}/real/'); N=sorted(n for n in os.listdir(X+'m2/'+s) if os.path.exists(R+n))[:4]
    P=[(R+n,X+f'm2/{s}/{n}') for n in N]; pw,ph=(W-50)//4,223; fw,fh=(W-40)//3,223; H=64+36+(ph+10)*((len(P)+1)//2)+44+(fh+10)*2+6
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im); d.text((14,12),ti,font=F1,fill=(240,240,240)); y=64; d.text((14,y),'Real athlete, and our new body at the same moment',font=F3,fill=(150,190,230)); y+=32
    for i,(a,b) in enumerate(P):
        x=10+(i%2)*(2*pw+30); yy=y+(i//2)*(ph+10); im.paste(fit(a,pw,ph),(x,yy)); im.paste(fit(b,pw,ph),(x+pw,yy)); tag(d,x,yy,'REAL',(255,225,90)); tag(d,x+pw,yy,'OURS',(150,220,255))
    y+=((len(P)+1)//2)*(ph+10)+4; d.text((14,y),'In the film',font=F3,fill=(150,190,230)); y+=32
    for i,f in enumerate(fr[:6]): im.paste(fit(X+f'key2/{s}_{f:04d}.jpg',fw,fh),(10+(i%3)*(fw+10),y+(i//3)*(fh+10)))
    im.save(X+f'sheets/{s}.jpg',quality=90); print(s,im.size)
