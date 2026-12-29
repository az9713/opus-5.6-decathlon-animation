import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'.')
import numpy as np, human, bpy
from rig import Rig
from act import *
h=human.Human(); V=h.V; r=Rig('t'); FY=0
se=Act([(0,dict(P=(0,0,.079),pel=(-14,0),chest=(34,0),head=(56,0),aL=(.52,.16,.075),aR=(.56,-.16,.075),sL=(60,50,6),sR=(60,50,6),spread=.15))],at=(0,0),face=0)
r.set(se.pose(0)); bpy.context.view_layer.update(); P,_=h.pose(r.joints())
q=[np.array(p) for p in r.joints()]; hip=(q[4]+q[8])/2; print('hip',hip.round(3),'lowest skin per segment',{k:round(float(P[h.W[:,j]>.6][:,2].min()),3) for k,j in human.SI.items() if (h.W[:,j]>.6).any()})
c=[i for i in range(len(V)) if abs(P[i,1])<.05]; c.sort(key=lambda i:P[i,2])
print('floor under him: lowest points near the middle')
for i in c[:16]: print(i,'posed',P[i].round(3),'rest-hip',(V[i]-h.R['pelvis'][0]).round(3),{k:round(float(h.W[i,j]),2) for k,j in human.SI.items() if h.W[i,j]>.02})
