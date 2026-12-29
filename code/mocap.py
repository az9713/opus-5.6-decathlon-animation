"""Real throws, recorded with 3D cameras, on our athlete. AthleticsPose dataset, T. Suzuki, R. Tanaka, C. Yeung, K. Fujii 2025, CC BY-NC-SA 4.0 (non-commercial use only)."""
import math, os, numpy as np
from mathutils import Vector, Matrix
from rig import rad, UPARM, FOREARM, sm
from act import shoulder
_Z=None
class Clip:
    "Clip('jav', at=(x,y) world place of the recording's own zero, hs horizontal scale)"
    def __init__(s,name,at=(0,0),hs=1.,z0=(0,0)):
        global _Z
        if _Z is None: _Z=dict(np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mocap.npz')))
        s.C={k[len(name)+1:]:v for k,v in _Z.items() if k.startswith(name+'.')}; s.k0=int(s.C['k0']); s.at=at; s.hs=hs; s.z0=z0; s.n=len(s.C['hip'])
    def xy(s,p): return s.at[0]+(p[0]-s.z0[0])*s.hs,s.at[1]+(p[1]-s.z0[1])*s.hs
    def hand(s,q,k='R'):
        "where the recorded fingers point and where the palm looks"
        u=max(0,min(s.n-1.001,s.k0+q*60)); j=int(u); w=u-j; return tuple(Vector(s.C[a+k][j]*(1-w)+s.C[a+k][j+1]*w).normalized() for a in ('fi','pa'))
    def pose(s,q,stand,arms=(1,1)):
        "q seconds after release"
        u=max(0,min(s.n-1.001,s.k0+q*60)); j=int(u); w=u-j; g=lambda k:s.C[k][j]*(1-w)+s.C[k][j+1]*w
        def R(k): M=g(k); U,_,V=np.linalg.svd(M); return Matrix((U@V).tolist())
        h=g('hip'); Rp=R('Rp'); d=dict(P=Vector((*s.xy(h),h[2]))+Rp@Vector((0,0,.04)),Rp=Rp,Rc=R('Rc'),Rh=R('Rh'),ankle=[0,0],knee=[0,0],wrist=[0,0],elbow=[0,0],pitch=[0,0],plant=[None,None],fyaw=(0,0),open=0,blink=0,meas=[1,1],grip={},held={1:1.})
        nk=d['Rh'].col[2].angle(d['Rc'].col[2])                 # a neck bends no further than this (the markers also carry the skin along)
        if nk>rad(50): A=(d['Rh'].col[2].cross(d['Rc'].col[2])).normalized(); d['Rh']=Matrix.Rotation(nk-rad(50),3,A)@d['Rh']
        for i,k in enumerate('LR'):
            stand(d,i,*s.xy(g('bx'+k)),math.degrees(float(g('yaw'+k))),float(g('pit'+k)),float(g('li'+k))); e=Vector(g('kn'+k)); hp=d['P']+Rp@Vector((0,.09*(1-2*i),-.04)); a=d['ankle'][i]; m=(hp+a)/2; v=(a-hp).normalized(); e=e-v*e.dot(v); f=(d['knee'][i]-m); f=(f-v*f.dot(v)).normalized(); d['knee'][i]=m+(e+f*max(0,.06-e.length)).normalized()*.8
            sh=shoulder(d,i); el=sh+Vector(g('ua'+k)).normalized()*UPARM; wr=el+Vector(g('fa'+k)).normalized()*FOREARM; d['wrist'][i]=wr; m=(sh+wr)/2; o=el-m; d['elbow'][i]=m+(o.normalized() if o.length>.01 else Rp@Vector((-1,0,0)))*.6; d['meas'][i]=sm(math.degrees(Vector(g('ua'+k)).angle(Vector(g('fa'+k)))),14,40); d['grip'][i]=(tuple(g('fi'+k)),tuple(g('pa'+k)),1.)
        return d

class Hurdle:
    "mean of 17 recorded clearances, by phase: -1 the trailing foot leaves, 0 hips highest, 1 the lead foot lands"
    def __init__(s): Clip('jav'); s.C={k[4:]:v for k,v in _Z.items() if k.startswith('hur.')}; s.P=s.C['PH']
    def at(s,p):
        u=max(0,min(len(s.P)-1.001,(p-s.P[0])/(s.P[1]-s.P[0]))); j=int(u); w=u-j; o={}
        for k,v in s.C.items():
            if k=='PH': continue
            m=v[j]*(1-w)+v[j+1]*w
            if k[0]=='R': U,_,V=np.linalg.svd(m); o[k]=Matrix((U@V).tolist())
            else: o[k]=Vector(m).normalized()
        return o
