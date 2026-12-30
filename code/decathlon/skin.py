"""Skin of the athletes without Blender (dual-quaternion skinning, as in the Blender rig), and the arm correction that uses it.
untangle(): where a forearm or hand goes into the body, turn the upper arm and bend the elbow by the smallest amount that brings it out.
overlap.py is the independent test: it uses Blender's own skin and faces."""
from motion import *
from scipy.sparse import csr_matrix
from scipy.spatial import cKDTree
PARTS=dict(lowerarm='arm',wrist='arm',finger='arm',metacarpal='arm',upperarm='uarm',upperleg='thigh',lowerleg='shin',foot='foot',toe='foot')
def part(n):
    q=n[-1] if n.endswith(('.L','.R')) else ''
    return next((v+q for k,v in PARTS.items() if n.startswith(k)),'head' if n.startswith(('neck','head','jaw','eye','orb','levator','oculi','oris','risorius','temporalis','tongue','special')) else 'trunk')
def quat(R): return Rot.from_matrix(R.reshape(-1,3,3)).as_quat()[:,[3,0,1,2]]
def qmul(a,b): w,x,y,z=np.moveaxis(a,-1,0); W,X,Y,Z=np.moveaxis(b,-1,0); return np.stack([w*W-x*X-y*Y-z*Z,w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W],-1)
class Skin:
    def __init__(s,body):
        z=np.load(HERE+'/assets/skin.npz'); g=lambda k:z[body.name+'_'+k]; s.b=body; s.V=g('V'); s.T=g('T'); s.bones=[str(x) for x in g('bones')]; s.head=g('head'); s.par=g('par'); n=len(s.V)
        W=csr_matrix((g('W'),(g('I'),g('J'))),shape=(n,len(s.bones))); s.W=csr_matrix(W.multiply(1/np.maximum(W.sum(1),1e-9))); s.lab=np.array([part(s.bones[j]) for j in np.asarray(W.argmax(1)).ravel()])
        L=s.lab[s.T]; mix=(L!=L[:,:1]).any(1); s.edge=np.zeros(n,bool); s.edge[np.unique(s.T[mix])]=True
        s.edge[np.unique(s.T[s.edge[s.T].any(1)])]=True      # leave out two rings of vertices at the border of each part
    def bones_at(s,root,R,close=dict(L=.25,R=.25),clav=None):
        "dual quaternion of every bone, (n,bones,8)"
        G=rig_quats(s.b,R); G.update({} if clav is None else {'clavicle.L':clav,'shoulder01.L':clav}); n=len(R); M=[None]*len(s.bones); P=[None]*len(s.bones); Q=np.zeros((n,len(s.bones),8)); H=lambda b:s.head[s.bones.index(b)]
        ax={}
        for q in 'LR': w,i,p,k=H('wrist.'+q),H('finger2-1.'+q),H('finger5-1.'+q),H('finger3-1.'+q); f=unit(k-w); v=np.cross(f,unit(i-p)); ax[q]=unit(v*np.sign(-v[2]))
        for j,b in enumerate(s.bones):
            p=s.par[j]; g=G.get(b)
            if g is None:
                g=M[p] if p>=0 else np.broadcast_to(np.eye(3),(n,3,3))
                if b.startswith('finger'):
                    F,J=int(b[6]),int(b[8]); nx=b[:8]+str(J+1)+b[9:]; d=unit(H(nx)-s.head[j] if nx in s.bones else s.head[j]-H(b[:8]+str(J-1)+b[9:])); mx=(28,30,35)[J-1] if F==1 else (62,78,48)[J-1]; g=g@Rot.from_rotvec(np.outer(np.broadcast_to(close[b[-1]],n),unit(np.cross(d,ax[b[-1]])))*np.radians(mx)).as_matrix()
            M[j]=g; P[j]=root if p<0 else P[p]+M[p]@(s.head[j]-s.head[p]); r=quat(g); t=P[j]-g@s.head[j]
            if p>=0: r=r*np.where((r*Q[:,p,:4]).sum(1,keepdims=True)<0,-1,1)
            Q[:,j,:4]=r; Q[:,j,4:]=.5*qmul(np.c_[np.zeros(n),t],r)
        return Q
    def verts(s,Q,ix):
        n=len(Q); D=np.asarray(s.W[ix]@Q.transpose(1,0,2).reshape(Q.shape[1],-1)).reshape(len(ix),n,8).transpose(1,0,2); D=D/np.linalg.norm(D[...,:4],axis=-1,keepdims=True); r,d=D[...,:4],D[...,4:]; c=r*[1,-1,-1,-1]; v=np.broadcast_to(np.c_[np.zeros(len(ix)),s.V[ix]],r.shape); return qmul(qmul(r,v),c)[...,1:]+2*qmul(d,c)[...,1:]
def untangle(body,root,R,close=dict(L=.25,R=.25),arms='LR',rounds=14,margin=.006,reach=16,log='',clav=None):
    "works on half samples as well (120 per second), because a fast hand can go through a thigh between two samples"
    n=len(R); t=np.arange(2*n-1)/2/HZ; r2,R2=sample(root,R,t); m=len(t); s=Skin(body); X={q:np.zeros((m,4)) for q in 'LR'}; close={q:np.interp(np.arange(m)/2,np.arange(n),np.broadcast_to(close[q],n)) for q in 'LR'}; worst={}
    if clav is not None: clav=sample(root,np.repeat(clav[:,None],1,1),t)[1][:,0]
    keep=~s.edge; mv={q:np.flatnonzero((s.lab=='arm'+q)&keep) for q in 'LR'}; o0=body.fk(r2,R2); base=R2.copy()
    def pose():
        A=base.copy()
        for q in arms:
            u,f,h=(SI[k+q] for k in('uarm','farm','hand')); D=Rot.from_rotvec(X[q][:,:3]).as_matrix(); ax=np.einsum('nij,nj->ni',base[:,f],np.broadcast_to(body.R0['farm'+q][:,1],(m,3))); E=Rot.from_rotvec(ax*X[q][:,3:]).as_matrix(); A[:,u]=D@base[:,u]; A[:,f]=D@E@base[:,f]; A[:,h]=D@E@base[:,h]
        return A
    for q in arms*2:                                   # two passes: the second one sees the corrected other arm
        ti=np.flatnonzero((s.lab!='arm'+q)&~np.char.startswith(s.lab.astype(str),'uarm')&(s.lab!='footL')&(s.lab!='footR')); inv=np.full(len(s.V),-1); inv[ti]=np.arange(len(ti)); T=inv[s.T]; T=T[(T>=0).all(1)]; bd=s.edge[ti]; todo=np.arange(m); tree={}
        for k in range(rounds):
            A=pose(); o=body.fk(r2[todo],A[todo]); Q=s.bones_at(r2[todo],A[todo],{a:c[todo] for a,c in close.items()},None if clav is None else clav[todo]); P=s.verts(Q,mv[q]); dx=np.full((m,4),np.nan); deep=0; VT=None
            miss=[i for i,f in enumerate(todo) if f not in tree]
            if miss:
                VT=s.verts(Q[miss],ti)
                for i,v in zip(miss,VT):
                    fn=np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]); N=np.stack([sum(np.bincount(T[:,c],fn[:,a],len(ti)) for c in range(3)) for a in range(3)],1); lo,hi=P[i].min(0)-.02,P[i].max(0)+.02; w=np.flatnonzero(((v>lo-.12)&(v<hi+.12)).all(1)); tree[todo[i]]=(cKDTree(v[w]),v[w],unit(N[w]),bd[w]) if len(w)>3 else None
            for i,f in enumerate(todo):
                if tree[f] is None: continue
                K,v,N,e=tree[f]; d,j=K.query(P[i],distance_upper_bound=.2); ok=np.isfinite(d); ok[ok]&=~e[j[ok]]; y=np.flatnonzero(ok); g=((P[i][y]-v[j[y]])*N[j[y]]).sum(1); y=y[g<-.002]
                if not len(y): continue
                g=np.minimum(d[y],-((P[i][y]-v[j[y]])*N[j[y]]).sum(1)*1.5); deep=max(deep,g.max()); y=y[np.argsort(-g)[:40]]; g=np.sort(g)[::-1][:40]; nn=N[j[y]]; p=P[i][y]; ax=A[f,SI['farm'+q]]@body.R0['farm'+q][:,1]; J=np.c_[np.cross(p-o['sho'+q][i],nn),((np.cross(ax,p-o['elb'+q][i]))*nn).sum(1)]; w=g/g.max(); dx[f]=np.linalg.solve((J*w[:,None]).T@J+np.diag([.0006,.0006,.0006,.0012])*w.sum(),J.T@(w*(g+margin)))
            hit=np.flatnonzero(~np.isnan(dx[:,0])); worst.setdefault(q,[]).append(round(1000*deep))
            if deep<.004: break
            near=hit[np.abs(np.arange(m)[:,None]-hit[None]).argmin(1)]; w=np.clip(1-np.abs(np.arange(m)-near)/reach,0,1); X[q]+=gaussian_filter1d(np.nan_to_num(dx)[near]*(w*w*(3-2*w))[:,None],3.,axis=0)*np.clip(np.linalg.norm(dx[near],axis=1),0,.35)[:,None]/np.maximum(np.linalg.norm(dx[near],axis=1),1e-9)[:,None]
            todo=np.flatnonzero(np.abs(np.arange(m)-near)<=reach+4)
    out=R.copy(); A=pose()[::2]
    for q in arms:
        for k in('uarm','farm','hand'): out[:,SI[k+q]]=A[:,SI[k+q]]
    print('  untangle %s deepest per round, mm: %s; largest turn %s deg'%(log,worst,{q:round(float(np.degrees(np.linalg.norm(X[q][:,:3],axis=1).max()))) for q in arms}),flush=True); return out
