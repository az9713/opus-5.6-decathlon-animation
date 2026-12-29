import sys,glob; from PIL import Image,ImageDraw
out,cols,size,*f=sys.argv[1:]; cols,size=int(cols),int(size); L=[z for p in f for z in sorted(glob.glob(p))]; W=Image.new('RGB',(cols*size,-(-len(L)//cols)*size),(14,14,16))
for i,p in enumerate(L): im=Image.open(p).convert('RGB').resize((size,size)); ImageDraw.Draw(im).text((5,3),p.split('/')[-1][:-4],fill=(255,220,90)); W.paste(im,(i%cols*size,i//cols*size))
W.save(out,quality=88); print(len(L),W.size)
