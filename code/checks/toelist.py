import sys,pickle,os; sys.path.insert(0,'.'); import bpy,numpy as np; from human import *; X='/tmp/decathlon_work/'; H=Human()
for s in sys.argv[1:]:
    Q=pickle.load(open(X+f'rec/{s}.pkl','rb'))['L']; Q=Q.get('Hero') or Q['Younger']; I=[int(f[4:8]) for f in os.listdir(X+'sweep') if f.startswith(s)]; o=[]; mx=0
    for i,q in enumerate(Q):
        if q is None: continue
        d,J=q['d'],q['J']; NOW[:]=[s,i]; H.elbow={}; H.grip={}; H.held={}; H.solve(J,d['Rp'],d['Rc']); t=np.degrees(max(H.toe.values())); mx=max(mx,t)
        if t>12 and i+1 in I: o.append(i+1)
    print('T',s,'largest bend %.0f'%mx,sorted(o),flush=True)
