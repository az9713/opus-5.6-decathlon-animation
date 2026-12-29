import pickle,numpy as np; X='/tmp/decathlon_work/'; exec(open(X+'nine/ground.py').read().split('def cams')[0].split('"""',2)[2])
Q=pickle.load(open(X+'mp/refs2.pkl','rb')); al=[]; bad=[]
for k in W:
    if k not in Q: print(k,'not found by the second detector'); continue
    p,v=R[k][1]; A=segs(p[MP]); B=segs(Q[k][0]); L=np.linalg.norm(A[0])
    for i,(n,a,b) in enumerate(SEG):
        if n in('shoulders','hips'): continue
        if min(v[MP][list(a+b)])<.45 or min(Q[k][1][list(a+b)])<.4 or np.linalg.norm(A[i])<.25*L or np.linalg.norm(B[i])<.2*L: continue
        d=np.degrees(np.arccos(np.clip(A[i]@B[i]/np.linalg.norm(A[i])/np.linalg.norm(B[i]),-1,1))); al.append(d)
        if d>20: bad.append((k,n,round(float(d))))
a=np.array(al); print('two detectors, same limb: n %d median %.1f  75%% %.1f  90%% %.1f'%(len(a),np.median(a),*np.percentile(a,[75,90]))); print(bad)
