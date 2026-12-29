"""heel and toe of standing feet against the discus ring, for several scales and positions of the recorded throw"""
import sys,os,math; sys.dont_write_bytecode=True; sys.argv=['x']; sys.path.insert(0,'.'); import film,mocap,act,numpy as np; from mathutils import Vector
X,FY=40.,film.FY; st=None
import inspect; stand=None
def grab(d,i,*a): d['ankle'][i]=Vector((a[0],a[1],.08+ (a[4] if len(a)>4 else 0))); d.setdefault('F',{})[i]=a
def fake(d,i,bx,by,yaw,lift=0,z=0,*r):
    act_stand(d,i,bx,by,yaw,lift,z,*r); d.setdefault('F',{})[i]=(bx,by,yaw,lift,z)
act_stand=getattr(act,'stand',None) or getattr(film,'stand')
for hs,at in ((.87,-1.10),(.80,-1.02),(.80,-1.05),(.76,-.98),(.76,-1.02)):
    c=mocap.Clip('disc',(X+at,FY),hs); w=[0,0]; who=[None,None]
    for k in range(0,480):
        q=-3.2+k/96; 
        if q>.62: break
        d=c.pose(q if q<0 else .62*(1-math.exp(-q/.62)),fake)
        for i,(bx,by,yaw,lift,z) in d.get('F',{}).items():
            if z>.03: continue
            u=(math.cos(math.radians(yaw)),math.sin(math.radians(yaw)))
            for nm,l in (('toe',.085),)+((('heel',-.185),) if lift<15 else ()):
                r=math.hypot(bx+u[0]*l-X,by+u[1]*l-FY)
                if r>w[i]: w[i]=r; who[i]=(nm,round(q,2),round(lift),round(z,2))
    print('hs',hs,'at',at,'left %.2f'%w[0],who[0],'right %.2f'%w[1],who[1])
