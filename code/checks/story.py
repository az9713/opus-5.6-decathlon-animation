from PIL import Image,ImageDraw,ImageFont
import subprocess
X='/tmp/decathlon_work/'; ff=lambda n,z:ImageFont.truetype(subprocess.run(['fc-match','-f','%{file}',n],capture_output=True,text=True).stdout,z)
F1,F3,T1,T2=ff('sans:bold',34),ff('sans',19),ff('serif:bold',24),ff('serif:bold',14); W=1640; w,h=533,223
L=[('s00_0040','He loses the final, in the rain','FOUR YEARS AGO','decathlon final, last event'),('s00_0110','The crowd falls quiet','',''),('s00_0200','Silver medal','',''),('s01_0100','Same man, new kit','TONIGHT','event 1 - 100 metres'),('s10_0140','Last race: rain falls on one runner only','1500 METRES','event 10 - the last chance'),('s10_0215','He looks at his younger self','',''),('s10_0240','He passes, and the memory dissolves','',''),('s10_0300','He wins','',''),('s11_0060','Same picture as the silver, now gold','','')]
im=Image.new('RGB',(W,60+3*(h+42)+6),(16,20,24)); d=ImageDraw.Draw(im); d.text((14,12),'THE YOUNGER SELF',font=F1,fill=(240,240,240))
for i,(p,c,a,b) in enumerate(L):
    x,y=10+(i%3)*(w+10),62+(i//3)*(h+42); q=Image.open(X+f'key2/{p}.jpg').convert('RGB').resize((w,h),Image.LANCZOS); im.paste(q,(x,y)); d.text((x+4,y+h+6),c,font=F3,fill=(150,190,230))
    if a: d.text((x+20,y+h-52),a,font=T1,fill=(245,245,245),stroke_width=1,stroke_fill=(0,0,0)); d.text((x+20,y+h-24),b,font=T2,fill=(245,245,245),stroke_width=1,stroke_fill=(0,0,0))
im.save(X+'sheets/story.jpg',quality=90)
