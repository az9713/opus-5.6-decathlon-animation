"""knee angle, thigh angle, ankle height over one step for a runner: gait.py speed cadence effort"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/tmp/decathlon'); import film,numpy as np,math
from rig import *
v,c,e=map(float,sys.argv[1:4]); r=film.run(0,.1,v,c,e,3,0); ev=[k for k in r.ev[1] if k[0]>.5]; a,b=ev[0][0],ev[1][0]; to=ev[0][1]
print('contact %.0f ms flight %.0f ms step %.2f m | lands %.2f m ahead, leaves %.2f behind'%(1e3*(to-a),1e3*((b-a)/2-(to-a)),v/c/2,ev[0][2]-r.at(r.X,a),r.at(r.X,to)-ev[0][2]))
for i in range(25):
    t=a+(b-a)*i/24; d=r.pose(t); h=d['P']+d['Rp']@film.V3((0,-.09,-.04)); k=d['ankle'][1]; L=(k-h).length; q=math.degrees(2*math.asin(min(1,L/.9))); kn=film.kneept(d,1); th=math.degrees(math.atan2(kn.x-h.x,h.z-kn.z)); print('%s %3.0f%% knee %3.0f thigh %+3.0f ankle z %.2f x %+.2f pitch %3.0f hipz %.3f'%('STAND' if t<=to else 'swing',100*i/24,q,th,k.z,k.x-h.x,d['pitch'][1],h.z))
