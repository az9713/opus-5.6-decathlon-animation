"""where does a recorded shot delivery join our glide? absolute headings (throw = +x), no free turn"""
from clip import *
J=np.load(X+'mp/j_s03.npy'); q=lambda i:(i-1-72)/24*.72; I=list(range(105,119)); Q=segs(J[[i-1 for i in I]][:,:12]); R=[]
for a in ('S00','S02','S03'):
    for n in range(6):
        f='20250125_%02d'%n; x,k,s,v,h,c,leg=info('shotput',a,f); S=segs(x[:,IX]); C=np.degrees(np.arccos(np.clip(np.einsum('nki,mki->nmk',Q,S),-1,1))); E=(C*Wt).mean(-1)
        b=[]
        for i,pic in enumerate(I):
            for m in range(max(0,k-60),k): b.append((E[i,m],pic,m-k))
        b.sort(); e,pic,m=b[0]; yaw=np.degrees(np.unwrap(np.arctan2(S[:,1,1],S[:,1,0])))-90; R.append((e,a,f[-2:],pic,round(q(pic),2),m,round(yaw[k+m]-yaw[k]),'%.1f m/s'%s,np.round(C[I.index(pic),k+m]).astype(int).tolist()))
for r in sorted(R)[:8]: print(r)
