"""measured arm swing (AthleticsPose, CC BY-NC-SA 4.0): upper arm and forearm direction in the trunk frame (forward, outward, up) over one stride; phase 0 = thigh of the SAME side furthest forward. Built from the FIRST half of the athletes only."""
import json; from cyc import *
FIT=dict(sprint=('S04','S06','S08','S12','S14'),running=('S07','S09','S11')); T={}
def dirs(P,i):
    f,l,up=body(P); sg=1-2*i; u=lambda v:v/np.linalg.norm(v,axis=1,keepdims=True); a=u(P[:,2+i]-P[:,i]); b=u(P[:,4+i]-P[:,2+i]); d=lambda v:np.stack([(v*f).sum(1),sg*(v*l).sum(1),(v*up).sum(1)],1); return np.concatenate([d(a),d(b)],1)
def cyc6(P,i,n=40):
    x=curves(P)['th.'+'LR'[i]]; ok=[j for j in range(2,len(x)-2) if x[j]==x[max(0,j-9):j+10].max() and x[j]>25]; q=dirs(P,i); return [np.stack([np.interp(np.linspace(a,b,n,endpoint=False),np.arange(len(q)),q[:,k]) for k in range(6)],1) for a,b in zip(ok[:-1],ok[1:]) if 12<b-a<120]
for ev,A in FIT.items():
    M=[]
    for a,v in refs((ev,),1).items():
        if a in A:
            c=[z for _,x,_ in v for i in (0,1) for z in cyc6(x,i)]; M.append(np.mean(c,0)); print(ev,a,len(c))
    m=np.mean(M,0); k=np.arange(40); F=np.fft.rfft(m,axis=0); F[6:]=0; m=np.fft.irfft(F,40,axis=0); print('  length of the mean directions (1 = all agree): %.2f %.2f'%(np.linalg.norm(m[:,:3],axis=1).min(),np.linalg.norm(m[:,3:],axis=1).min()))
    for s in (slice(0,3),slice(3,6)): m[:,s]/=np.linalg.norm(m[:,s],axis=1,keepdims=True)
    T[ev]=np.round(m,4).tolist()
json.dump(T,open(X+'work/arms.json','w')); print('saved')
