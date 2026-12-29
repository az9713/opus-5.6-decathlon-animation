"""clip.py : cut the chosen throws, clean them, find release and ground contacts -> work/mocap.npz"""
from mo import *
import scipy.signal as sg
M=dict(P=0,rh=6,lh=24,rk=9,lk=27,ra=15,la=33,rt=19,lt=37,rhe=18,lhe=36,rb=20,r5=21,lb=38,l5=39,t10=41,xi=40,c7=46,man=44,nas=48,bh=49,ver=52,rea=50,lea=51,ls=53,le=58,lw=62,l2=66,l5h=67,rs=68,re=73,rw=77,r2=81,r5h=82,ca=1,sa=2,r1=20)
def load(ev,a,f):
    x=np.load(D+f'{ev}/{a}/{f}.npy')/1000; b=np.linalg.norm(np.diff(x,axis=0),axis=-1); bad=np.zeros(x.shape[:2],bool); lim=.45
    bad[1:]|=b>lim; x=x.copy()
    for j in np.nonzero(bad.any(0))[0]:
        g=~bad[:,j]; [np.put(x[:,j,c],np.arange(len(x)),np.interp(np.arange(len(x)),np.nonzero(g)[0],x[g,j,c])) for c in range(3)]
    B,A=sg.butter(3,13/30.); return sg.filtfilt(B,A,x,axis=0)
def info(ev,a,f):
    x=load(ev,a,f); h=(x[:,81]+x[:,82])/2; V=np.gradient(h,1/60.,axis=0); sp=np.linalg.norm(V,axis=1); up=(V[:,2]>1)&(V[:,0]>2)&(h[:,2]>1.1); k=int(np.where(up,sp,0).argmax()); c={}
    for n,(p,q,t) in dict(L=(38,39,37),R=(20,21,19)).items():
        b=(x[:,p]+x[:,q])/2; v=np.linalg.norm(np.gradient(b,1/60.,axis=0),axis=1); on=(v<1.1)&(b[:,2]<.13); on=sg.medfilt(on.astype(float),5)>.5; e=np.flatnonzero(np.diff(np.r_[0,on.astype(int),0])); c[n]=[(int(i),int(j)-1) for i,j in zip(e[::2],e[1::2]) if j-i>3]
    leg=[np.linalg.norm(x[:,a_]-x[:,b_],axis=1).mean() for a_,b_ in ((6,9),(9,15),(68,73),(73,77),(68,53))]
    return x,k,sp[k],V[k],h[k],c,leg
if __name__=='__main__':
    for ev,L in dict(shotput=[('S02','20250125_05'),('S03','20250125_03'),('S03','20250125_02'),('S00','20250125_01')],discus=[('S02','20250125_08'),('S02','20250125_07'),('S00','20250125_01')],javelin=[('S03','20250125_%02d'%i) for i in range(0,14,2)]).items():
        for a,f in L:
            x,k,s,v,h,c,leg=info(ev,a,f); print(ev,a,f[-2:],'release',k,'%.1f m/s'%s,'dir',v.round(1),'hand',h.round(2),'thigh shin upper fore shoulders',np.round(leg,2)); print('    L',[(i-k,j-k,*np.round((x[i:j+1,38]+x[i:j+1,39]).mean(0)[:2]/2,2)) for i,j in c['L']],'\n    R',[(i-k,j-k,*np.round((x[i:j+1,20]+x[i:j+1,21]).mean(0)[:2]/2,2)) for i,j in c['R']])
