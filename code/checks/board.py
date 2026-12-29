from PIL import Image,ImageDraw,ImageFont
import subprocess
X='/tmp/decathlon_work'; K=X+'/key/'; G=X+'/ghost/'
F=ImageFont.truetype(subprocess.run(['fc-match','-f','%{file}','serif:bold'],capture_output=True,text=True).stdout,46)
L=[(K+'s00_0040.jpg','FOUR YEARS AGO'),(K+'s00_0110.jpg',''),(K+'s00_0200.jpg',''),(K+'s01_0090.jpg','TONIGHT'),(K+'s01_0250.jpg',''),(K+'s02_0155.jpg',''),(K+'s03_0117.jpg',''),(K+'s04_0280.jpg',''),(K+'s05_0275.jpg',''),(K+'s06_0150.jpg',''),(K+'s07_0172.jpg',''),(K+'s09_0103.jpg',''),(G+'g_0104.jpg',''),(G+'g_0215.jpg',''),(G+'g_0236.jpg',''),(G+'g_0244.jpg',''),(G+'g_0256.jpg',''),(K+'s10_0300.jpg',''),(K+'s10_0400.jpg',''),(K+'s10_0500.jpg',''),(K+'s11_0060.jpg','')]
for i,(p,t) in enumerate(L,1):
    im=Image.open(p).convert('RGB')
    if t: ImageDraw.Draw(im).text((46,im.height-84),t,font=F,fill=(240,240,240))
    im.save(f'{X}/viewer/{i:02d}.jpg',quality=92)
