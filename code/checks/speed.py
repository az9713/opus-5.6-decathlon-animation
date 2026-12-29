"""how far real limbs turn within one film picture (1/24 s)"""
from mo import *
S={'foot':((18,19),(36,37)),'shin':((9,15),(27,33)),'thigh':((6,9),(24,27)),'upper arm':((68,73),(53,58)),'forearm':((73,77),(58,62)),'hand':((77,80),(62,65))}
print('99.9 % / most, degrees per 1/24 s'); 
for ev in ('sd','sprint','hurdle','running','shotput','discus','javelin'):
    A={k:[] for k in S}
    for f in glob.glob(D+ev+'/*/*.npy'):
        x=np.load(f)/1000; t=np.arange(0,len(x)-1,2.5); i=t.astype(int); w=(t-i)[:,None,None]; y=x[i]*(1-w)+x[i+1]*w
        for k,v in S.items():
            for a,b in v: d=y[:,b]-y[:,a]; d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; A[k].append(np.degrees(np.arccos(np.clip((d[1:]*d[:-1]).sum(1),-1,1))))
    print('%-8s'%ev,'  '.join('%s %.0f/%.0f'%(k,np.percentile(np.concatenate(v),99.9),np.concatenate(v).max()) for k,v in A.items()))
