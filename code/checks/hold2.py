import pickle,numpy as np,os; from PIL import Image,ImageDraw; X='/tmp/decathlon_work/hold/'
P=sorted(pickle.load(open(X+'people0.pkl','rb'))+pickle.load(open(X+'people1.pkl','rb')),key=lambda a:(a[0],a[1])); pickle.dump(P,open(X+'people.pkl','wb')); print(len(P)); w=150; per=84
for g in range(0,len(P),per):
    S=Image.new('RGB',(12*w,7*(w+14)),(16,20,24)); D=ImageDraw.Draw(S)
    for n,(f,i,K,C) in enumerate(P[g:g+per]):
        im=Image.open(X+f+'.jpg').convert('RGB'); q=K[C>.5]; m=(q.min(0)+q.max(0))/2; r=np.ptp(q,axis=0).max()*.66+8; c=im.crop([int(m[0]-r),int(m[1]-r),int(m[0]+r),int(m[1]+r)]).resize((w-3,w-3)); S.paste(c,(n%12*w,n//12*(w+14)+13)); D.text((n%12*w+2,n//12*(w+14)+1),f'{g+n} {f[:3]} {f[4:9]}',fill=(255,230,120))
    S.save(X+f'sel{g//per}.png')
