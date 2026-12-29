import sys,os,pickle,glob; sys.path.insert(0,'/tmp/decathlon_work/nine'); from measure import *
O={}
for s in ['s%02d'%i for i in range(1,11)]:
    for f in sorted(glob.glob(X+('hj/real/*.jpg' if s=='s04' else f'nine/{s}/real/*.jpg'))):
        a=det(f); k=s+' '+os.path.basename(f)[:-4]
        if a is None: print(k,'none'); continue
        O[k]=(np.array(a[0]),a[1])
pickle.dump(O,open(X+'mp/refs.pkl','wb')); print(len(O))
from PIL import Image,ImageDraw
C=[(11,13),(13,15),(12,14),(14,16),(11,12),(23,24),(11,23),(12,24),(23,25),(25,27),(24,26),(26,28)]; w=300; K=list(O)
for g in range(0,len(K),40):
    S=Image.new('RGB',(8*(w+6),5*(w+20)),(16,20,24)); D=ImageDraw.Draw(S)
    for n,k in enumerate(K[g:g+40]):
        a,(p,v)=O[k]; q=p[11:29]; lo,hi=q.min(0),q.max(0); m=(lo+hi)/2; r=(hi-lo).max()*.62+6; im=Image.fromarray(a).crop([int(m[0]-r),int(m[1]-r),int(m[0]+r),int(m[1]+r)]).resize((w,w)); d=ImageDraw.Draw(im); P_=(p-m+r)*w/2/r
        for i,j in C: d.line([tuple(P_[i]),tuple(P_[j])],fill=(0,255,120) if i%2 else (255,130,0),width=3 if min(v[i],v[j])>.45 else 1)
        X0,Y0=n%8*(w+6),n//8*(w+20); D.text((X0+4,Y0+4),k,fill=(255,230,120)); S.paste(im,(X0,Y0+18))
    S.save(X+f'mp/ref{g//40}.jpg',quality=85)
