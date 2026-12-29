"""skin below the ground, every picture, by body part (feet are covered by shoes with their own sole)"""
import bpy,sys; S_=sys.argv[1:]; src=open('/tmp/decathlon_work/nine/skinpen.py').read().split('for z in SC:')[0]; sys.argv=['x','1']; exec(src)
for s in S_:
    for who,Q in pickle.load(open(X+f'rec/{s}.pkl','rb'))['L'].items():
        O={}
        for i,q in enumerate(Q):
            if q is None or abs(q['J'][0][1])>30: continue
            if min(p[2] for p in q['J'][4:18])>.16 : continue
            d,J=q['d'],q['J']; H.grip={'LR'[k]:g for k,g in d.get('grip',{}).items()}; H.held={'LR'[k]:g for k,g in d.get('held',{}).items()}; NOW[:]=[s,i]; H.elbow=elbows(who); H.solve(J,d['Rp'],d['Rc'])
            V=H.skin(handed(d),W)
            for g in vi:
                m=-V[vi[g]][:,2].min()*100
                if m>.8: O.setdefault(g,[]).append((i+1,m))
        for g,v in O.items():
            m=max(v,key=lambda z:z[1]); print(f'{s} {who} {g}: {len(v)} pictures {v[0][0]}-{v[-1][0]}, {m[1]:.1f} cm at {m[0]}',flush=True)
