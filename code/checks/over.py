"""over.py out.jpg cols key key ... : photo + the athlete's skeleton (yellow) + ours, same moment and camera (cyan)"""
import sys; sys.path.insert(0,'/tmp/decathlon_work/nine'); from ground import *; from PIL import Image,ImageDraw,ImageFont
import subprocess; F=ImageFont.truetype(subprocess.run(['fc-match','-f','%{file}','sans:bold'],capture_output=True,text=True).stdout,17)
def draw(k,b,w=380,label=None):
    a,(p,v)=R[k]; r,f,c,m,sc,wt,T,Y=b; idx=[1,0,3,2,5,4,7,6,9,8,11,10] if m else list(range(12)); P=p[MP][idx]; J=np.load(X+'mp/j_'+k[:3]+'.npy')[f-1][:12]; Q=np.einsum('ij,sj->si',CM[c],J)*sc
    tr=P[[0,1,6,7]].mean(0)-Q[[0,1,6,7]].mean(0); Q=Q+tr; q=np.concatenate((P[v[MP][idx]>.45],Q)); lo,hi=q.min(0),q.max(0); mm=(lo+hi)/2; rr=(hi-lo).max()*.55+6
    im=Image.fromarray(a).crop([int(mm[0]-rr),int(mm[1]-rr),int(mm[0]+rr),int(mm[1]+rr)]).resize((w,w)); im=Image.blend(im,Image.new('RGB',im.size,(0,0,0)),.35); d=ImageDraw.Draw(im); g=lambda u:tuple((u-mm+rr)*w/2/rr)
    B=[(0,1),(6,7),(0,6),(1,7),(0,2),(2,4),(1,3),(3,5),(6,8),(8,10),(7,9),(9,11)]; vv=v[MP][idx]
    for i,j in B:
        if min(vv[i],vv[j])>.45: d.line([g(P[i]),g(P[j])],fill=(255,215,40),width=5)
    for i,j in B: d.line([g(Q[i]),g(Q[j])],fill=(60,220,255) if i%2==0 else (255,90,200),width=3)
    o=Image.new('RGB',(w,w+24),(16,20,24)); o.paste(im,(0,24)); D=degs(b); ImageDraw.Draw(o).text((4,3),label or f'{k}  p{f}  {np.mean(list(D.values())):.0f} deg'+(' mir' if m else ''),font=F,fill=(240,240,240)); return o
if __name__=='__main__':
    out,n=sys.argv[1],int(sys.argv[2]); K=sys.argv[3:]; I=[]
    for k in K: k=k.replace(':',' '); I.append(draw(k,fit(k,np.load(X+'mp/j_'+k[:3]+'.npy'))))
    w,h=I[0].size; S=Image.new('RGB',(n*(w+6),((len(I)+n-1)//n)*(h+6)),(16,20,24)); [S.paste(i,(j%n*(w+6),j//n*(h+6))) for j,i in enumerate(I)]; S.save(out,quality=88)
