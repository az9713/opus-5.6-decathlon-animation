"""g2.py [--pre mp/j_] : consensus of two detectors. A limb counts only if both see it within 20 deg of each other (left/right may be exchanged for a pair: then both labels are tried).
Target = mean of the two detections. No photo is excluded by hand."""
import pickle,sys,itertools,numpy as np
X='/tmp/decathlon_work/'; src=open(X+'nine/ground.py').read(); exec(src.split('LEGSWAP=')[0].split('"""',2)[2]); exec('def segs'+src.split('def segs')[1].split('def fit')[0])
SW={'legs':[0,1,2,3,4,5,7,6,9,8,11,10],'arms':[1,0,3,2,5,4,6,7,8,9,10,11]}
def ang(a,b): return np.degrees(np.arccos(np.clip((a*b).sum(-1)/np.maximum(np.linalg.norm(a,axis=-1)*np.linalg.norm(b,axis=-1),1e-9),-1,1)))
def consensus(P,vp,Q,vq,tol=20):
    """-> list of label variants of (joints, segment weights, segment vectors)"""
    vq=np.where(vq>.4,1,vq); best=None
    for l in (0,1):
        for a in (0,1):
            q,w=Q.copy(),vq.copy()
            if l: q,w=q[SW['legs']],w[SW['legs']]
            if a: q,w=q[SW['arms']],w[SW['arms']]
            A,B=segs(P),segs(q); L=np.linalg.norm(A[0])+1e-9; d=ang(A,B)
            ok=np.array([min(vp[list(s[1]+s[2])])>.45 and min(w[list(s[1]+s[2])])>.4 for s in SEG])&((d<tol)|((np.linalg.norm(A,axis=-1)<.25*L)&(np.linalg.norm(B,axis=-1)<.25*L)))
            sc=ok[3:].sum()+ok[0]-.5*(l+a)
            if best is None or sc>best[0]: best=(sc,l,a,(A+B)/2,ok.astype(float))
    sc,l,a,T,ok=best; ok[1:3]*=.6; V=[(T,ok)]
    flip=lambda T,o,ix,neg:(np.stack([(-T[i] if j in neg else T[i]) for j,i in enumerate(ix)]),o[ix])
    if l: V+=[flip(*v,[0,1,2,3,4,5,6,8,7,10,9],(2,)) for v in V]
    if a: V+=[flip(*v,[0,1,2,4,3,6,5,7,8,9,10],(1,)) for v in V]
    return V,l,a
MX=[0,1,2,4,3,6,5,8,7,10,9]
def fit2(V,J,win,mir):
    best=None; F=np.arange(win[0]-1,min(win[1],len(J))); S=segs(J[F][:,:12]); g=np.isfinite(S).all((1,2)); F,S=F[g],S[g]; Y=np.einsum('cij,fsj->cfsi',CM,S)
    for T0,w0 in V:
        for m in ((0,1) if mir else (0,)):
            T,w=T0,w0
            if m: T=T[MX].copy(); T[1:3]*=-1; w=w[MX]
            if w[3:].sum()<4: continue
            num=(w[None,None,:,None]*Y*T).sum((2,3)); den=(w[None,None,:,None]*Y*Y).sum((2,3)); sc=np.maximum(num/den,1e-6)
            r=((w[None,None,:,None]*(Y*sc[...,None,None]-T)**2).sum((2,3))/((w[:,None]*T*T).sum()))**.5; c,f=np.unravel_index(np.nanargmin(r),r.shape)
            if best is None or r[c,f]<best[0]: best=(r[c,f],int(F[f])+1,c,m,sc[c,f],w,T,Y[c,f]*sc[c,f])
    return best
def degs(b):
    r,f,c,m,sc,w,T,Y=b; L=np.linalg.norm(T[0]); o={}
    for i,(n,_,_) in enumerate(SEG):
        if w[i]<=0 or i in(1,2) or min(np.linalg.norm(T[i]),np.linalg.norm(Y[i]))<.25*L: continue
        o[n]=float(ang(T[i],Y[i]))
    return o
def load(a='mp/refs.pkl',b='mp/refs2.pkl'):
    R=pickle.load(open(X+a,'rb')); Q=pickle.load(open(X+b,'rb')); return {k:consensus(R[k][1][0][MP],R[k][1][1][MP],*Q[k]) for k in R if k in Q}
def line(al): a=np.array(al); return 'limbs %d  median %.0f  75%% %.0f  90%% %.0f  over 30: %d (%.0f%%)'%(len(a),np.median(a),*np.percentile(a,[75,90]),(a>30).sum(),(a>30).mean()*100)
if __name__=='__main__':
    pre=sys.argv[1] if len(sys.argv)>1 else 'mp/j_'; C=load(); al=[]; O={}
    for k in W:
        V,l,a=C[k]; b=fit2(V,np.load(X+pre+k[:3]+'.npy'),W[k],k[:3] in MIR)
        if b is None: print(f'{k:24s} too few limbs that both detectors agree on'); continue
        d=degs(b); al+=d.values(); O[k]=b; print(f'{k:24s} p{b[1]:3d} limbs {len(d):2d} mean {np.mean(list(d.values())):3.0f}  '+'  '.join(f'{n} {x:.0f}' for n,x in d.items() if x>18)+('  [left/right of legs unclear]' if l else '')+('  [arms unclear]' if a else ''))
    print(line(al)); pickle.dump(O,open(X+'mp/g2.pkl','wb'))
