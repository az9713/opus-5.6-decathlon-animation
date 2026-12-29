src=open('/tmp/decathlon_work/nine/w_measure.py').read().split("print('fr")[0]; exec(src); H_=A('Hero'); _s=A.show; got={}
def sh(a,d,*k,**kk):
    if a.nm=='Hero' and 'd' not in got: got['d']=1; _s(a,d,*k,**kk); got['q']={k_:np.array(v) for k_,v in A.q.items()} if isinstance(A.q,dict) else A.q; return
    return _s(a,d,*k,**kk)
A.show=sh; T=float(sys.argv[1]); down={'L':1,'R':1}; ev=[]; hp=None; hips=[]
for j in range(int(T*48)):
    got.clear(); f(j/48); q=got.get('q')
    if q is None: down={'L':1,'R':1}; hp=None; continue
    x=(q['hipL']+q['hipR'])/2
    if hp is not None and np.linalg.norm(x-hp)>.5: down={'L':1,'R':1}
    hp=x; hips.append((j/48,x[2]))
    for s in 'LR':
        z=min(q['toe'+s][2],q['ank'+s][2]-.05)
        if not down[s] and z<.035: down[s]=1; ev.append((round(j/48,2),s))
        elif down[s] and z>.07: down[s]=0
print('F',os.environ['SCENE'],' '.join('%.2f%s'%e for e in ev))
print('Z',os.environ['SCENE'],' '.join('%.1f:%.2f'%h for h in hips[::12]))
