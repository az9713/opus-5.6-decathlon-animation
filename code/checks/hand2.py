import sys,os,json; sys.path.insert(0,os.environ.get('DEC','/tmp/decathlon')); import numpy as np, human
H=human.Human(); W=json.load(open(human.MH/'rigs/default_weights.mhw'))['weights']; u=np.linalg.norm
H.fingers('blade'); full=H.v+H.fingers('blade')-H.fingers('relax'); H.fingers('blade',False); J=H.jn; wr=H.R['hand.L'][0]
# straight-hand frame: distance along wrist -> knuckle3 -> tip
ax=human.unit(J['L',3][3]-wr); al=lambda p:(p-wr)@ax
w=lambda b:{i:x for i,x in W.get(b+'.L',[])}
tip=max(al(full[i]) for i in w('finger3-3')); 
webs=[]
for a,b in ((2,3),(3,4),(4,5)):
    A,B=w(f'finger{a}-1'),w(f'finger{b}-1'); c=[i for i in A if i in B and A[i]>.12 and B[i]>.12]; webs.append(max(al(full[i]) for i in c) if c else None)
print('wrist joint to tip %.1f cm; webs at'%(tip*100),[None if x is None else round(x*100,1) for x in webs],'-> visible middle finger %.1f cm = %.0f%% of hand'%(100*(tip-np.mean([x for x in webs[:2] if x])),100*(tip-np.mean([x for x in webs[:2] if x]))/tip))
for f in range(1,6):
    for j in (2,3):
        o=J['L',f][j-1]; d=human.unit(J['L',f][j]-o); P=np.array([full[i] for i,x in w(f'finger{f}-{j}').items() if x>.6]); r=P-o; r-=np.outer(r@d,d); print('finger',f,'segment',j,'mean radius mm %.1f'%(1000*np.mean(u(r,axis=1))),end=' | ')
    print()
P=np.array([full[i] for b in ('metacarpal1','metacarpal4') for i,x in w(b).items()]); k=J['L',2][0]-J['L',5][0]; k=k/u(k); Q=np.array([full[i] for f in (2,3,4,5) for i,x in w(f'finger{f}-1').items() if x>.3]); print('palm width at knuckles %.1f cm'%(100*np.ptp(Q@k)))
