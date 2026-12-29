"""part 0: detections. part 1..4: fits, one quarter of the photos each"""
import sys; part=int(sys.argv[1]); sys.argv=['x']; exec(open('/tmp/decathlon_work/nine/g2.py').read().split("if __name__")[0])
import os; sys.path.insert(0,X+'nine')
src2=open(X+'nine/hold3.py').read(); PK=eval(src2.split('PK=')[1].split('\n')[0]); RG=eval(src2.split('RG=')[1].split('\n')[0])
if part==0:
    from measure import det1; from PIL import Image; P=pickle.load(open(X+'hold/people.pkl','rb')); H={}
    for n in PK:
        f,i,K,Cf=P[n]; im=Image.open(X+f'hold/{f}.jpg').convert('RGB'); q=K[Cf>.5]; m=(q.min(0)+q.max(0))/2; z=np.ptp(q,axis=0).max(); best=None
        for g in (.75,.6,1.):
            r=z*g+10; c=im.crop([int(m[0]-r),int(m[1]-r),int(m[0]+r),int(m[1]+r)]).resize((640,640)); d=det1(c,0)
            if d is None: continue
            p=d[0]*(2*r/640)+m-r; e=min(np.median(np.linalg.norm(p[MP][ix]-K,axis=1)) for ix in (range(12),SW['legs'],SW['arms'],[1,0,3,2,5,4,7,6,9,8,11,10]))/z
            if best is None or e<best[0]: best=(e,p,d[1])
        if best is None or best[0]>.2: print(n,f,'dropped: the two detectors do not see the same person'); continue
        H[n]=(f,None,best[1],best[2],K,Cf)
    pickle.dump(H,open(X+'mp/hold.pkl','wb')); print(len(H),'of',len(PK)); sys.exit()
H=pickle.load(open(X+'mp/hold.pkl','rb')); CMf=CM.astype(np.float32); C8=CMf[::3]
def prep(s,st,cm): 
    a,b=RG[s]; J=np.load(X+f'mp/j_{s}.npy'); F=np.arange(a-1,min(b,len(J)),st); S=segs(J[F][:,:12]); g=np.isfinite(S).all((1,2)); return F[g],np.einsum('cij,fsj->cfsi',cm,S[g].astype(np.float32))
def best(V,FY,mir):
    F,Y=FY; B=None; YY=(Y*Y).sum(-1)
    for T0,w0 in V:
        for m in ((0,1) if mir else (0,)):
            T,w=T0,w0
            if m: T=T[MX].copy(); T[1:3]*=-1; w=w[MX]
            if w[3:].sum()<4: continue
            T=T.astype(np.float32); w=w.astype(np.float32); num=np.einsum('cfsi,si->cf',Y,T*w[:,None]); den=YY@w; tt=(w[:,None]*T*T).sum(); sc=np.maximum(num/den,1e-6); r=np.sqrt(np.maximum(sc*sc*den-2*sc*num+tt,0)/tt); c,f=np.unravel_index(np.nanargmin(r),r.shape)
            if B is None or r[c,f]<B[0]: B=(float(r[c,f]),int(F[f])+1,int(c),m,float(sc[c,f]),w,T,Y[c,f]*sc[c,f])
    return B
if __name__=='__main__':
    O={}; own={}; oth={}
    for n in sorted(H)[part-1::4]:
        f,_,p,v,K,Cf=H[n]; s=f[:3]; V,l,ar=consensus(p[MP],v[MP],K,Cf)
        if s not in own: own[s]=prep(s,1,CMf)
        b=best(V,own[s],s in MIR)
        if b is None: O[n]=(f,None,None,None); continue
        e={}
        for z in RG:
            if z==s or (s in ('s01','s05','s10','s06') and z in ('s01','s05','s10','s06')): continue
            if z not in oth: oth[z]=prep(z,3,C8)
            q=best(V,oth[z],z in MIR); e[z]=degs(q) if q else {}
        if s not in oth: oth[s]=prep(s,3,C8)
        O[n]=(f,b,degs(b),e,degs(best(V,oth[s],s in MIR)))
    pickle.dump(O,open(X+f'mp/hold_{part}.pkl','wb'))
