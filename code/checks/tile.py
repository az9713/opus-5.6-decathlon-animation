import sys; from PIL import Image,ImageDraw
out,n,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); F=sys.argv[4:]; T=[Image.open(f).convert('RGB') for f in F]; T=[i.resize((w,int(i.height*w/i.width))) for i in T]; h=max(t.height for t in T); S=Image.new('RGB',(w*n,h*((len(T)+n-1)//n)))
for k,t in enumerate(T): S.paste(t,(k%n*w,k//n*h)); ImageDraw.Draw(S).text((k%n*w+6,k//n*h+6),F[k].split('/')[-1],fill='yellow')
S.save(out,quality=92)
