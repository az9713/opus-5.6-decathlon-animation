import bpy,sys; sys.path.insert(0,'.'); src=open('/tmp/decathlon_work/nine/skinpen.py').read().split('for z in SC:')[0]; s_,a_,b_=sys.argv[1:4]; sys.argv=['x','1']; exec(src)
s=s_; Q=pickle.load(open(X+f'rec/{s}.pkl','rb'))['L']['Hero']; un=lambda v:v/np.linalg.norm(v)
for i in range(int(a_)-1,int(b_),2):
    d,J=Q[i]['d'],Q[i]['J']; H.grip={'LR'[k]:g for k,g in d.get('grip',{}).items()}; H.held={'LR'[k]:g for k,g in d.get('held',{}).items()}; NOW[:]=[s,i]; H.elbow=elbows('Hero'); H.solve(J,d['Rp'],d['Rc']); C=H.T['chest'][1]; o=[]; tk=un(H.T['chest'][0]-H.T['pelvis'][0])
    for k in 'LR':
        S,E,W_=[np.array(q) for q in H.arm[k]]; u=C.T@un(E-S); sg=1 if k=='L' else -1; o.append('%s fwd %+.2f out %+.2f up %+.2f | behind chest %3.0f, elbow %3.0f'%(k,u[0],u[1]*sg,u[2],np.degrees(np.arcsin(max(0,-u[0]))),np.degrees(np.arccos(un(E-S)@un(W_-E)))))
    print(i+1,*o,'| back bent %.0f'%np.degrees(np.arccos(tk@C[:,2])))
