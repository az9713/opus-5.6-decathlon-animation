import os; os.environ['HOLD']=''; from mo import *
n1=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-9)
for ev in ('sd','sprint','hurdle','shotput','discus','javelin','running'):
    E=[]
    for a,v in refs((ev,),3).items():
        for f,x,_ in v:
            m=(x[:,0]+x[:,1])/2-(x[:,6]+x[:,7])/2; up=n1(m); r=n1(x[:,1]-x[:,0]); fw=n1(np.cross(up,r))
            for s,e in ((0,2),(1,3)): u=n1(x[:,e]-x[:,s]); e_=np.degrees(np.arctan2(-(u*fw).sum(1),-(u*up).sum(1))); l=np.degrees(np.arcsin(np.clip(abs((u*r).sum(1)),0,1))); k=(l<50)&(e_<170); E.append(e_[k])
    E=np.concatenate(E); print(ev,'upper arm behind trunk: 99%% %.0f, 99.9%% %.0f, max %.0f'%(*np.percentile(E,[99,99.9]),E.max()))
