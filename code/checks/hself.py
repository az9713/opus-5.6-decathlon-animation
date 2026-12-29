"""each real hurdler judged by the same limits against the other athletes, clearance phase only (same share of clearance as in the film)"""
import os; os.environ['HOLD']=''; import mo; from mo import *
lim=pickle.load(open(X+'mp/mo_s06.pkl','rb'))['lim']; mo.USED=(); R=refs(('hurdle','sprint'),1); S={a:np.concatenate([np.concatenate([segs(x[::2]),segs(mirror(x[::2]))]) for _,x,_ in v]) for a,v in R.items()}
rng=np.random.default_rng(3); print('athletes',list(R),'limits',lim.round())
for a in ('S01','S17','S18','S20'):
    B=np.concatenate([S[b] for b in S if b!=a]); g=[]
    for f,x,e in R[a]:
        if e!='hurdle': continue
        g.append(near(segs(x[::4]),B)[1])
    k=[(z>lim).any(1).mean()*100 for z in g]; g=np.concatenate(g); b=g>lim; print(a,'recordings',len(k),'pictures outside %.0f%%'%(100*b.any(1).mean()),'| single recordings: middle half %.0f-%.0f%%, highest %.0f%%'%(*np.percentile(k,[25,75]),max(k)),'| worst',{NM[j]:int(g[:,j].max()) for j in range(3,11) if b[:,j].mean()>.02})
