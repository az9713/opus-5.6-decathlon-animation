"""mo2.py sNN : thresholds from athlete against OTHER athletes (or other trials when only 1-2 athletes), then our new and old body, then injected faults"""
import sys; from mo import *; s=sys.argv[1]; ev,win,mir=EV[s]; R=refs(ev,2); HELD=('S15','S21','S22','S23','S13','S16','S19','S17','S01','S18','S20') if '-held' in sys.argv else None
if HELD: R={a:v for a,v in R.items() if a in HELD}
rng=np.random.default_rng(1)
P={a:np.concatenate([x for _,x,_ in v]) for a,v in R.items()}; S={}
for a,x in P.items(): S[a]=np.concatenate([segs(x)]+([segs(mirror(x))] if mir else []))
own=[]
if len(P)>2:
    for a in P:
        q=S[a]; q=q[rng.permutation(len(q))[:700]]; own.append(near(q,np.concatenate([S[b] for b in S if b!=a]))[1])
    how='athlete vs other athletes'
else:
    T=[(a,f,segs(x)) for a,v in R.items() for f,x,_ in v]
    for i,(a,f,q) in enumerate(T): own.append(near(q[::2],np.concatenate([t[2] for j,t in enumerate(T) if j!=i and (t[0]!=a or len(P)==1)]))[1])
    how='athlete vs other athlete' if len(P)==2 else 'throw vs other throws of the same athlete'
own=np.concatenate(own); lim=np.maximum(np.percentile(own,99,axis=0),20); B=np.concatenate(list(S.values()))
def run(pre):
    J=np.load(X+f'mp/{pre}_{s}.npy')[:,:12]; F=np.arange(win[0]-1,min(win[1],len(J))); F=F[np.isfinite(J[F]).all((1,2))]; q=segs(J[F]); i,g=near(q,B); return F+1,q,g
out={'lim':lim,'own':own,'how':how}
print(f'== {s} {how}: per limb median %.0f, 99%% %.0f'%(np.median(own[:,3:]),np.percentile(own[:,3:],99)))
for pre in ('jo','before_mocap/j','j'):
    F,q,g=run(pre); bad=g>lim; out[pre]=(F,g); L=['%s %d%% (worst %.0f at %d, limit %.0f)'%(NM[k],round(100*bad[:,k].mean()),g[:,k].max(),F[g[:,k].argmax()],lim[k]) for k in range(11) if bad[:,k].mean()>.03]
    print({'jo':' OLD body','j':' NOW','before_mocap/j':' BEFORE'}[pre],'median %.0f | pictures with a limb outside: %.0f%% |'%(np.median(g[:,3:]),100*bad.any(1).mean()),'; '.join(L))
# injected faults in real athlete poses (truth: correct) -> how many are caught (per picture)
pw={}
a0=list(S)[0]; q0=np.concatenate([S[a][rng.permutation(len(S[a]))[:300]] for a in S])[:900]; rest=B
_,gb=near(q0,rest) if len(P)<=2 else (0,np.concatenate([near(S[a][rng.permutation(len(S[a]))[:100]],np.concatenate([S[b] for b in S if b!=a]))[1] for a in S])); pw[0]=float((gb>lim).any(1).mean())
for d in (30,45,60,90):
    hit=[]
    for a in S:
        q=S[a][rng.permutation(len(S[a]))[:240]].copy(); k=rng.integers(3,11,len(q)); r=np.arange(len(q)); u=q[r,k]; v=np.cross(u,rng.normal(size=u.shape)); v/=np.linalg.norm(v,axis=1,keepdims=True); t=np.radians(d); q[r,k]=u*np.cos(t)+v*np.sin(t)
        oth=np.concatenate([S[b] for b in S if b!=a]) if len(P)>1 else B; hit.append((near(q,oth)[1]>lim).any(1))
    pw[d]=float(np.concatenate(hit).mean())
print(' injected fault caught: '+'  '.join(f'{d} deg {100*v:.0f}%' for d,v in pw.items()),'(0 deg = false alarm)'); out['pw']=pw; pickle.dump(out,open(X+f'mp/mo_{s}.pkl','wb'))
