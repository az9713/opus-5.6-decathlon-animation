"""Key-pose animation for everything that is not plain running: jumps, throws, falls, celebrations.
A key pose lists only what changes. Values between keys never overshoot, so a planted foot stays exactly where it is."""
import math, numpy as np
from mathutils import Vector, Matrix
from rig import rot, sm, mixf, rad, UPARM, FOREARM, TORSO, THIGH, SHIN
D0=dict(P=(0,0,.90),yaw=0,pel=(2,0),chest=(2,0),twist=0,head=(0,0),aL=(0,.10,.075),aR=(0,-.10,.075),pL=0,pR=0,fy=0,sL=(5,15,9),sR=(5,15,9),spread=0,air=0,fL=(0,.10,-.84),fR=(0,-.10,-.84))
# air 1 = legs follow the hips (fL/fR = ankles in the hips' own frame, no ground) | P hips | yaw heading (deg) | pel/chest (lean forward, roll) | twist chest against hips | head (nod, turn) | aL/aR ankles in the world, relative to `at` | pL/pR heel lift | sL/sR arm (swing, elbow bend, outward) | spread knees
def pchip(T,Y,t):
    T=np.asarray(T,float); Y=np.asarray(Y,float)
    if t<=T[0] or len(T)==1: return Y[0]
    if t>=T[-1]: return Y[-1]
    h=np.diff(T)[:,None]; d=np.diff(Y,axis=0)/h; m=np.zeros_like(Y)
    for i in range(1,len(T)-1):
        w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1]; ok=d[i-1]*d[i]>0; m[i]=np.where(ok,(w1+w2)/(w1/np.where(ok,d[i-1],1)+w2/np.where(ok,d[i],1)),0)
    i=int(np.searchsorted(T,t)-1); H=h[i]; u=(t-T[i])/H[0]; return (2*u**3-3*u*u+1)*Y[i]+(u**3-2*u*u+u)*H*m[i]+(-2*u**3+3*u*u)*Y[i+1]+(u**3-u*u)*H*m[i+1]
class Act:
    "Act([(time, {changes}), ...], at=(x,y), face=heading of the whole action in degrees)"
    def __init__(s,keys,at=(0,0,0),face=0):
        cur=dict(D0); s.T=[]; s.K=[]
        for t,c in keys: assert not set(c)-set(D0),set(c)-set(D0); cur={**cur,**c}; s.T.append(t); s.K.append(cur)
        s.M=Matrix.Translation(Vector((*at,0)[:3]))@Matrix.Rotation(rad(face),4,'Z'); s.face=rad(face)
    def pose(s,t):
        v={k:pchip(s.T,[np.atleast_1d(q[k]) for q in s.K],t) for k in D0}; return build(v,s.M,s.face)
def build(v,M=Matrix(),face=0):
    f=lambda k:float(v[k][0]); yaw=face+rad(f('yaw')); P=M@Vector(v['P']); Rp=rot(v['pel'][0],yaw,rad(v['pel'][1])); Rc=rot(v['chest'][0],yaw+rad(f('twist')),rad(v['chest'][1])); Rh=rot(v['head'][0],yaw+rad(f('twist'))*.5+rad(v['head'][1]),rad(v['chest'][1])*.5)
    fy=face+rad(f('fy')); d=dict(P=P,Rp=Rp,Rc=Rc,Rh=Rh,ankle=[0,0],knee=[0,0],wrist=[0,0],elbow=[0,0],pitch=[f('pL'),f('pR')],plant=[None,None],fyaw=(fy,fy),open=0,blink=0)
    for i,q in enumerate('LR'):
        y=1-2*i; hip=P+Rp@Vector((0,.09*y,-.04)); a=M@Vector(v['a'+q]); w=f('air'); a=a.lerp(P+Rp@Vector(v['f'+q]),w) if w>0 else a; r=a-hip
        if r.length>.893: a=hip+r*(.893/r.length)
        d['ankle'][i]=a
        if w>0:
            kn=a+(d['P']-a)*.5; ku=(a-hip).normalized().cross(Rp@Vector((0,1,0))); kn=(hip+a)/2+(ku.normalized() if ku.length>.15 else Rp@Vector((1,0,0)))*math.sqrt(max(0,.2025-(a-hip).length_squared/4)); sv=Matrix.Rotation(-fy-rad(0),3,'Z')@(a-kn); hv=Matrix.Rotation(-yaw,3,'Z')@(a-kn); d['pitch'][i]=mixf(d['pitch'][i],math.degrees(math.atan2(-hv.x,-hv.z))+22,w); fyy=[*d['fyaw']]; fyy[i]=mixf(fy,yaw,w); d['fyaw']=tuple(fyy)
        u=(a-hip).normalized(); fw=u.cross(Rp@Vector((0,1,0))); fw=fw.normalized() if fw.length>.15 else (Rp@Vector((1,0,0))); d['knee'][i]=(hip+a)/2+fw*.8+Rp@Vector((0,(.03+.8*f('spread'))*y,0)); arm(d,i,*v['s'+q])
    return d
def shoulder(d,i):
    Rc=d['Rc']; up=((d['Rp']@Vector((0,0,1))).lerp(Rc@Vector((0,0,1)),.5)).normalized(); return d['P']+up*TORSO-Rc@Vector((0,0,1))*.25+Rc@Vector((0,.198*(1-2*i),.168))
def arm(d,i,s,e,ab,inward=.35):
    "arm in the chest's own frame, so it follows any lean, roll or somersault"
    y=1-2*i; Rc=d['Rc']; D=lambda g,a:Rc@Vector((math.sin(rad(g))*math.cos(rad(a)),math.sin(rad(a)),-math.cos(rad(g))*math.cos(rad(a))))
    sh=shoulder(d,i); el=sh+D(s,ab*y)*UPARM; wr=el+D(s+e,ab*y*mixf(-inward,.9,sm(ab,34,60)))*FOREARM; hint(d,i,sh,el,wr)
def hint(d,i,sh,el,wr):
    if 'meas' in d: d['meas']=[0 if q==i else v for q,v in enumerate(d['meas'])]
    d['wrist'][i]=wr; m=(sh+wr)/2; o=el-m; d['elbow'][i]=m+(o.normalized() if o.length>.01 else d['Rc']@Vector((-1,0,0)))*.6
def hold(d,i,p,out=.5,down=1.):
    "hand to a point in the world (shot, discus, javelin, pole, knee ...)"
    d['held']={**d.get('held',{}),i:1.}; sh=shoulder(d,i); r=Vector(p)-sh; L=UPARM+FOREARM-.002
    if r.length>L: p=sh+r*(L/r.length)
    h=d['Rc']@Vector((-.5,out*(1-2*i),-down)); m=(sh+Vector(p))/2; d['wrist'][i]=Vector(p); d['elbow'][i]=m+h.normalized()*.6
def mix(a,b,u):
    "blend two whole poses"
    if u<=0: return a
    if u>=1: return b
    q=lambda A,B:A.to_quaternion().slerp(B.to_quaternion(),u).to_matrix(); o=dict(a)
    o['P']=a['P'].lerp(b['P'],u)
    for k in ('Rp','Rc','Rh'): o[k]=q(a[k],b[k])
    for k in ('ankle','knee','wrist','elbow'): o[k]=[x.lerp(y,u) for x,y in zip(a[k],b[k])]
    o['pitch']=[mixf(x,y,u) for x,y in zip(a['pitch'],b['pitch'])]; fa,fb=a.get('fyaw',(0,0)),b.get('fyaw',(0,0)); o['fyaw']=[mixf(x,y,u) for x,y in zip(fa,fb)]
    ga,gb=a.get('grip',{}),b.get('grip',{}); G={}
    for i in {*ga,*gb}:
        if i in ga and i in gb: G[i]=(*(tuple(Vector(x).lerp(Vector(y),u)) for x,y in zip(ga[i][:2],gb[i][:2])),mixf(ga[i][2],gb[i][2],u))
        elif i in ga: G[i]=(*ga[i][:2],ga[i][2]*(1-u))
        else: G[i]=(*gb[i][:2],gb[i][2]*u)
    if 'meas' in a or 'meas' in b: o['meas']=[mixf(x,y,u) for x,y in zip(a.get('meas',(0,0)),b.get('meas',(0,0)))]
    if G: o['grip']=G
    ha,hb=a.get('held',{}),b.get('held',{})
    if ha or hb: o['held']={i:ha.get(i,0)*(1-u)+hb.get(i,0)*u for i in {*ha,*hb}}
    if a.get('hands') or b.get('hands'):
        ha,hb=a.get('hands') or (None,None),b.get('hands') or (None,None); o['hands']=[None if x is None and y is None else {n:(x or {}).get(n,0)*(1-u)+(y or {}).get(n,0)*u for n in {*(x or {}),*(y or {})}} for x,y in zip(ha,hb)]
    return o
def turn(d,c,g,shift=(0,0,0)):
    "carry a whole pose (for example a runner) around point c by g degrees, then shift it"
    c=Vector(c); R=Matrix.Rotation(rad(g),3,'Z'); s=Vector(shift); f=lambda p:R@(p-c)+c+s; o=dict(d); o['P']=f(d['P'])
    for k in ('Rp','Rc','Rh'): o[k]=R@d[k]
    for k in ('ankle','knee','wrist','elbow'): o[k]=[f(p) for p in d[k]]
    if d.get('grip'): o['grip']={i:(tuple(R@Vector(f_)),tuple(R@Vector(n_)),w_) for i,(f_,n_,w_) in d['grip'].items()}
    o['fyaw']=[x+rad(g) for x in d.get('fyaw',(0,0))]; return o
def g(x,y,p=0):
    "ankle for a foot standing with its ball at x+.13, heel lifted p degrees"
    a=rad(p); return (x+.13-.13*math.cos(a)+.056*math.sin(a),y,.017+.018*sm(p,15,55)+.13*math.sin(a)+.056*math.cos(a))
def lean(d,a):
    "tip hips, chest and head forward by a degrees; the arms come along"
    o=dict(d); old=[shoulder(d,i) for i in (0,1)]; yaw=math.atan2(d['Rp'][1][0],d['Rp'][0][0]) if abs(d['Rp'][2][0])<.99 else 0; R=Matrix.Rotation(yaw,3,'Z')@Matrix.Rotation(rad(a),3,'Y')@Matrix.Rotation(-yaw,3,'Z')
    o['Rp']=R@d['Rp']; o['Rc']=R@d['Rc']; o['Rh']=Matrix.Rotation(yaw,3,'Z')@Matrix.Rotation(rad(a*.45),3,'Y')@Matrix.Rotation(-yaw,3,'Z')@d['Rh']; new=[shoulder(o,i) for i in (0,1)]
    o['wrist']=[w+n-m for w,n,m in zip(d['wrist'],new,old)]; o['elbow']=[w+n-m for w,n,m in zip(d['elbow'],new,old)]; return o

def bend2(a,c,pole,la,lb):
    "middle joint of a two-bone limb from a to c that bends toward pole"
    r=c-a; L=min(max(r.length,1e-6),la+lb-1e-4); u=r.normalized(); x=(la*la-lb*lb+L*L)/(2*L); h=math.sqrt(max(0,la*la-x*x)); v=pole-a; v=v-u*v.dot(u); return a+u*x+(v.normalized() if v.length>1e-6 else Vector((0,0,1)))*h
def com(d):
    "centre of mass of the body (segment masses: de Leva 1996, men)"
    up=((d['Rp']@Vector((0,0,1))).lerp(d['Rc']@Vector((0,0,1)),.5)).normalized(); P=d['P']; neck=P+up*TORSO; o=(P*.45+neck*.55)*.4346+(neck+d['Rh']@Vector((0,0,.17)))*.0694; w=.504
    for i in (0,1):
        h=P+d['Rp']@Vector((0,.09*(1-2*i),-.04)); a=d['ankle'][i]; k=bend2(h,a,d['knee'][i],THIGH,SHIN); s=shoulder(d,i); q=d['wrist'][i]; e=bend2(s,q,d['elbow'][i],UPARM,FOREARM)
        for m,p in ((.1416,h.lerp(k,.41)),(.0433,k.lerp(a,.446)),(.0137,a+Vector((.06,0,-.03))),(.0271,s.lerp(e,.577)),(.0162,e.lerp(q,.457)),(.0061,q+(q-e).normalized()*.08)): o+=p*m; w+=m
    return o/w
def flight(pose,t0,t1,top=None,land=True):
    """between t0 and t1 nothing touches the body, so its centre of mass must follow one parabola with g = 9.81; the pose is moved onto it.
    top = highest point of the centre of mass (then it lands when it comes down to the height it has in pose(t1))"""
    a,b=com(pose(t0)),com(pose(t1)); T=t1-t0; v=(b-a)/T+Vector((0,0,4.905*T))
    if top: v.z=math.sqrt(max(0,2*9.81*(top-a.z)))
    def f(t):
        d=pose(t)
        if not t0<t<t1: return d
        q=t-t0; p=a+v*q-Vector((0,0,4.905*q*q))
        if top and land and q>v.z/9.81: e=.03; k=p.z-b.z; p.z=b.z+(k+math.sqrt(k*k+e*e))/2          # sinks into the mat instead of stopping dead
        return turn(d,(0,0,0),0,p-com(d))
    f.v=v; f.top=a.z+v.z**2/19.62; f.a=a; return f
