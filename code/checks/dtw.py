"""dtw.py sNN from to : align our movement in time with every recorded throw; mean/worst angle per limb of the best ones, compared with recorded athlete vs recorded athlete"""
from mo import *
def align(q,r,free=True):
    "q ours (n), r real (m): monotone path, one real index for each of ours; one common heading"
    best=None
    for h in np.radians(np.arange(0,360,15)):
        c,s=np.cos(h),np.sin(h); Q=np.stack([q[...,0]*c-q[...,1]*s,q[...,0]*s+q[...,1]*c,q[...,2]],-1); C=np.degrees(np.arccos(np.clip(np.einsum('nki,mki->nmk',Q,r),-1,1))); M=(C*Wt).mean(-1); n,m=M.shape; D=np.full((n,m),1e9); D[0]=M[0]; B=np.zeros((n,m),int); J=np.arange(m)
        for i in range(1,n):
            o=np.stack([np.concatenate([np.full(g,1e9),D[i-1,:m-g]])+(1.5 if g==0 else 0) for g in range(0,7)]); b=o.argmin(0); B[i]=J-b; D[i]=o[b,J]+M[i]
        e=D[-1].min()/n
        if best is None or e<best[0]:
            p=[int(D[-1].argmin())]
            for i in range(n-1,0,-1): p.append(int(B[i,p[-1]]))
            p=np.array(p[::-1]); best=(e,p,C[np.arange(n),p],h)
    return best
if __name__=='__main__':
    s,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); ev=EV[s][0]; R=refs(ev,1); q=segs(np.load(X+f'mp/j_{s}.npy')[a-1:b,:12]); L=[]
    for at,v in R.items():
        for f,x,_ in v[::max(1,len(v)//4)]: L.append((*align(q,segs(x)),at,f))
    L.sort(key=lambda z:z[0]); print(s,a,b,'best:',' '.join('%s/%s %.0f'%(z[4],z[5][-2:],z[0]) for z in L[:6])); e,p,C,h,at,f=L[0]; print('  heading %.0f, real pictures'%np.degrees(h),p[0],'..',p[-1])
    pickle.dump(L[:4],open(X+f'mp/dtw_{s}.pkl','wb'))
    for i in range(0,len(q),8): print('  %3d real %3d | '%(a+i,p[i]),' '.join('%s %3.0f'%(n.replace('upper arm','UA').replace('forearm','FA').replace('shoulders','sho'),x) for n,x in zip(NM,C[i:i+8].mean(0))))
