"""two people: does one athlete's skin lie inside the other's? every picture of a scene; and lowest skin of kneeling/planted parts (floating)"""
import bpy,sys; s=sys.argv[1]; a_,b_=int(sys.argv[2]),int(sys.argv[3]); src=open('/tmp/decathlon_work/nine/skinpen.py').read().split('for z in SC:')[0]; sys.argv=['x','1']; exec(src)
D=pickle.load(open(X+f'rec/{s}.pkl','rb'))['L']; F=[f for g in fl for f in fl[g]] if isinstance(fl,dict) else None; R={}
for i in range(a_-1,b_):
    S={}
    for who,Q in D.items():
        q=Q[i] if i<len(Q) else None
        if q is None or abs(q['J'][0][1])>30: continue
        d,J=q['d'],q['J']; H.grip={'LR'[k]:g for k,g in d.get('grip',{}).items()}; H.held={}; NOW[:]=[s,i]; H.elbow=elbows(who); H.solve(J,d['Rp'],d['Rc']); S[who]=H.skin(handed(d),W)
    for A in S:
        for B in S:
            if A==B: continue
            lo,hi=S[B].min(0),S[B].max(0); p=S[A]; p=p[((p>lo)&(p<hi)).all(1)]
            if not len(p): continue
            T=BVHTree.FromPolygons(S[B].tolist(),F); m=0
            for x in p:
                l,n,_,ds=T.find_nearest(x.tolist(),.06)
                if l is not None and (Vector(x.tolist())-l).dot(n)<-.85*ds: m=max(m,ds)
            if m>.004: R.setdefault((A,B),[]).append((i+1,m*100))
for k,v in R.items(): z=max(v,key=lambda q:q[1]); print('CL',s,k,len(v),f'pictures {v[0][0]}-{v[-1][0]}, deepest {z[1]:.1f} cm at {z[0]}')
