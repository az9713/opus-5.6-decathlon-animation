"""stride curves in the body frame: ours and real athletes. phase 0 = right thigh furthest forward"""
import sys; from mo import *
def body(P):
    sh=(P[:,0]+P[:,1])/2; hp=(P[:,6]+P[:,7])/2; up=sh-hp; up/=np.linalg.norm(up,axis=1,keepdims=True); l=P[:,0]-P[:,1]; l-=up*(l*up).sum(1,keepdims=True); l/=np.linalg.norm(l,axis=1,keepdims=True); f=np.cross(l,up); return f,l,up
def curves(P):
    f,l,up=body(P); O={}; d=np.degrees; dot=lambda a,b:(a*b).sum(1); un=lambda v:v/np.linalg.norm(v,axis=1,keepdims=True)
    hl=P[:,6]-P[:,7]; hd=np.stack([hl[:,1],-hl[:,0]],1); Z=np.array([0,0,1.])
    v=np.gradient((P[:,6]+P[:,7])/2,axis=0); v[:,2]=0; m=v.mean(0); m=m/(np.linalg.norm(m)+1e-9) if np.linalg.norm(v.sum(0))>1 else None
    F=np.tile(m,(len(P),1)) if m is not None else un(f*np.array([1,1,0]))
    for i,k,sg in ((0,'L',1),(1,'R',-1)):
        a=un(P[:,2+i]-P[:,i]); b=un(P[:,4+i]-P[:,2+i]); O['sh.'+k]=d(np.arctan2(dot(a,f),-dot(a,up))); O['ab.'+k]=d(np.arcsin(np.clip(sg*dot(a,l),-1,1))); O['el.'+k]=d(np.arccos(np.clip(dot(a,b),-1,1))); O['in.'+k]=d(np.arcsin(np.clip(-sg*dot(b,l),-1,1)))
        t=un(P[:,8+i]-P[:,6+i]); s=un(P[:,10+i]-P[:,8+i]); O['th.'+k]=d(np.arctan2(dot(t,F),-t[:,2])); O['kn.'+k]=d(np.arccos(np.clip(dot(t,s),-1,1)))
    O['lean']=d(np.arctan2(dot(up,F),up[:,2])); L=np.cross(Z,F); s_=P[:,0]-P[:,1]; h_=P[:,6]-P[:,7]; O['tw.sh']=d(np.arctan2(-dot(s_,F),dot(s_,L))); O['tw.hip']=d(np.arctan2(-dot(h_,F),dot(h_,L))); return O
def cycles(O,n=20,minlen=12):
    x=O['th.R']; ok=[i for i in range(2,len(x)-2) if x[i]==x[max(0,i-9):i+10].max() and x[i]>25]; C=[]
    for a,b in zip(ok[:-1],ok[1:]):
        if minlen<b-a<120: C.append({k:np.interp(np.linspace(a,b,n,endpoint=False),np.arange(len(v)),v) for k,v in O.items()})
    return C
if __name__=='__main__':
    ph=np.arange(0,20,2)
    def show(t,M,K): 
        print(t); [print('  %-6s'%k,' '.join('%4.0f'%x for x in M[k][ph]),'  | min %4.0f max %4.0f'%(M[k].min(),M[k].max())) for k in K]
    K=['th.R','kn.R','sh.R','ab.R','el.R','in.R','sh.L','el.L','in.L','lean','tw.sh','tw.hip']
    for ev in ('sprint','running'):
        A={}
        for a,v in refs((ev,),1).items():
            c=[z for _,x,_ in v for z in cycles(curves(x))]
            if c: A[a]={k:np.mean([z[k] for z in c],0) for k in c[0]}; A[a]['n']=len(c)
        print(ev,{a:v['n'] for a,v in A.items()}); M={k:np.mean([v[k] for v in A.values()],0) for k in K}; show(f'REAL {ev} mean of {len(A)} athletes',M,K); print('  spread between athletes (SD): '+'  '.join('%s %.0f'%(k,np.std([v[k] for v in A.values()],0).mean()) for k in K)); pickle.dump(A,open(X+f'mp/cyc_{ev}.pkl','wb'))
    for s,w in (('s01',(140,230)),('s05',(20,180)),('s10',(20,140)),('s10',(290,345))):
        J=np.load(X+f'mp/j_{s}.npy')[w[0]:w[1],:12]; c=cycles(curves(J),minlen=8); print(s,w,'strides',len(c)); show('OURS '+s,{k:np.mean([z[k] for z in c],0) for k in K},K)
