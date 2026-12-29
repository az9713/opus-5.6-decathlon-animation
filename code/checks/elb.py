import sys,pickle; sys.path.insert(0,'.'); sys.argv=['x']; import numpy as np; from human import *; X='/tmp/decathlon_work/'; H=Human(); H.want=True
Q=pickle.load(open(X+'rec/s03.pkl','rb'))['L']['Hero']
for i in (20,100,112):
    q=Q[i]; d=q['d']; H.grip={'LR'[k]:g for k,g in d.get('grip',{}).items()}; H.held={'LR'[k]:g for k,g in d.get('held',{}).items()}; H.cand={}; H.solve(q['J'],d['Rp'],d['Rc']); co,dr,z=H.cand['R']; J=q['J']; print(i,'S-W',np.round(np.linalg.norm(J[15]-J[17]),3),'dir',np.round(z,2),'mode',H.held); print('  '.join(f"{np.round(v,1)}:{c:.1f}" for v,c in zip(dr[::2],co[::2])))
