"""3D joints of the hero in every picture -> mp/jo_<scene>.npy (n,13,3): shL shR elL elR wrL wrR hipL hipR knL knR anL anR head"""
import sys,pickle; sys.dont_write_bytecode=True; sys.path.insert(0,'.'); import numpy as np
from human import Human,elbows,NOW
X='/tmp/decathlon_work/'; H=Human()
for n in sys.argv[1:]:
    Q=pickle.load(open(X+f'rec_old/{n}.pkl','rb'))['L']; Q=Q.get('Hero') or Q['Younger']; O=np.full((len(Q),13,3),np.nan)
    for i,q in enumerate(Q):
        if q is None: continue
        d,J=q['d'],q['J']; H.grip={'LR'[k]:g for k,g in d.get('grip',{}).items()}; H.held={'LR'[k]:g for k,g in d.get('held',{}).items()}; NOW[:]=[n,i]; H.elbow=elbows('Hero'); H.solve(J,d['Rp'],d['Rc'])
        a=[H.arm[k][j] for j in range(3) for k in 'LR']; O[i]=np.array(a+[J[4],J[8],J[5],J[9],J[6],J[10],H.T['head'][1]@np.array((.02,0,.1))+H.T['head'][0]])
    np.save(X+f'mp/jo_{n}.npy',O); print(n,O.shape,flush=True)
