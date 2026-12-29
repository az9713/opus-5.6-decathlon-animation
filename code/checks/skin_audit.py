"""Shape audit: every 2nd picture of every athlete. python skin_audit.py RISE(0/1) s00 ...   Uses the recorded joints, no rendering."""
import sys,glob; sys.path.insert(0,'.'); import numpy as np
from human import Human,SI
X='/tmp/decathlon_work'; H=Human(); on=int(sys.argv[1]); V,W=H.V,H.W
E=np.array(sorted({tuple(sorted((f[i],f[(i+1)%len(f)]))) for f in H.F for i in range(len(f))})); L0=np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1); ok=L0>.004; E,L0=E[ok],L0[ok]
seg=np.array([W[:,i] for i in range(W.shape[1])]).argmax(0); names={v:k for k,v in SI.items()}
jt={'shoulder':('chest','clav.L','clav.R','upperarm.L','upperarm.R'),'elbow':('forearm.L','forearm.R'),'hand':('hand.L','hand.R'),'hip/seat':('pelvis','thigh.L','thigh.R'),'knee/foot':('shin.L','shin.R','foot.L','foot.R'),'neck/head':('neck','head')}
reg=np.zeros(len(V),int); 
for j,(k,s) in enumerate(jt.items()): reg[np.isin(seg,[SI[a] for a in s])]=j
re=reg[E[:,0]]
for n in sys.argv[2:]:
    D=np.load(f'{X}/aud_{n}.npy',allow_pickle=True).item()['L']
    for nm,Q in D.items():
        out={}; arm=[]
        for i in range(0,len(Q),2):
            q=Q[i]
            if q is None or abs(q['J'][0][1])>30 or q['J'][0][0]<-55: continue
            J=q['J']; up=q['Rc']@np.array((0,0,1.)); e=[np.degrees(np.arccos(np.clip(-(J[b+1]-J[b])@up/np.linalg.norm(J[b+1]-J[b]),-1,1))) for b in (12,15)]
            if max(e)>95: arm.append((i+1,round(max(e))))
            H.grip={'LR'[a]:g for a,g in q['grip'].items()}; H.rise={'L':(1,0),'R':(1,0)} if on else {}; H.solve(J); P=H.skin(V,W); r=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1)/L0
            for j,k in enumerate(jt): m=re==j; out.setdefault(k,[]).append((i+1,float((r[m]>1.8).mean()*100),float((r[m]<.35).mean()*100)))
        if not out: continue
        print(n,nm,'| arm above shoulder:',(f'{len(arm)*2} pictures, {arm[0][0]}-{arm[-1][0]}, highest {max(a[1] for a in arm)} deg' if arm else 'never'),flush=True)
        for k,v in out.items():
            b=[x for x in v if x[1]>3 or x[2]>3]
            if b: w=max(b,key=lambda x:max(x[1],x[2])); print(f'     {k:10s} {len(b)*2:4d} pictures, {b[0][0]}-{b[-1][0]}, worst at {w[0]}: {w[1]:.1f}% of skin stretched, {w[2]:.1f}% crushed')
