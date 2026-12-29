import sys; sys.argv=['x']; exec(open('/tmp/decathlon_work/nine/g2.py').read().split("if __name__")[0]); O={}
for p in 1,2,3,4: O.update(pickle.load(open(X+f'mp/hold_{p}.pkl','rb')))
own=[]; o3=[]; w=[]; win=tot=0; M=lambda d:np.mean(list(d.values()))
for n in sorted(O):
    t=O[n]
    if t[1] is None: print(n,t[0],'too few limbs both detectors agree on'); continue
    d=t[2]; own+=d.values(); o3+=t[4].values(); 
    for z,e in t[3].items():
        if e: w+=e.values(); tot+=1; win+=M(t[4])<M(e)
    print(f'{n:3d} {t[0]:22s} p{t[1][1]:3d} limbs {len(d)} mean {M(d):3.0f}   '+'  '.join(f'{k} {x:.0f}' for k,x in d.items() if x>25))
print('OWN EVENT   (fine search)  ',line(own)); print('OWN EVENT   (coarse search)',line(o3)); print('WRONG EVENT (coarse search)',line(w)); print('own event beats a wrong event: %d of %d pairs'%(win,tot))
