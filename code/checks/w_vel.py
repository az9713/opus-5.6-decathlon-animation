"""SCENE=s02 python vel.py FIRST LAST : centimetres each body part moves per film frame (find stalls, jumps, sliding feet)"""
src=open('/tmp/decathlon_work/nine/w_measure.py').read().split("print('fr")[0]; exec(src)
p=None; a,b=int(sys.argv[1]),int(sys.argv[2])
for x in range(a,b+1):
    f((x-1)/24); q=np.array([A.q[n] for n in N if n not in('fx','fz')]); c=np.array(film.com(A.d)) if hasattr(film,'com') else q.mean(0)
    if p is not None:
        v=(q-p)*100; sp=np.linalg.norm(v,axis=1); names=[n for n in N if n not in('fx','fz')]
        print('V',x,'com xyz',np.round((c-pc)*100,1),'speed',round(float(np.linalg.norm(c-pc))*100,1),'| toeL',round(float(sp[names.index('toeL')]),1),'z',round(float(q[names.index('toeL')][2]),2),'toeR',round(float(sp[names.index('toeR')]),1),'z',round(float(q[names.index('toeR')][2]),2),'| wrL',round(float(sp[names.index('wrL')]),1),'wrR',round(float(sp[names.index('wrR')]),1))
    p=q; pc=c
