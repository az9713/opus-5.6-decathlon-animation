"""inject a fault of known size into one limb of OUR movement: how often does the measurement flag that limb (>30 deg)?"""
import sys; PART=int(sys.argv[1]); a4=['x','9']; src=open('/tmp/decathlon_work/nine/hold4.py').read(); sys.argv=a4; exec(src.split("\nif __name__=='__main__'")[0]); rng=np.random.default_rng(part)
part=PART; C=load(); jobs=[(k[:3],W[k],C[k]) for k in W if k in C]
for n in sorted(H): f,_,p,v,K,Cf=H[n]; s=f[:3]; jobs.append((s,RG[s],consensus(p[MP],v[MP],K,Cf)))
def rot(ax,t): ax=ax/np.linalg.norm(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
R_={}; Cx=CMf[::2]
for s,win,(V,l,a) in jobs[part-1::4]:
    J=np.load(X+f'mp/j_{s}.npy'); F=np.arange(win[0]-1,min(win[1],len(J)),1 if win[1]-win[0]<60 else 3); S=segs(J[F][:,:12]); g=np.isfinite(S).all((1,2)); F,S=F[g],S[g].astype(np.float32); vis=[i for i in range(3,11) if V[0][1][i]>0]
    if len(vis)<4: continue
    mir=s in MIR
    b0=best(V,(F,np.einsum('cij,fsj->cfsi',Cx,S)),mir); d0=degs(b0)
    for i in vis:
        n=SEG[i][0]
        if n in d0: R_.setdefault(0,[]).append(d0[n]>30)
        for g_ in (30,45,60,90):
            v=S[:,i]; r=rng.normal(size=3); S2=S.copy(); u=v/np.linalg.norm(v,axis=1,keepdims=True); p_=np.cross(u,r); p_/=np.linalg.norm(p_,axis=1,keepdims=True); t=np.radians(g_); S2[:,i]=np.linalg.norm(v,axis=1,keepdims=True)*(u*np.cos(t)+p_*np.sin(t))
            # after mirroring or a left/right exchange the label moves with it: any limb of that kind over 30 counts
            b=best(V,(F,np.einsum('cij,fsj->cfsi',Cx,S2)),mir); d=degs(b); R_.setdefault(g_,[]).append(max([x for k,x in d.items() if k[:-2]==n[:-2]] or [0])>30)
pickle.dump(R_,open(X+f'mp/pow{part}.pkl','wb'))
