# distance hand - pole along the vault, and hands / legs against bar and pole
src=open('/tmp/decathlon_work/nine/w_measure.py').read().split("print('fr")[0]; exec(src)
V=f.vault; Hh=A('Hero'); V3=film.V3
def seg(a,b,c,d):
    best=9
    for s in np.linspace(0,1,15):
        p=a+(b-a)*s; w=d-c; t=np.clip(np.dot(p-c,w)/np.dot(w,w),0,1); best=min(best,np.linalg.norm(p-c-w*t))
    return best
for q in np.arange(-.45,1.25,.05):
    V.err=V.err0=0; d,ps=V(q); A.show(Hh,d); J=A.q; P=[np.array(p) for p in ps[:-1]]; m=lambda a,b:100*min(seg(J[a],J[b],P[i],P[i+1]) for i in range(0,len(P)-1))
    print('E %.2f miss %.1f %.1f cm | pole to thighL %.0f shinL %.0f thighR %.0f shinR %.0f'%(q,V.err*100,V.err0*100,m('hipL','kneeL'),m('kneeL','ankL'),m('hipR','kneeR'),m('kneeR','ankR')))
for q in np.arange(1.6,2.3,.04):
    d,ps=V(q); g=[np.array(film.V3(d['wrist'][i])) for i in (0,1)]; e=[np.array(film.act.bend2(film.shoulder(d,i),d['wrist'][i],d['elbow'][i],film.act.UPARM,film.act.FOREARM)) for i in (0,1)]; tip=[w+(w-k)/np.linalg.norm(w-k)*.17 for w,k in zip(g,e)]
    print('B %.2f'%q,' '.join('%s wrist x%+.2f z%+.2f tip x%+.2f z%+.2f'%('LR'[i],g[i][0]-50.45,g[i][2]-5.0,tip[i][0]-50.45,tip[i][2]-5.0) for i in (0,1)))
