import sys; sys.path.insert(0,'/tmp/decathlon'); import numpy as np, human
H=human.Human(); v=H.V; print('stature %.3f'%(v[:,2].max()-v[:,2].min()))
W=H.W[:,human.SI['hand.L']]; o,R,_=H.R['hand.L']
u=np.linalg.norm
for sh in ('relax','blade','open','flick','run'):
    H.fingers(sh,False); j=H.jn; w=o
    tip=[u(j['L',f][3]-j['L',f][0]) for f in range(1,6)]; k3=u(j['L',3][0]-w)
    print(sh,'wrist-knuckle3 %.1f'%(k3*100),'finger lengths thumb..little cm',np.round(np.array(tip)*100,1))
    d=[(j['L',f][3]-j['L',f][0]) for f in range(2,6)]; d=[x/u(x) for x in d]; print('   angle between neighbours',[round(float(np.degrees(np.arccos(np.clip(a.dot(b),-1,1))))) for a,b in zip(d,d[1:])],'tip gaps cm',[round(100*u(j['L',a][3]-j['L',a+1][3]),1) for a in (2,3,4)])
H.fingers('open',False); jn=H.jn; seg=[[round(100*u(jn['L',f][i+1]-jn['L',f][i]),1) for i in range(3)] for f in range(1,6)]; print('segments',seg); print('knuckle row width 2-5 %.1f'%(100*u(jn['L',2][0]-jn['L',5][0])))
vv=H.V+H.shape('open'); hv=vv[W>.6]; rel=(hv-o)@R; print('hand skin length %.1f  (along -z) width y %.1f'%(-100*rel[:,2].min(),100*np.ptp(rel[:,1])))
f=[100*u(H.jn['L',i][0]-H.jn['L',i][3]) for i in range(2,6)]
