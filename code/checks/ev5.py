import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/tmp/decathlon'); from film import *
v=lambda t:6.6-5.0*sm(t,.3,1.7); c=run(98.0,.1,v,lambda t:1.7-.6*sm(t,.3,1.7),lambda t:.65-.6*sm(t,.2,1.5),9)
for f in (0,1): print('LR'[f],[tuple(round(z,3) for z in e) for e in c.ev[f] if .6<e[0]<2.6])
for t in (.9,1.1,1.2,1.3,1.4,1.5,1.6,1.7,1.8): print(t,round(c.at(c.X,t),3),round(c.height(t),3))
