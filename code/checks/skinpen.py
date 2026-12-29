"""skinpen.py STEP sNN[:a:b] ... : how deep the SKIN of one body part goes into another, on the real surface, picture by picture -> look/sp_<s>.txt"""
import bpy,sys,pickle,time; sys.dont_write_bytecode=True; ST=int(sys.argv[1]); SC=sys.argv[2:]; sys.path.insert(0,'.'); import numpy as np
from mathutils.bvhtree import BVHTree; from mathutils import Vector
from human import Human,elbows,NOW,SI,SEG
X='/tmp/decathlon_work/'; H=Human(); W=H.W; a=W.argmax(1); G={}
for i,n in enumerate(SEG):
    b,_,q=n.partition('.'); g={'upperarm2':'upper arm','upperarm':'upper arm','forearm2':'forearm'}.get(b,b)
    if b in ('pelvis','sp5','sp4','sp3','sp2','chest'): g='trunk'
    if b in ('head','neck3'): g='head'
    if b in ('neck','neck2','clav','scap'): continue
    G.setdefault((q+' '+g).strip(),[]).append(i)
vi={g:np.nonzero(np.isin(a,i)&(W.max(1)>.6))[0] for g,i in G.items()}; Fc=[f for f in H.F]; fl={}
lab=np.full(len(W),-1); names=list(G)
for k,g in enumerate(names): lab[np.isin(a,G[g])]=k
for f in Fc:
    k={lab[v] for v in f}
    if len(k)==1 and min(k)>=0: fl.setdefault(names[min(k)],[]).append(f)
P=[(k+' '+x,y) for k in 'LR' for x in ('hand','forearm') for y in ('L thigh','L shin','L foot','R thigh','R shin','R foot','trunk','head')]+[('L hand','R forearm'),('R hand','L forearm'),('L hand','R upper arm'),('R hand','L upper arm'),('L forearm','R forearm'),('L shin','R shin'),('L foot','R shin'),('R foot','L shin'),('L foot','R foot'),('L shin','R thigh'),('R shin','L thigh'),('L foot','R thigh'),('R foot','L thigh')]
HM={k:np.isin(a,[SI['hand.'+k],SI['forearm.'+k],SI['forearm2.'+k]])[:,None] for k in 'LR'}
def handed(d):
    "the hand in the shape it is drawn with"
    V=H.V
    for k,h in zip('LR',d.get('hands') or (None,None)):
        for n,w in (h or {}).items():
            if abs(w)>1e-3: V=V+HM[k]*w*H.shape(n)
    return V
C={g:vi[g][::(1 if 'hand' in g else 2)] for g in vi}; REST=H.V
for z in SC:
    s,*r=z.split(':'); Q=pickle.load(open(X+f'rec/{s}.pkl','rb'))['L']; out=[]; t0=time.time()
    for who,LQ in Q.items():
        hero=who in ('Hero','Younger'); O={}
        for i in range(int(r[0])-1 if r else 0,min(len(LQ),int(r[1])) if r else len(LQ),ST if hero else ST*4):
            q=LQ[i]
            if q is None: continue
            d,J=q['d'],q['J']; H.grip={'LR'[k]:g for k,g in d.get('grip',{}).items()}; H.held={'LR'[k]:g for k,g in d.get('held',{}).items()}; NOW[:]=[s,i]; H.elbow=elbows(who); H.solve(J,d['Rp'],d['Rc']); V=H.skin(handed(d),W); V=V[0] if isinstance(V,tuple) else V; T={}
            bb={g:(V[vi[g]].min(0)-.0,V[vi[g]].max(0)) for g in vi}
            for A,B in P:
                if (bb[A][0]>bb[B][1]).any() or (bb[B][0]>bb[A][1]).any(): continue
                if B not in T: T[B]=BVHTree.FromPolygons(V.tolist(),fl[B])
                m=0;c=0
                p=V[C[A]]; p=p[((p>bb[B][0])&(p<bb[B][1])).all(1)]
                for x in p:
                    l,n,_,ds=T[B].find_nearest(x.tolist(),.09)
                    if l is None or ds<.006: continue
                    if (Vector(x.tolist())-l).dot(n)<-.85*ds: c+=1; m=max(m,ds)
                if c>=3: O.setdefault((A,B),[]).append((i+1,m*100,c))
        for (A,B),v in O.items():
            w=[q for q in v if q[1]>1.2]
            if not w: continue
            m=max(w,key=lambda q:q[1]); runs=[]
            for q in w:
                if runs and q[0]-runs[-1][1]<=(ST if hero else ST*4)*2: runs[-1][1]=q[0]
                else: runs.append([q[0],q[0]])
            out.append((m[1],f'{s} {who:7s} {A+" in "+B:26s} deepest {m[1]:.1f} cm at {m[0]} | pictures '+', '.join(f'{x}-{y}' for x,y in runs[:9])))
    open(X+f'look/sp_{s}.txt','w').write('\n'.join(t for _,t in sorted(out,reverse=True))+'\n'); print(s,'%.0f s'%(time.time()-t0),len(out),'findings',flush=True)
