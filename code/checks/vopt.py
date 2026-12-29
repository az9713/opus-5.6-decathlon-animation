import sys; sys.dont_write_bytecode=True; sys.argv=['x']; sys.path.insert(0,'.'); import film,act,math,numpy as np; from mathutils import Matrix,Vector as V
class A:
    def __init__(a,*k,**q): pass
    def show(a,*k,**q): pass
class S(film.Stadium):
    def __init__(a,**k): super().__init__(crowd=0)
    def cheer(a,*k): pass
film.Athlete=A; film.Stadium=S; f=film.SCENES['s08'][1](); cl=dict(zip(f.__code__.co_freevars,[c.cell_contents for c in f.__closure__])); print(sorted(cl)); va=cl['vault']; vc=dict(zip(va.__code__.co_freevars,[c.cell_contents for c in va.__closure__])); jn=vc['jump']; jc=dict(zip(jn.__code__.co_freevars,[c.cell_contents for c in jn.__closure__])); jump=jc['jp']; print(sorted(vc))
from film import com
def rotall(d,R,c):
    o=dict(d); g=lambda p:R@(p-c)+c; o['P']=g(d['P'])
    for k in ('Rp','Rc','Rh'): o[k]=R@d[k]
    for k in ('ankle','knee','wrist','elbow'): o[k]=[g(p) for p in d[k]]
    return o
PT={}

from scipy.optimize import least_squares
qs=[round(.24+.06*i,2) for i in range(20)]; BD=[]; 
for q in qs:
    d=jump(q); v,pts=va(q); pp=np.array([list(p) for p in pts]); t=np.linspace(0,len(pp)-1,161); pp=np.stack([np.interp(t,range(len(pp)),pp[:,i]) for i in range(3)],1)
    BD.append(dict(c=np.array(com(d)),C=np.array(d['Rc']),P=np.array(d['P']),Rp=np.array(d['Rp']),s=[np.array(act.shoulder(d,i)) for i in (0,1)],w=[np.array(p) for p in v['wrist']],p=pp))
from human import rodr
def at(b,x):
    R=rodr(np.array((0,1.,0)),np.radians(x[0]))@rodr(b['C'][:,2],np.radians(x[1])); f=lambda p:R@(p-b['c'])+b['c']+np.array(x[2:5]); C=R@b['C']; s=[f(q) for q in b['s']]; sh=(s[0]+s[1])/2; X_=(b['p']-sh)@C; return C,s,sh,X_,f
def res(x,full=False):
    x=x.reshape(-1,5); r=[]; out=[]
    for b,z in zip(BD,x):
        C,s,sh,X_,f=at(b,z); dl=[np.linalg.norm(b['w'][i]-s[i]) for i in (0,1)]; hl=[C.T@(b['w'][i]-sh) for i in (0,1)]; w=np.exp(-(np.maximum(0,np.abs(X_[:,2]+.25)-.30)/.08)**2); e=np.sqrt((X_[:,0]/.15)**2+(X_[:,1]/.19)**2); r+=[*(6*w*np.maximum(0,1.2-e)*.4),*(8*w*np.maximum(0,-.02-X_[:,0])*(e<3)*.35)]
        r+=[25*max(0,q-.548) for q in dl]+[25*max(0,.31-q) for q in dl]+[9*max(0,.03-h[0]) for h in hl]+[K_*max(0,.06-hl[0][1]),K_*max(0,hl[1][1]-.12),K_*max(0,-.36-hl[1][1])]; r+=[z[0]/90,z[1]/160,z[2]*2.5,z[3]*2.5,z[4]*2.5]
        if full: m=w>.5; out.append((e[m].min() if m.any() else 9,X_[m,0].min() if m.any() else 9,dl,hl))
    sc_=np.array((14,20,.05,.05,.05)); y=np.vstack([np.zeros((2,5)),x,np.zeros((2,5))])/sc_; r+=list(.5*(y[2:]-2*y[1:-1]+y[:-2]).ravel())
    return out if full else np.array(r)
import os; K_=float(os.environ.get('K','25'))
import time; t0=time.time(); b0=None
for g in ((0,0),(0,int(os.environ.get('G','30')))):
    x0=np.zeros((len(qs),5)); bump=np.exp(-((np.array(qs)-.95)/.18)**2); x0[:,0]=g[0]*bump; x0[:,1]=g[1]*bump
    o=least_squares(res,x0.ravel(),diff_step=1e-4,max_nfev=16,x_scale=np.tile((14,20,.05,.05,.05),len(qs))); print(g,'cost %.2f'%o.cost,round(time.time()-t0)); b0=o if b0 is None or o.cost<b0.cost else b0
    if time.time()-t0>70: break
x=b0.x.reshape(-1,5)
for q,z,(cl_,fr,dl,hl) in zip(qs,x,res(b0.x,True)): print('q%.2f tilt %d turn %d move %s | clear %.2f front %.2f reach %.2f %.2f L%s R%s'%(q,z[0],z[1],np.round(z[2:],2).tolist(),cl_,fr,*dl,np.round(hl[0],2).tolist(),np.round(hl[1],2).tolist()))
np.save('/tmp/decathlon_work/look/vopt%s_%s.npy'%(os.environ.get('K','25'),os.environ.get('G','30'))+'',np.column_stack([qs,x])); print(np.round(np.column_stack([qs,x]),3).tolist())
