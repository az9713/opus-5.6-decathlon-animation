import pickle,sys,numpy as np; from PIL import Image,ImageDraw,ImageFont
X='/tmp/decathlon_work/'; D=pickle.load(open(X+'mp/pairs.pkl','rb')); C=[(11,13),(13,15),(12,14),(14,16),(11,12),(23,24),(11,23),(12,24),(23,25),(25,27),(24,26),(26,28)]; K=list(D); w=400; n=6
def one(a,p,v):
    q=p[11:29]; lo,hi=q.min(0),q.max(0); m=(lo+hi)/2; r=(hi-lo).max()*.62+6; im=Image.fromarray(a).crop([int(m[0]-r),int(m[1]-r),int(m[0]+r),int(m[1]+r)]).resize((w,w)); d=ImageDraw.Draw(im); P=(p-m+r)*w/2/r
    for i,j in C: d.line([tuple(P[i]),tuple(P[j])],fill=(0,255,120) if i%2 else (255,130,0),width=4 if min(v[i],v[j])>.45 else 1)
    return im
for g in range(0,len(K),9):
    k=K[g:g+9]; S=Image.new('RGB',(3*(2*w+16),3*(w+26)),(16,20,24)); d=ImageDraw.Draw(S)
    for i,x in enumerate(k):
        a,pa,b,pb=D[x]; X0,Y0=(i%3)*(2*w+16),(i//3)*(w+26); d.text((X0+6,Y0+4),x,fill=(255,230,120)); S.paste(one(a,*pa),(X0,Y0+22)); S.paste(one(b,*pb),(X0+w+2,Y0+22))
    S.save(X+f'mp/sk{g//9}.jpg',quality=85)
print(len(K))
