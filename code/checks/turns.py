import pickle,sys; sys.path.insert(0,'.'); import numpy as np; from human import Human,elbows,NOW
X='/tmp/decathlon_work/'; n=sys.argv[1]; a,b=int(sys.argv[2]),int(sys.argv[3]); Q=pickle.load(open(X+f'rec/{n}.pkl','rb'))['L']['Hero']; H=Human(); pr=None
for i in range(a-1,b):
    q=Q[i]; d,J=q['d'],q['J']; H.grip={'LR'[k]:g for k,g in d.get('grip',{}).items()}; H.held={'LR'[k]:g for k,g in d.get('held',{}).items()}; NOW[:]=[n,i]; H.elbow=elbows('Hero'); H.solve(J,d['Rp'],d['Rc']); T={z:H.T[z][1] for z in H.T}
    if pr: print(i+1,'x %.2f'%d['P'][0],' '.join('%s %3.0f'%(z,np.degrees(np.arccos(np.clip((np.trace(T[z]@pr[z].T)-1)/2,-1,1)))) for z in ('foot.L','foot.R','shin.L','upperarm.L','forearm.L','upperarm.R','forearm.R')),'| plant',d['plant'],'pitch',np.round(d['pitch']).tolist(),'elbow L %.0f'%(180-np.degrees(np.arccos(np.clip(np.dot(*[v/np.linalg.norm(v) for v in (H.arm['L'][0]-H.arm['L'][1],H.arm['L'][2]-H.arm['L'][1])]),-1,1)))))
    pr=T
