import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'.')
import numpy as np, human
from rig import Rig
from act import *
h=human.Human(); V=h.V; E=set()
for f in h.F:
    for a,b in zip(f,f[1:]+f[:1]): E.add((min(a,b),max(a,b)))
E=np.array(sorted(E)); L0=np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1)
o=h.R['pelvis'][0]; print('hip',o.round(3),'low torso verts'); c=[i for i in range(len(V)) if abs(V[i,1])<.03 and -.22<V[i,2]-o[2]<0.0]
c.sort(key=lambda i:V[i,2])
for i in c[:14]: print(i,(V[i]-o).round(3),{k:round(float(h.W[i,j]),2) for k,j in human.SI.items() if h.W[i,j]>.02})
np.save('/tmp/decathlon_work/final/E.npy',E)
