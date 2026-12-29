"""where in time is the new body outside the range of real athletes"""
import pickle,sys; from mo import *
for s in sys.argv[1:]:
    o=pickle.load(open(X+f'mp/mo_{s}.pkl','rb')); F,g=o['j']; bad=g>o['lim']; print(s,'pictures',F[0],F[-1])
    for a in range(F[0],F[-1],12):
        m=(F>=a)&(F<a+12)
        if m.any(): print('  %3d-%3d outside %3d%%  '%(a,a+11,100*bad[m].any(1).mean()),' '.join('%s %.0f'%(NM[k].replace('upper arm','UA').replace('forearm','FA'),g[m,k].max()) for k in range(11) if bad[m,k].mean()>.2))
