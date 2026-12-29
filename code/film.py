"""THE LAST CHANCE. One function per scene of prompt1_all.md.
python film.py SCENE OUT_DIR W H SPP FRAMES     FRAMES = 1-240, or 1-240/12 for every 12th (preview)"""
import bpy, sys, os, math, random, time, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
from mathutils import Vector, Matrix
from stage import *; from athlete_bl import Athlete, cloth; from rig import *; from act import *
V3=Vector; sc=bpy.context.scene; FPS=24
def hero(**k): return Athlete('Hero',fuzz=False,**{'dense':.6,**k})
def human_now(n,i): import human; human.NOW[:]=[n,i]        # which picture is being made: the arms look up their solved elbows
def younger(**k): return Athlete('Younger',kit=(.55,.56,.58),trim=(.10,.13,.22),fuzz=False,tape=False,hairlen=1.25,**{'dense':.6,**k})
KITS=[((.30,.015,.015),(.5,.5,.5),(.36,.25,.20),.35),((.42,.27,.02),(.05,.05,.05),(.98,.93,.80),.8),((.015,.14,.05),(.6,.6,.55),(.74,.62,.54),.5),((.12,.02,.16),(.6,.5,.1),(1.10,1.08,1.08),.6),((.02,.16,.22),(.5,.5,.5),(.42,.30,.25),.3)]
LR=lambda **k:{f'{f}/{q}-{n}':w for key,w in k.items() for f,n in [key.split('__')] for q in 'lr' for n in [n.replace('_','-')]}
F=lambda lr={},**k:{**{a.replace('__','/').replace('_','-'):w for a,w in k.items()},**LR(**lr)}
BROWN=((.045,.02,.01),(.09,.045,.018)); GREEN=((.07,.12,.06),(.16,.12,.05)); BLACKH=((.92,.2),(.95,.2),(.97,.2),(.99,.2))
# every rival is his own man: skull, nose, eyes, mouth, chin, ears, hair, beard, eye colour, build
LOOKS=[
 dict(face=F(dict(cheek__cheek_bones_incr=.7,cheek__cheek_volume_decr=.2,eyes__eye_scale_incr=.25,ears__ear_scale_decr=.5),head__head_oval=.8,head__head_fat_decr=.5,forehead__forehead_nubian_incr=.7,nose__nose_scale_horiz_incr=.9,nose__nose_flaring_incr=.7,nose__nose_greek_decr=.5,nose__nose_width3_incr=.6,mouth__mouth_upperlip_volume_incr=1,mouth__mouth_lowerlip_volume_incr=1,mouth__mouth_scale_horiz_incr=.4,chin__chin_prominent_incr=.3),
      melanin=BLACKH,hairlen=.22,wave=1.,beard=.12,brow=(.93,.95,.97),iris=BROWN,muscle=1.,dense=.45),
 dict(face=F(dict(cheek__cheek_bones_incr=.9,cheek__cheek_volume_incr=.35,eyes__eye_epicanthus_in=1,eyes__eye_corner2_up=.5,eyes__eye_height2_decr=.5,eyes__eye_eyefold_down=.5),head__head_round=.8,head__head_scale_horiz_incr=.35,nose__nose_greek_decr=.8,nose__nose_hump_decr=.6,nose__nose_scale_depth_decr=.5,nose__nose_width1_incr=.4,mouth__mouth_scale_horiz_decr=.2,mouth__mouth_lowerlip_volume_incr=.4,chin__chin_prominent_decr=.3,chin__chin_width_decr=.2),
      melanin=BLACKH,hairlen=1.05,wave=.15,brow=(.9,.93,.96),iris=BROWN,muscle=.45,dense=.75),
 dict(face=F(dict(cheek__cheek_volume_decr=.5,eyes__eye_scale_decr=.3,eyes__eye_trans_in=.3,ears__ear_scale_incr=.4),head__head_rectangular=.8,head__head_scale_depth_incr=.3,nose__nose_hump_incr=1,nose__nose_curve_convex=.8,nose__nose_scale_vert_incr=.5,nose__nose_scale_depth_incr=.6,nose__nose_point_down=.5,eyebrows__eyebrows_trans_down=.5,eyebrows__eyebrows_trans_forward=.7,chin__chin_width_incr=.7,chin__chin_bones_incr=.5,mouth__mouth_scale_horiz_incr=.3),
      melanin=((.80,.3),(.85,.3),(.9,.3),(.93,.3)),hairlen=1.15,wave=1.6,beard=.75,brow=(.86,.9,.94),iris=GREEN,muscle=.9,dense=.75),
 dict(face=F(dict(cheek__cheek_volume_decr=.9,cheek__cheek_bones_incr=.2,ears__ear_wing_incr=.8,ears__ear_scale_incr=.5,eyes__eye_trans_out=.2),head__head_invertedtriangular=.8,head__head_scale_horiz_decr=.6,head__head_fat_decr=.8,nose__nose_point_up=.7,nose__nose_curve_concave=.7,nose__nose_width2_decr=.4,nose__nose_scale_horiz_decr=.3,chin__chin_triangle=.8,chin__chin_height_incr=.4,mouth__mouth_upperlip_volume_decr=.5,mouth__mouth_lowerlip_volume_decr=.3,forehead__forehead_scale_vert_incr=.5),
      melanin=((.42,.95),(.48,.95),(.54,.95),(.6,.95)),hairlen=1.0,wave=.9,brow=(.45,.5,.55),iris=GREEN,muscle=.35,dense=.75),
 dict(face=F(dict(cheek__cheek_bones_incr=.3,cheek__cheek_volume_incr=.3,eyes__eye_corner2_down=.4),head__head_square=.9,chin__chin_width_incr=.9,chin__chin_cleft_incr=.7,chin__chin_bones_incr=.6,nose__nose_scale_horiz_incr=.6,nose__nose_volume_incr=.6,nose__nose_scale_vert_decr=.4,mouth__mouth_upperlip_volume_incr=.6,mouth__mouth_lowerlip_volume_incr=.7,forehead__forehead_scale_vert_decr=.5,neck__neck_scale_horiz_incr=.6),
      melanin=BLACKH,hairlen=1.0,wave=3.,brow=(.92,.95,.97),iris=BROWN,muscle=1.,dense=.6)]
def rival(i): k,t,tone,_=KITS[i]; return Athlete(f'Rival{i}',kit=k,trim=t,tone=tone,detail=1,fuzz=False,tape=False,moods=False,**LOOKS[i])
OFFICIAL=dict(face=F(dict(cheek__cheek_volume_incr=.8,eyes__eye_bag_incr=.9),head__head_fat_incr=.6,head__head_age_incr=.8,head__head_square=.4,nose__nose_volume_incr=.6,neck__neck_double_incr=.5),melanin=((.02,.0),(.05,.0),(.12,.0),(.2,.0)),hairlen=.8,beard=.10,brow=(.10,.15,.25),iris=BROWN,muscle=.3)
def head(d): return shoulder_mid(d)+d['Rh']@V3((.06,0,.20))
def shoulder_mid(d): return (shoulder(d,0)+shoulder(d,1))/2+d['Rc']@V3((0,0,.07))
def hand(d,i): e=shoulder(d,i); w=d['wrist'][i]; return w+(w-(d['elbow'][i]*.35+(e+w)/2*.65)).normalized()*.085
def palm(d,i,p,fingers,face,w=1,gap=.03,out=.9,down=.3,reach=.09):
    "put the palm of hand i on point p: fingers = where they point, face = where the palm looks, gap = palm to p"
    f,n=V3(fingers),V3(face).normalized(); f=(f-n*f.dot(n)).normalized(); a=d['wrist'][i].copy(); e=d['elbow'][i].copy(); hold(d,i,V3(p)-f*reach*.91-n*gap,out,down)
    if w<1: d['wrist'][i]=a.lerp(d['wrist'][i],w); d['elbow'][i]=e.lerp(d['elbow'][i],w)
    d['grip']={**d.get('grip',{}),i:(tuple(f),tuple(n),w)}
def hshape(d,i,**w):
    "shape of hand i (0 left, 1 right): hshape(d,1,grip=1)"
    h=list(d.get('hands') or (None,None)); h[i]=w; d['hands']=h
def grasp(d,i,p,axis,side,w=1,out=.4,down=.2,r=.019,reach=.098,way=None):
    "close hand i round a bar through p; the thumb points along +axis or -axis (side), the fingers go across the bar"
    slant,shape=(28,'grip') if i==0 else (5,'hook')      # the wrist of the top hand stays nearly straight
    p=V3(p); A=(V3(axis)*side).normalized(); sh=shoulder(d,i); f=(p-sh).normalized()+d['Rc']@V3((.15,0,0)); low=max(0,min(1,.5-(p-sh).normalized().dot(d['Rc']@V3((0,0,1)))))
    if i==0: f=f+d['Rc']@V3((0,-.9*low,0))
    if way: f=way(f.normalized())
    f=(f-A*f.dot(A)).normalized(); n=f.cross(A) if i==0 else A.cross(f); f=f*math.cos(rad(slant))+A*math.sin(rad(slant)); palm(d,i,p,f,n,w,r+.0155,out,down,reach); hshape(d,i,**{shape:w})
def cut(t,*s):
    "which shot are we in: list of start times"
    return max(i for i,a in enumerate(s) if t>=a)
import act
def put(d,c,fix=(0,0)):
    "move the body so that its centre of mass is at c; a fixed foot (1) stays where it is"
    for _ in range(5 if any(fix) else 1):
        m=c-com(d); o=dict(d); o['P']=d['P']+m
        for k in ('knee','wrist','elbow'): o[k]=[p+m for p in d[k]]
        o['ankle']=[p+m*(1-w) for p,w in zip(d['ankle'],fix)]; d=o
    for i in (0,1):
        h=d['P']+d['Rp']@V3((0,.09*(1-2*i),-.04)); r=d['ankle'][i]-h
        if r.length>.892: d['ankle'][i]=h+r*(.892/r.length)
    return d
BARS=[]
def legang(d,i):
    "thigh angle (forward +, from straight down) and knee bend in degrees, for somebody who runs along +x"
    h=d['P']+d['Rp']@V3((0,.09*(1-2*i),-.04)); a=d['ankle'][i]; k=act.bend2(h,a,d['knee'][i],act.THIGH,act.SHIN); t=k-h; u=a-k; w=math.degrees(math.atan2(t.x,-t.z)); return w,w-math.degrees(math.atan2(u.x,-u.z))
def swing(d,i,th,kn):
    "free leg from its two angles: it can never stop or pump the way a foot path can"
    h=d['P']+d['Rp']@V3((0,.09*(1-2*i),-.04)); D_=lambda w:V3((math.sin(rad(w)),0,-math.cos(rad(w)))); k=h+D_(th)*act.THIGH; o=dict(d); o['ankle']=[*d['ankle']]; o['knee']=[*d['knee']]; o['ankle'][i]=k+D_(th-kn)*act.SHIN; o['knee'][i]=h+D_(th)*.8; return o
def freeleg(pose,i,q0,q1,keys,way=None):
    "between q0 and q1 leg i goes through the angle keys (q, thigh, knee); both ends join the old movement with its own speed"
    e=.008; K=[(q,*legang(pose(q),i)) for q in (q0-e,q0)]+list(keys)+[(q,*legang(pose(q),i)) for q in (q1,q1+e)]; T=[k[0] for k in K]; V=[k[1:] for k in K]
    leg_=lambda q:swing(pose(q),i,*map(float,act.pchip(T,V,q)))
    return lambda q:pose(q) if not q0<q<q1 else put(leg_(q),way(q),(i,1-i)) if way else leg_(q)
def stand(d,i,bx,by,hd,p=0,lift=0):
    "foot i with its ball at (bx,by), pointing to heading hd (degrees), heel lifted p degrees, whole foot lift metres above the ground; the knee points between foot and hips"
    a=rad(p); c=.13*math.cos(a)-.056*math.sin(a); h=rad(hd); an=V3((bx-c*math.cos(h),by-c*math.sin(h),.017+.018*sm(p,15,55)+.13*math.sin(a)+.056*math.cos(a)+lift)); hip=d['P']+d['Rp']@V3((0,.09*(1-2*i),-.04)); v=an-hip
    if v.length>.893: an=hip+v*(.893/v.length)
    fw=(V3((math.cos(h),math.sin(h),0))+d['Rp']@V3((1,0,0))*1.2); u=(an-hip).normalized(); fw=fw-u*fw.dot(u); d['ankle'][i]=an; d['knee'][i]=(hip+an)/2+fw.normalized()*.8+d['Rp']@V3((0,.03*(1-2*i),0)); d['pitch'][i]=p; fy=[*d['fyaw']]; fy[i]=h; d['fyaw']=fy
def track(K):
    "K = [(time, (values...)), ...] -> function of time, never overshoots"
    T=[k[0] for k in K]; Y=[k[1] for k in K]; return lambda q:act.pchip(T,Y,q)
def cspline(T,Y,v0,v1):
    "curve through all points with a continuous acceleration (no stall, no jerk); v0, v1 = speed at both ends"
    T=np.asarray(T,float); Y=np.asarray(Y,float); n=len(T); h=np.diff(T); A=np.zeros((n,n)); b=np.zeros((n,)+Y.shape[1:]); A[0,0]=A[-1,-1]=1; b[0]=v0; b[-1]=v1
    for i in range(1,n-1): A[i,i-1]=1/h[i-1]; A[i,i]=2/h[i-1]+2/h[i]; A[i,i+1]=1/h[i]; b[i]=3*((Y[i]-Y[i-1])/h[i-1]**2+(Y[i+1]-Y[i])/h[i]**2)
    m=np.linalg.solve(A,b)
    def f(t):
        i=int(np.clip(np.searchsorted(T,t)-1,0,n-2)); H=h[i]; u=(t-T[i])/H; return (2*u**3-3*u*u+1)*Y[i]+(u**3-2*u*u+u)*H*m[i]+(3*u*u-2*u**3)*Y[i+1]+(u**3-u*u)*H*m[i+1]
    return f
def bridge(c1,v1,c2,v2,T,t):
    "smooth way of the centre of mass during one ground contact: starts at c1 with speed v1, ends at c2 with speed v2 after T seconds"
    u=t/T; return c1*(2*u**3-3*u*u+1)+v1*T*(u**3-2*u*u+u)+c2*(3*u*u-2*u**3)+v2*T*(u**3-u*u)
def launch(pos,pT,v,TR,lo=.05,hi=.30):
    "way of a shot, discus or javelin in the hand: from its old path pos(q) with its old speed to the release point pT with the launch speed v; it only ever gets faster"
    E=lambda T:(pos(TR-T),(pos(TR-T)-pos(TR-T-.006))/.006); T=min(np.arange(lo,hi,.004),key=lambda T:abs((pT-E(T)[0]).length-.5*(E(T)[1].length+v.length)*T)); T=float(T); c,w=E(T); return TR-T,lambda q:bridge(c,w,pT,v,T,q-TR+T)
class Bits:
    "small flying things: sand, confetti, rain"
    def __init__(a,n,m,size,seed=1,flat=False):
        a.r=random.Random(seed); a.o=[]; me=(quad('b',-size,size,-size*1.5,size*1.5,0,m) if flat else box('b',(0,0,0),(size,)*3,m)).data
        for o in [x for x in sc.collection.objects if x.data==me]: bpy.data.objects.remove(o)
        for i in range(n): o=bpy.data.objects.new('bit',me); sc.collection.objects.link(o); o.hide_render=True; a.o.append(o)
        a.k=[[a.r.gauss(0,1) for _ in range(6)] for _ in range(n)]
    def burst(a,t,at,v=(1,0,2.4),spread=1.1,ground=.0,wide=1.):
        for o,k in zip(a.o,a.k):
            p=V3(at)+V3((k[3]*.12,k[4]*.12*wide,0))+V3((v[0]+k[0]*spread,k[1]*spread*wide,abs(v[2]+k[2]*spread)))*max(0,t)-V3((0,0,4.9*max(0,t)**2)); o.hide_render=t<=0 or p.z<ground; o.location=p; o.rotation_euler=(k[0]*9*t,k[1]*9*t,0)
    def fall(a,t,at,box=(5,4,5),sp=.9):
        for o,k in zip(a.o,a.k):
            u=[(x*.37)%1 for x in k]; o.hide_render=t<=0; o.location=V3(at)+V3(((u[0]-.5)*2*box[0]+.3*math.sin(t*2+k[1]*3),(u[1]-.5)*2*box[1],(u[2]*box[2]*1.6+box[2]*.6-sp*t*(.7+u[3]*.6))%(box[2]*1.6))); o.rotation_euler=(t*5+k[1],t*4+k[2],k[3])
class Ghost:
    "turns one athlete into a memory: see-through, cold and blue, brighter at the edges; g(t) = how much of him is left (1..0), he breaks up into drops from the back"
    def __init__(a,A):
        a.v=[]; seen={}
        objs=[o for o in bpy.data.objects if (o.name.startswith(A.nm) or (A.head and o.parent==A.head)) and o.type in ('MESH','CURVE','CURVES') and o.name in sc.collection.all_objects]
        for o in objs:
            for s_ in o.material_slots:
                m=s_.material
                if m is None: continue
                if m.name not in seen: seen[m.name]=a.make(m.copy(),.86 if m.name.startswith('Skin') else .97 if any(k in m.name for k in ('Hair','Brow','Lash','Stub','eye','Eye','teeth','Iris','Sclera')) else .66)
                s_.link='OBJECT'; s_.material=seen[m.name]
    def make(a,m,solid=.6):
        N,Lk=m.node_tree.nodes,m.node_tree.links; out=next(n for n in N if n.type=='OUTPUT_MATERIAL' and n.is_active_output); src=out.inputs['Surface'].links[0].from_socket; new=lambda k:N.new('ShaderNode'+k)
        g=new('NewGeometry'); lw=new('LayerWeight'); lw.inputs[0].default_value=.35; em=new('Emission'); em.inputs[0].default_value=(.16,.42,1,1)
        def math_(op,x,y,c=False):
            q=new('Math'); q.operation=op; q.use_clamp=c
            for k,z in enumerate((x,y)):
                if isinstance(z,(int,float)): q.inputs[k].default_value=z
                else: Lk.new(z,q.inputs[k])
            return q.outputs[0]
        base=new('MixShader'); base.inputs[0].default_value=.55; Lk.new(src,base.inputs[1]); Lk.new(em.outputs[0],base.inputs[2])
        no=new('TexNoise'); no.inputs['Scale'].default_value=9; no.inputs['Detail'].default_value=5; at=new('Attribute'); at.attribute_name='Rest'; Lk.new(at.outputs['Vector'],no.inputs['Vector'])
        v=new('Value'); a.v.append(v); lft=math_('SUBTRACT',v.outputs[0],math_('MULTIPLY',math_('SUBTRACT',no.outputs[0],.28),2.2)); keep=math_('GREATER_THAN',lft,0); rim=math_('MULTIPLY',math_('LESS_THAN',lft,.07),math_('LESS_THAN',v.outputs[0],.93))
        Lk.new(math_('ADD',math_('MULTIPLY',rim,3.),math_('ADD',.10,math_('MULTIPLY',math_('POWER',lw.outputs['Facing'],2.2),1.5))),em.inputs[1])
        al=math_('MULTIPLY',keep,math_('ADD',solid,math_('MULTIPLY',lw.outputs['Facing'],1-solid))); front=math_('SUBTRACT',1,g.outputs['Backfacing']); al=math_('MULTIPLY',math_('MULTIPLY',al,front),math_('MULTIPLY',v.outputs[0],1.7,True))
        tr=new('BsdfTransparent'); mx=new('MixShader'); Lk.new(al,mx.inputs[0]); Lk.new(tr.outputs[0],mx.inputs[1]); Lk.new(base.outputs[0],mx.inputs[2]); Lk.new(mx.outputs[0],out.inputs['Surface']); return m
    def __call__(a,k):
        for v in a.v: v.outputs[0].default_value=k
def confetti(n=260):
    m=mat('conf',(.8,.6,.15),.5); N,L,p=nodes(m); oi=N.new('ShaderNodeObjectInfo'); w=N.new('ShaderNodeTexWhiteNoise'); w.noise_dimensions='1D'; L(oi.outputs['Random'],w.inputs['W']); L(w.outputs['Color'],p.inputs['Base Color']); return Bits(n,m,.02,4,True)
def rain(n=2600,at=(0,0,0),w=9,th=1.):
    m=mat('rain' if th==1 else 'rain fine',(.7,.8,.95) if th==1 else (.35,.55,.95),.1,0,.16); r=random.Random(2); vs=[];fs=[]
    for i in range(n): x,y,z=r.uniform(-w,w),r.uniform(-w,w),r.uniform(0,8); k=len(vs); vs+=[(x,y,z),(x+.0024*th,y+.0018*th,z),(x+.0024*th,y+.0018*th,z+.20),(x,y,z+.20)]; fs.append((k,k+1,k+2,k+3))
    o=[mesh('rain',vs,fs,m) for _ in (0,1)]
    def f(t,c):
        for i,q in enumerate(o): q.location=(c[0],c[1],((-7.5*t)%8)-8*i)
    return f
def wet():
    for n in ('track','grass'):
        p=nodes(bpy.data.materials[n])[2]; p.inputs['Roughness'].default_value=.16 if n=='track' else .45
        p.inputs['Base Color'].default_value=(.05,.01,.008,1)
def medal(col=(.75,.76,.78)):
    m=mat('medal',col,.22,1.); r=mat('ribbon',(.02,.06,.25),.6); d=mesh('medal',[(.0035*s,.036*math.cos(a*math.pi/24),.036*math.sin(a*math.pi/24)) for s in(-1,1) for a in range(48)],[tuple(range(48)),tuple(range(95,47,-1))]+[(i,48+i,48+(i+1)%48,(i+1)%48) for i in range(48)],m); L=[tube('rib',[(0,0,0)]*6,.0065,r) for _ in (0,1)]
    def f(d_):
        Rc=d_['Rc']; c=shoulder_mid(d_); at=lambda x,y,z:c+Rc@V3((x,y,z)); b=at(.150,0,-.255)
        for i,q in enumerate(L): y=1-2*i; move_tube(q,[at(-.035,.070*y,.045),at(.03,.088*y,.028),at(.088,.076*y,-.03),at(.128,.05*y,-.10),at(.146,.025*y,-.16),at(.150,.004*y,-.215)])
        d.location=b; d.rotation_mode='QUATERNION'; d.rotation_quaternion=Rc.to_quaternion()
    return f
SCENES={}
def mocap_foot(n):
    "ball of the left foot at the release"
    import mocap; c=mocap.Clip(n); return c.C['bxL'][c.k0][:2]
def scene(sec):
    def w(f): SCENES[f.__name__]=(sec,f); return f
    return w
run=lambda x,ph,v,c,e,T,y=0:Runner(x,ph,v if callable(v) else (lambda t:v),c if callable(c) else (lambda t:c),e if callable(e) else (lambda t:e),T,y)
FIN=mat('finish',(.85,.85,.85),.6)
# ================================================================ 0 prologue
import os; PROP=tuple(map(float,os.environ.get('PROP','-.60,.40,1,.4,.6,.6').split(',')))      # 1500 m: where he props himself up (forward, left), where the fingers point, elbow out and down
@scene(10)
def s00():
    S=Stadium(x=(30,126)); wet(); rn=rain(); Y=younger(); R=rival(0); quad('fin',99.95,100.05,-4.88,4.88,.005,FIN); md=medal()
    y=run(91.3,.1,7.6,1.95,.8,5,-.6); r=run(92.5,.45,lambda t:7.9,1.98,.8,5,.75)
    kn=Act([(0,dict(P=(0,0,.532),pel=(6,0),chest=(24,0),head=(48,0),aL=(-.43,.11,.075),aR=(-.43,-.11,.075),pL=152,pR=152,sL=(20,18,7),sR=(20,18,7))),(3,dict(P=(-.05,0,.530),chest=(38,0),head=(66,0),sL=(34,10,6),sR=(34,10,6)))],at=(104,-.6))
    st=Act([(0,dict(head=(14,0),chest=(4,0))),(1,{}),(2,dict(head=(4,6))),(3,dict(head=(0,8)))],at=(80,0),face=-75)
    def f(t):
        k=cut(t,0,4,7); R.show(r.pose(min(t,4)) if k==0 else r.pose(0)); S.cheer(t,(.6,.1,.1)[k])
        if k==0:
            d=y.pose(t); d=lean(d,6*sm(t,.6,1.4)); Y.show(d,mood={'pain':.8,'open':.5}); x=d['P'].x; S.light((x,0,1.2),(4,-3,2.6),(-4,3,3),300,700); rn(t,(x+2,-2)); S.shoot((x+5.6-.35*t,-3.1,.75),(x+.35,.05,1.02),62,(x,-.6,1.4),2.8)
        elif k==1:
            u=t-4; d=kn.pose(u); Y.show(d,mood={'sad':1,'blink':sm(u,1,1.4)}); S.light(d['P']+V3((0,0,.4)),(-2.6,-3,3),(-3,3,2.5),180,620); rn(t,(104,-1)); S.shoot((107.9-.35*u,-3.2,.62),(104.05,-.6,.62),70,head(d),2.8)
        else:
            u=t-7; d=st.pose(u); md(d); Y.show(d,look=(0,-.22+.3*sm(u,1.2,1.8)),mood={'sad':.9,'blink':sm(u,.8,.9)-sm(u,1.0,1.12)}); h=head(d); S.light(h,(1.2,-3.4,1.5),(-2.4,2.8,1.8),150,480); rn(t,(80.8,-3.2)); S.shoot(h+V3((.95,-2.75,-.02)),h+V3((0,0,-.19)),92-6*u/3,h+V3((.03,-.08,0)),3.2)
    return f
# ================================================================ 1 100 m
class Starter(Runner):
    """Out of the blocks. w = seconds after the first movement. The left (front) foot stays on its block until .36 s, the right one until .18 s; the speed only grows while a foot pushes."""
    boost=.80
    ST=[(1,.43,.61),(0,.675,.835),(1,.895,1.04),(0,1.10,1.235),(1,1.30,1.425),(0,1.495,1.61),(1,1.685,1.795),(0,1.875,1.98),(1,2.065,2.165),(0,2.255,2.35)]      # foot, lands, leaves
    VV=[3.5,4.45,5.25,5.9,6.45,6.9,7.3,7.65,7.95,8.2,8.4]; OFF=[-.22,-.17,-.13,-.10,-.08,-.07,-.06,-.05,-.05,-.04]
    BL=.05                                      # the blocks hold the feet a little above the track
    def __init__(s,line,y,k=1.):
        k=1/k; st=[(f,a*k,b*k) for f,a,b in s.ST]; s.t1,s.t2=.18*k,.36*k
        def v(t):
            if t<=0: return 0.
            if t<s.t2: return s.VV[0]/k*(t/s.t2)**1.25
            o=s.VV[0]
            for (_,a,b),q in zip(st,s.VV[1:]):
                if t<a: return o/k
                if t<b: return (o+(q-o)*(t-a)/(b-a))/k
                o=q
            return o/k
        super().__init__(line-.50,0,v,lambda t:2.4,lambda t:1.,2.4,y); s.line=line; T0=s.T0-1; ev=[[(T0,s.t2,line-.62)],[(T0,s.t1,line-1.02)]]; K=[(T0,-.02),(0,-.02),(s.t2,.30)]
        for n,((f,a,b),o) in enumerate(zip(st,s.OFF)): ev[f].append((a,b,s.at(s.X,(a+b)/2)-.04+o)); K.append((a,.5+.5*n))
        for f in (0,1): ev[f].append((9,9.1,99.))
        s.ev=ev; N=len(s.F); s.F=list(np.interp([s.T0+i/s.HZ for i in range(N)],*zip(*K))); s.Hz=track([(-1,(.82,)),(0,(.82,)),(.18*k,(.822,)),(.36*k,(.865,)),(.52*k,(.868,)),(.755*k,(.888,)),(.97*k,(.906,)),(1.17*k,(.92,)),(1.36*k,(.932,)),(1.55*k,(.942,)),(1.93*k,(.957,)),(2.4*k,(.97,))]); s.k=k
    def beta(s,t): return .30
    def foot(s,i,t): s.now=t; return Runner.foot(s,i,t)
    def leg(s,u,e): return Runner.leg(s,u,mixf(.35,1,sm(s.now,.4,2)))          # the first steps swing low over the track
    def height(s,t): return float(s.Hz(t)[0])-.014*sm(t,.4,1.2)*math.cos(4*math.pi*(s.at(s.F,t)-.14))
    def stance(s,ev,t):
        if ev[0]>-1: return Runner.stance(s,ev,t)
        h=s.hipat(t); i=ev[2]<s.line-.8; p=58 if i else 34; e=ev[1]; p=mixf(p,74 if i else 62,sm(t,e*.35,e))
        for q in range(40):
            a=V3((ev[2],0,s.BL))+foot_off(p)
            if (a-h).length<=.886: break
            p+=1
        return a,p
    def pose(s,t):
        s.inn=mixf(.25,.9,sm(t,.9,2.)); s.bk=1-sm(t,.8,2.2); d=Runner.pose(s,t,1+(s.boost-1)*(1-sm(t,1.1,2.2))); set_=set_position(s.line,s.y,96)
        for i in (0,1):                              # in the blocks the feet stand 9 cm left and right of the middle
            q=.045*(1-2*i)*(1-sm(t,(s.t2,s.t1)[i],.6*s.k)); d['ankle'][i]=d['ankle'][i]+V3((0,q,0)); d['knee'][i]=d['knee'][i]+V3((0,q,0))
        L=float(s.LN(t/s.k)[0]); o=lean(d,L); m=mix(set_,o,sm(t,.03,.30*s.k))
        w2=sm(t,0,.21*s.k)                          # the hands are the first thing that moves
        for i in (0,1): z=shoulder(m,i)-shoulder(o,i); m['wrist'][i]=set_['wrist'][i].lerp(o['wrist'][i]+z,w2); m['elbow'][i]=set_['elbow'][i].lerp(o['elbow'][i]+z,w2)
        for k in ('ankle','knee','pitch'): m[k]=[*d[k]]
        m['P']=d['P']; m['plant']=d['plant']; m['Rh']=rot(float(s.HD(t/s.k)[0]),0)
        for i in (0,1):
            h=m['P']+m['Rp']@V3((0,.09*(1-2*i),-.04)); q=m['ankle'][i]-h
            if q.length>.895: m['ankle'][i]=h+q*(.895/q.length)
        return m
    LN=staticmethod(track([(0,(40,)),(.36,(40,)),(.8,(38,)),(1.3,(30,)),(1.85,(20,)),(2.4,(14,))])); HD=staticmethod(track([(0,(96,)),(.36,(62,)),(.9,(48,)),(1.4,(34,)),(1.9,(20,)),(2.4,(10,))]))
@scene(13)
def s01():
    S=Stadium(x=(-52,125)); H=hero(); Rv=[(rival(i),yy) for i,yy in ((0,1.22),(1,2.44),(2,-1.22),(4,3.66))]; quad('sl',.60,.65,-4.88,4.88,.005,FIN); quad('fin',99.95,100.05,-4.88,4.88,.005,FIN); C=confetti(); bl=mat('block',(.12,.12,.13),.4,.6)
    for yy in (0,1.22,2.44,-1.22,3.66):
        for sx,sy in ((-.80,.09),(-1.20,-.09)): box('blk',(.62+sx+.62-.55,yy+sy,.075),(.16,.10,.11),bl,Matrix.Rotation(rad(-35),3,'Y'))
        box('rail',(-.42,yy,.012),(.9,.05,.02),bl)
    G=[Starter(.62,0,1.)]+[Starter(.62,yy,.975-.015*i) for i,(_,yy) in enumerate(Rv)]
    for g_,b_ in zip(G[1:],(.70,.92,.62,.78)): g_.boost=b_                         # nobody starts exactly like his neighbour
    race=[run(52,.1,9.6,2.25,1,5)]+[run(51.2-.45*i,.3*i+.2,9.42-.05*i,2.22+.03*i,1,5,yy) for i,(_,yy) in enumerate(Rv)]; sl=lambda m:(lambda t:m*(9.5-6.6*sm(t,.4,3.2)),lambda t:2.25-.95*sm(t,.4,3.2),lambda t:1-.95*sm(t,.35,2.8)); home=[run(96.4,.1,*sl(1),5)]+[run(94.6-.4*i,.3*i,*sl(.97),5,yy) for i,(_,yy) in enumerate(Rv)]
    for L_ in (G,race,home):
        for j_,q_ in enumerate(L_): q_.hand=('blade','run','blade','run','blade')[j_]
    def f(t):
        k=cut(t,0,3,5,9); S.cheer(t,(.15,.7,1,1)[k])
        if k==0:
            br=math.sin(t*3.6); d=set_position(.62,0,84-16*sm(t,1,2),br); H.show(d,look=(0,.25*sm(t,1.2,1.8)),mood={'blink':max(sm(t,.3,.38)-sm(t,.45,.55),sm(t,2.1,2.17)-sm(t,2.22,2.32))})
            for i,(R,yy) in enumerate(Rv): R.show(set_position(.62,yy,64+6*i,math.sin(t*3+i)))
            h=head(d); S.light(h,(2.2,-2.2,1.3),(-2.2,2.6,1.7),130,380); S.shoot((3.3-.7*t/3,-.75,.50),h+V3((-.02,0,.0)),78,h,3.2)
        elif k==1:
            u=t-3; L=[]
            for i,((R,yy),q) in enumerate([((H,0),G[0])]+list(zip(Rv,G[1:]))):
                d=q.pose(max(0,u-.12-(0,.035,.075,.02,.055)[i])); R.show(d,**({'mood':{'pain':.5}} if i==0 else {})); L.append(d)
            p=L[0]['P']; S.light(p+V3((0,0,.4)),(3.4,-3,2.4),k=260); S.shoot((max(4.6,p.x+3.0),-2.6,.38),p+V3((.3,.1,.12)),36,p,2.8)
        elif k==2:
            u=t-5; D=[q.pose(u) for q in race]; [R.show(d) for (R,_),d in zip(Rv,D[1:])]; H.show(D[0],mood={'open':.35}); x=race[0].at(race[0].X,u); S.light((x,0,1.3)); S.shoot((x+2.2+1.8*u/4,-5.6+1.2*u/4,.95+.01*math.sin(u*17)),(x+.25,.1,1.08),40,(x,0,1.2),2.8)
        else:
            u=t-9; D=[q.pose(u) for q in home]; [R.show(d) for (R,_),d in zip(Rv,D[1:])]; d=D[0]; up=dict(d,wrist=[*d['wrist']],elbow=[*d['elbow']]); [arm(up,i,160+4*math.sin(u*8+i),14,26,-.3) for i in (0,1)]; w=sm(u,.8,1.6); d=mix(d,lean(up,-7),w); [d['wrist'].__setitem__(i,d['wrist'][i]+d['Rc']@V3((.13,.13*(1-2*i),0))*math.sin(math.pi*w)) for i in (0,1)]; H.show(d,mood={'shout':w*(1-.5*sm(u,3.0,3.8)),'joy':.7*w,'blink':.6*w}); x=d['P'].x; C.fall(u,(x+1,0,0)); S.light((x,0,1.5),(4,-3,1.8)); S.shoot((x+5.0-.35*u,-1.5,.95),(x,.1,1.34),44,head(d),2.8)
    return f
# ================================================================ 2 long jump
FY=-8.0
def runway(x0,x1,y=FY): quad('runway',x0,x1,y-.61,y+.61,.002,bpy.data.materials['track']); [quad('rl',x0,x1,y+s*.61-.025,y+s*.61+.025,.004,WHITE) for s in (-1,1)]
def pitl(x0,x1,y):
    m=surf('sand',(.50,.38,.23),(.62,.49,.32),9,.95,.02,30); n=170; vs=[];fs=[]; r=random.Random(3)
    for i in range(n+1):
        for j in range(49): X=x0+(x1-x0)*i/n; Y=y-1.4+2.8*j/48; vs.append((X,Y,.004+.014*math.sin(X*5+Y*3)*math.sin(Y*7-X)+r.uniform(0,.012)))
    for i in range(n):
        for j in range(48): k=i*49+j; fs.append((k,k+49,k+50,k+1))
    mesh('sand',vs,fs,m); [box('kerb',((x0+x1)/2,y+q*1.45,.03),(x1-x0,.1,.07),WHITE) for q in (-1,1)]; return m
@scene(12)
def s02():
    S=Stadium(x=(-52,112)); H=hero(); runway(0,51); sm_=pitl(53,63,FY); box('board',(50.2,FY,.004),(.2,1.22,.012),WHITE); B=Bits(1900,sm_,.011); sand=bpy.data.objects['sand'].data; SV=np.array([v.co for v in sand.vertices])
    st=Act([(0,dict(chest=(10,0),head=(18,0),sL=(4,24,11),sR=(4,24,11))),(1,dict(chest=(0,0),head=(-4,0))),(1.9,dict(chest=(9,0),head=(8,0)))],at=(10,FY))
    # q = real seconds, 0 = the toe leaves the board. Run -> last contact (right foot on the board) -> one parabola with g = 9.81 -> braked by the sand
    BX=50.17; TD=-.105; vx,vz=8.35,3.4; ap=run(0,.1,9.3,2.2,1,5,FY); ev=[e for e in ap.ev[1] if e[0]>3.2][0]; sh=V3((BX-ev[2],0,0)); rn0=lambda q:turn(ap.pose(ev[0]+q-TD),(0,0,0),0,sh)
    e0=rn0(TD); fr=e0['ankle'][0]-e0['P']                # the free leg swings on from the running stride without a stop
    to=Act([(TD,dict(P=(-.47,0,.90),pel=(-3,0),chest=(-3,0),head=(-2,0),aR=(0,-.045,.075),pR=-4,aL=(-.47+fr.x,.06,.90+fr.z),pL=e0['pitch'][0],sL=(-22,86,12),sR=(8,88,12))),(-.055,dict(P=(-.03,0,.93),pel=(0,0),chest=(-2,0),aR=g(0,-.045,4),pR=4,aL=(.10,.08,.50),pL=62,sL=(-36,76,12),sR=(42,80,12))),(-.024,dict(P=(.23,0,.985),aR=g(0,-.045,16),pR=16,aL=(.46,.085,.545),pL=36,sL=(-42,69,13),sR=(66,76,12))),(0,dict(P=(.46,0,1.052),pel=(1,0),chest=(-5,0),head=(-5,0),aR=g(0,-.045,56),pR=56,aL=(.86,.09,.60),pL=10,sL=(-46,62,14),sR=(86,72,12))),(.03,{})],at=(BX-.13,FY))
    fl=Act([(-.03,dict(air=1,pel=(1,0),chest=(-4,0),head=(-5,0),fL=(.36,.09,-.44),fR=(-.20,-.06,-.87),sL=(-34,66,14),sR=(66,74,12))),(0,dict(pel=(1,0),chest=(-5,0),fL=(.42,.09,-.42),fR=(-.35,-.05,-.85),sL=(-46,62,14),sR=(86,72,12))),
            (.05,dict(fL=(.66,.095,-.42),fR=(-.47,-.07,-.70),sL=(-66,56,48),sR=(88,62,14))),(.10,dict(pel=(-2,0),chest=(-6,0),head=(-7,0),fL=(.80,.10,-.37),fR=(-.50,-.09,-.55),sL=(-104,64,46),sR=(92,40,16))),(.145,dict(pel=(-4,0),chest=(-9,0),fL=(.72,.10,-.50),fR=(-.47,-.10,-.52),sL=(-156,52,34),sR=(100,30,18))),
            (.20,dict(pel=(-8,0),chest=(-18,0),head=(-10,0),fL=(.26,.11,-.80),fR=(-.50,-.12,-.60),sL=(-190,28,26),sR=(128,24,22))),
            (.32,dict(pel=(-12,0),chest=(-28,0),head=(-16,0),fL=(-.24,.12,-.76),fR=(-.44,-.12,-.60),sL=(-196,20,22),sR=(172,14,16))),
            (.46,dict(pel=(-10,0),chest=(-22,0),head=(-10,0),fL=(-.34,.12,-.64),fR=(-.22,-.12,-.72),sL=(-192,14,22),sR=(180,16,16))),
            (.56,dict(pel=(-4,0),chest=(14,0),head=(4,0),fL=(.34,.11,-.56),fR=(.20,-.12,-.64),sL=(-202,18,20),sR=(142,14,30))),
            (.69,dict(pel=(2,0),chest=(56,0),head=(30,0),fL=(.87,.10,-.04),fR=(.85,-.11,-.11),sL=(-248,12,16),sR=(70,14,40))),
            (.86,dict(pel=(5,0),chest=(66,0),head=(34,0),fL=(.82,.10,-.27),fR=(.79,-.11,-.32),sL=(-298,10,18),sR=(34,14,34)))])
    raw=lambda q:turn(fl.pose(q),(0,0,0),0,(50.4+8*q,FY,1.))
    for _ in range(4): sh.x+=com(to.pose(TD)).x-com(rn0(TD)).x
    dip=lambda q:.035*sm(q,TD-.27,TD-.06); c0=com(rn0(TD))-V3((0,0,dip(TD))); w0=(com(rn0(TD))-com(rn0(TD-.04)))/.04; w0.z=.1; a0=com(to.pose(0)); v0=V3((vx,0,vz)); par=lambda q:a0+v0*q-V3((0,0,4.905*q*q))
    tc=.7
    while min(a.z for a in put(raw(tc),par(tc))['ankle'])>.085: tc+=.002
    HIT=put(raw(tc),par(tc)); xh=max(a.x for a in HIT['ankle']); cc=par(tc); vc=v0-V3((0,0,9.81*tc))
    # in the sand: the heels dig in and plough on, the knees fold, the hips slide down into the hole the heels made
    ld=Act([(0,dict(P=(-.68,0,.44),pel=(5,0),chest=(66,0),head=(34,0),aL=(0,.11,.08),aR=(-.03,-.12,.08),pL=-30,pR=-30,sL=(62,10,18),sR=(34,14,34))),(.05,dict(P=(-.38,0,.28),aL=(.16,.12,.0),aR=(.12,-.13,.0),pL=-26,pR=-26,pel=(0,0),chest=(68,0),sL=(40,12,24),sR=(8,16,36))),(.14,dict(P=(-.06,0,.17),pel=(-10,0),chest=(58,0),head=(22,0),aL=(.36,.14,-.03),aR=(.31,-.15,-.03),pL=-14,pR=-14,sL=(6,22,40),sR=(-22,24,44),spread=.10)),(.30,dict(P=(.08,0,.145),pel=(-10,0),chest=(46,2),head=(8,-6),aL=(.46,.14,-.04),aR=(.42,-.15,-.04),pL=-8,pR=-8,sL=(26,34,44),sR=(-30,20,40),spread=.14)),(.42,dict(P=(.15,0,.17),pel=(2,2),chest=(56,3),head=(10,-8),aR=(.44,-.15,-.03),sL=(38,34,36),sR=(-20,22,38))),(.64,dict(P=(.33,0,.27),pel=(20,4),chest=(70,6),head=(18,-10),aL=(.50,.15,-.03),aR=(.47,-.16,-.03),sL=(58,20,26),sR=(-6,26,30)))],at=(xh,FY))
    ce=com(ld.pose(.30)); drift=lambda e:(com(ld.pose(e))-ce)*sm(e,.26,.40) if e>.26 else V3((0,0,0)); tau=(ce.x-cc.x)/vc.x
    def path(q):
        if q<TD: return com(rn0(q))-V3((0,0,dip(q)))
        if q<0: return bridge(c0,w0,a0,v0,-TD,q-TD)
        if q<tc: return par(q)
        e=q-tc; w=19.; x0=cc.z-ce.z; return V3((cc.x+vc.x*tau*(1-math.exp(-e/tau)),mixf(cc.y,ce.y,sm(e,0,.3)),ce.z+math.exp(-w*e)*(x0+(vc.z+w*x0)*e)))+drift(e)
    def jump(q):
        c=path(q)
        if q<TD+.004: d=rn0(q); w=sm(q,TD-.085,TD); return put(mix(d,to.pose(TD),w) if w>0 else d,c,(1,1)) if q>TD-.29 else d
        if q<-.03: return put(to.pose(q),c,(0,1))
        if q<.03: return put(mix(put(to.pose(q),c,(0,1)),put(raw(q),c),sm(q,-.03,.03)),c,(0,1-sm(q,-.004,.03)))
        if q<tc: return put(raw(q),c)
        w=sm(q,tc,tc+.05); L_=put(ld.pose(q-tc),c,(1,1)); return L_ if w>=1 else put(mix(put(raw(min(q,.86)),c,(0,0)),L_,w),c,(1,1))
    jump=freeleg(jump,0,-.215,-.004,[(-.17,-4,104),(-.14,0,112),(TD,14,118),(-.075,38,114),(-.045,63,104),(-.02,82,90)],path)
    def crater(e):
        "heels and hips push the sand up into a rim"
        Q=SV.copy(); w=1-math.exp(-max(0,e)/.05) if e>0 else 0
        if w>0: x1=xh+.46*w; u=np.clip(SV[:,0],xh-.10,x1); r=np.hypot((SV[:,0]-u)/1.0,(SV[:,1]-FY)*.85); fr=1+.9*np.clip((SV[:,0]-xh)/.6,0,1); Q[:,2]=SV[:,2]*(1-w*np.exp(-(r/.30)**4))+w*.085*fr*np.exp(-((r-.42)/.13)**2)
        sand.vertices.foreach_set('co',Q.ravel()); sand.update()
    Q0=-.22
    ju=Act([(0,dict(P=(0,0,.62),pel=(30,0),chest=(46,0),head=(30,0),aL=g(-.1,.13,28),aR=g(-.1,-.13,28),pL=28,pR=28,sL=(20,20,14),sR=(20,20,14))),(.8,dict(P=(0,0,.92),aL=g(-.1,.13),aR=g(-.1,-.13),pL=0,pR=0,pel=(2,0),chest=(-4,0),head=(-8,0),sL=(60,95,40),sR=(60,95,40))),(1.2,dict(P=(0,0,.86),pel=(8,0),chest=(8,0),head=(-4,0),sL=(38,118,34),sR=(38,118,34))),(1.6,dict(P=(0,0,.93),pel=(-3,0),chest=(-12,0),head=(-18,0),sL=(42,100,52),sR=(42,100,52))),(3,{})],at=(59.4,FY),face=-55)
    def f(t):
        k=cut(t,0,2,5,9); S.cheer(t,(.15,.6,.8,1)[k])
        if k==0: d=st.pose(t); H.show(d,mood={'blink':sm(t,.5,.7)-sm(t,1.2,1.4),'open':.18*sm(t,1.2,1.6)}); h=head(d); S.light(h,(2.4,-2.4,1.2),k=150,r=380); S.shoot(h+V3((2.5-.2*t,-1.2,-.05)),h+V3((0,0,-.05)),88,h,2.8)
        elif k==1: u=t-2; d=jump(Q0-3+u); H.show(d,mood={'open':.3}); x=d['P'].x; S.light((x,FY,1.3)); S.shoot((x+3.4-.7*u,FY-4.6,.55),(x+.35,FY,1.02),52,(x,FY,1.2),2.8)
        elif k==2:
            q=Q0+(t-5)/2.6; d=jump(q); e=q-tc; crater(e); B.burst(e,(xh+.10+.25*(1-math.exp(-max(0,e)/.08)),FY,.03),(1.2,0,1.6),1.15,0.,2.6); H.show(d,mood={'open':.7,'pain':.35*sm(q,.5,.8)}); p=d['P']; S.light(p+V3((0,0,.3)),(2.6,-3.6,2.2)); S.shoot((55.0+1.9*sm(q,-.1,1.0),FY-5.9,.62),(p.x+.25,FY,mixf(p.z+.20,.85,.35)),50+8*sm(q,.5,.9),p,2.8)
        else: crater(1); [setattr(o,'hide_render',True) for o in B.o]; u=t-9; d=ju.pose(u); w=sm(u,1.0,1.5); H.show(d,mood={'shout':w,'pain':.4*w,'open':.2}); h=head(d); S.light(h,(2.6,-2.6,1.3)); S.shoot((62.0-.12*u,FY-3.5,1.0+.1*u),(59.4,FY,1.22),50,h,2.8)
    return f
# ================================================================ 3 shot put
@scene(11)
def s03():
    S=Stadium(x=(-52,110)); H=hero(); X=40.; quad('pad',X-1.5,X+1.6,FY-1.5,FY+1.5,.002,bpy.data.materials['concrete']); ring=tube('ring',[(X+1.07*math.cos(a/16*math.pi),FY+1.07*math.sin(a/16*math.pi),.01) for a in range(33)],.012,WHITE); [box('stop',(X+1.13*math.cos(a),FY+1.13*math.sin(a),.05),(.11,.26,.10),WHITE,Matrix.Rotation(a,3,'Z')) for a in (-.42,-.21,0,.21,.42)]
    ball=mesh('shot',[tuple(V3((math.cos(a/12*math.pi)*math.sin(b/12*math.pi),math.sin(a/12*math.pi)*math.sin(b/12*math.pi),math.cos(b/12*math.pi)))*.06) for b in range(13) for a in range(24)],[(b*24+a,b*24+(a+1)%24,b*24+24+(a+1)%24,b*24+24+a) for b in range(12) for a in range(24)],mat('iron',(.22,.20,.18),.35,.9))
    neck=lambda d:shoulder_mid(d)+d['Rc']@V3((.065,-.122,.058))
    st=Act([(0,dict(chest=(4,0),head=(8,14),sL=(40,60,18))),(1.8,dict(chest=(-2,0),head=(2,14))),(3,dict(chest=(4,0)))],at=(X-.6,FY),face=-20)
    # the glide, right-handed: back to the field, T, crouch, low kick, land with the shoulders still closed, hips lead, block on the left leg, push, reverse.
    # He turns ANTI-clockwise (heading 180 -> 270 -> 360): the left side leads, the shot comes last.
    def G(bx,by,hd,p=0): a=rad(p); c=.13*math.cos(a)-.056*math.sin(a); return (bx-c*math.cos(rad(hd)),by-c*math.sin(rad(hd)),.017+.018*sm(p,15,55)+.13*math.sin(a)+.056*math.cos(a))
    th_=Act([(0,dict(P=(-.80,0,.86),yaw=180,pel=(22,0),chest=(46,0),head=(20,0),aR=G(-.93,.05,180),aL=G(-.50,-.09,180,50),pL=50,sL=(62,8,8))),
     (.30,dict(P=(-.84,0,.80),pel=(46,0),chest=(80,0),head=(46,0),aL=(-.08,-.07,.60),pL=112,sL=(82,8,6))),
     (.58,dict(P=(-.82,0,.64),pel=(42,0),chest=(76,0),head=(44,0),aL=(-.66,-.09,.26),pL=104)),
     (.80,dict(P=(-.50,0,.67),pel=(36,0),chest=(72,0),aL=(.20,.00,.30),pL=78,aR=G(-.93,.05,180))),
     (.90,dict(P=(-.28,0,.73),aL=(.46,.06,.20),pL=48,aR=G(-.84,.04,186,22),pR=22)),
     (.98,dict(P=(-.11,0,.73),yaw=196,twist=-12,aR=(-.24,.0,.15),pR=20,aL=(.62,.10,.15),pL=22,sL=(92,8,14))),
     (1.04,dict(P=(-.02,0,.72),yaw=215,twist=-26,pel=(28,0),chest=(54,0),head=(30,0),aR=G(-.16,-.04,232,18),pR=18,aL=G(.76,.08,315,8),pL=8,sL=(98,10,24))),
     (1.09,dict(P=(.05,0,.73),yaw=236,twist=-40,pel=(22,0),chest=(46,0),aL=G(.76,.08,315),pL=0,aR=G(-.16,-.04,240,26),pR=26,sL=(114,12,38))),
     (1.17,dict(P=(.175,0,.81),yaw=279,twist=-50,pel=(12,3),chest=(33,4),head=(0,0),aR=G(-.14,-.04,285,40),pR=40,sL=(108,18,58))),(1.21,dict(P=(.245,0,.857),yaw=303,twist=-44,chest=(23,7),pel=(6,4),aR=G(-.125,-.04,305,46),pR=46,sL=(84,34,62))),
     (1.25,dict(P=(.315,0,.90),yaw=326,twist=-37,pel=(0,4),chest=(-2,10),head=(-20,0),aR=G(-.11,-.04,325,52),pR=52,sL=(62,60,56))),
     (1.34,dict(P=(.47,0,1.01),yaw=373,twist=2,pel=(2,0),chest=(2,-7),head=(-24,0),aR=G(-.02,-.04,350,60),pR=60,aL=G(.76,.08,322,16),pL=16,sL=(-10,106,34))),
     (1.52,dict(P=(.56,0,.90),yaw=402,pel=(10,0),chest=(26,0),head=(-10,-24),aR=G(.74,-.06,382,8),pR=8,aL=(.24,.30,.34),pL=52,sL=(-30,70,40))),
     (1.85,dict(P=(.60,0,.94),yaw=418,pel=(34,0),chest=(50,0),head=(-10,-40),aR=G(.74,-.06,394),pR=0,aL=(-.20,.44,.66),pL=80,sL=(-10,30,62))),
     (2.2,dict(P=(.59,0,.91),pel=(20,0),chest=(28,0),aL=(-.06,.36,.46),pL=60))],at=(X,FY))
    class th:
        @staticmethod
        def pose(q): d=th_.pose(q); I=lambda T,Y:rad(float(np.interp(q,T,Y))); d['fyaw']=(I((.90,1.09,1.34,1.52,1.85),(180,315,322,402,424)),I((.80,.90,1.04,1.09,1.17,1.25,1.34,1.52,1.85),(180,186,232,240,285,325,350,382,394))); return d
    # from the landing after the glide on: a real delivery (3D recording). It joins 0.55 s before the release, where both bodies differ by 12 degrees on average
    import mocap; TR=1.57; sc=mocap.Clip('shotS0201',(X+.76,FY+.08),1.,tuple(mocap_foot('shotS0201'))); VS=V3((9.4,0,7.7))
    def put_shot(q):
        "body and shot at time q"
        d=th.pose(min(q,1.06)); p=neck(d); palm(d,1,p,d['Rc']@V3((-.50,.66,.62)),d['Rc']@V3((.15,.80,.58)),1,.075,1.5,.3,.14); w=sm(q,.99,1.06)
        if w<=0: return d,p
        e=sc.pose(q-TR,stand); f_,n_=sc.hand(q-TR); b_=e['wrist'][1]+f_*.084+n_*.075; e['fyaw']=tuple(y+2*math.pi*round((z-y)/2/math.pi) for y,z in zip(e['fyaw'],d['fyaw'])); return mix(d,e,w),p.lerp(b_,w)
    kn=Act([(0,dict(P=(0,0,.88),pel=(10,0),chest=(16,0),head=(0,0),aL=g(.12,.15),aR=g(-.14,-.13),sL=(10,20,10),sR=(10,20,10))),(.7,dict(P=(0,0,.72),pel=(40,0),chest=(66,2),head=(44,0),aL=g(.12,.15,16))),(2.4,dict(P=(-.02,-.02,.74),chest=(62,3),head=(26,0))),(3.4,dict(P=(0,-.03,.80),pel=(24,0),chest=(40,0),head=(6,10))),(5,dict(P=(0,-.03,.83),chest=(34,0),head=(-2,14)))],at=(X+.4,FY),face=-50)
    def f(t):
        k=cut(t,0,3,6); S.cheer(t,(.1,.5,.25)[k])
        if k==0: d=st.pose(t); p=neck(d); palm(d,1,p,d['Rc']@V3((-.50,.66,.62)),d['Rc']@V3((.15,.80,.58)),gap=.075,out=1.3,down=.9,reach=.14); ball.location=p; hshape(d,1,cup=1); H.show(d,mood={'blink':1-sm(t,1.95,2.12)}); h=head(d); S.light(h,(2.2,-2.6,1.1),k=140,r=360); S.shoot(h+V3((2.0-.12*t,-1.5,-.02)),h+V3((0,0,-.07)),95,h+V3((.05,-.05,0)),2.8)
        elif k==1:
            q=(t-3)*.78; d,p=put_shot(q)
            if q>TR: s_=q-TR; p=put_shot(TR)[1]+V3((9.4*s_,0,7.7*s_-4.905*s_*s_))
            ball.location=p
            r2=sm(q,TR,TR+.06); hshape(d,1,cup=1-r2,flick=r2*(1-sm(q,TR+.5,TR+.9))); hshape(d,0,blade=.6*(1-sm(q,1.1,1.3)),fist=.8*sm(q,1.1,1.3)*(1-sm(q,1.6,1.9)))
            H.show(d,mood={'pain':.6*sm(q,.8,1.1),'shout':.9*sm(q,1.15,1.3)}); S.light((X,FY,1.2),(3,-3.4,2.4)); S.shoot((X+3.9,FY-4.4,.55),(X+.06,FY,mixf(.86,1.06,sm(q,1.05,1.4))),47,d['P'],2.8)
        else:
            u=t-6; d=kn.pose(u); K=(d['P']+d['ankle'][0])/2; w=sm(u,.25,.7)*(1-.6*sm(u,2.8,3.6)); kp=kneept(d,0)
            for i in (0,1): h0=d['wrist'][i].copy(); hold(d,i,h0.lerp(kp+V3((-.0,.055*(1-2*i),.03))+d['Rp']@V3((.05,0,.03)),w)+d['Rp']@V3((.17,.05*(1-2*i),.02))*math.sin(math.pi*w),.7,.2); hshape(d,i,knee=w)
            ball.location=(0,0,-5); H.show(d,mood={'pain':sm(u,.1,.5)*(1-.6*sm(u,3,4)),'sad':.8*sm(u,3,4),'open':.3*sm(u,.1,.5)*(1-sm(u,3,4))}); p=d['P']; S.light(p+V3((0,0,.2)),(3,-3,1.8),k=190); S.shoot((X+3.6-.12*u,FY-3.6,.62),p+V3((.14,-.1,.10)),52,p+V3((.2,-.2,.1)),2.8)
    return f
def kneept(d,i):
    hip=d['P']+d['Rp']@V3((0,.09*(1-2*i),-.04)); a=d['ankle'][i]; m=(hip+a)/2; r=(a-hip); h=math.sqrt(max(0,.2025-r.length_squared/4)); u=d['knee'][i]-m; u-=r.normalized()*u.dot(r.normalized()); return m+u.normalized()*h
# ================================================================ 4 high jump
MATM=None
def crash(x,y,l,w,h,c=(.02,.05,.20)): 
    o=box('mat',(x,y,h/2),(l,w,h),mat('matfoam',c,.55)); b=o.modifiers.new('b','BEVEL'); b.width=.08; b.segments=4; return o
def dent_top(x,y,l,w,h):
    "foam mat whose top can be pressed in; returns press(x, y, depth, length, width)"
    o=crash(x,y,l,w,h); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me; o.location=o.location; import bmesh
    bm=bmesh.new(); bm.from_mesh(me); top=max(v.co.z for v in bm.verts); bmesh.ops.delete(bm,geom=[f for f in bm.faces if all(v.co.z>top-1e-4 for v in f.verts)],context='FACES_ONLY'); E=[v.co.copy() for v in bm.verts if v.co.z>top-1e-4]; bm.to_mesh(me); bm.free()
    x0,x1,y0,y1=min(e.x for e in E),max(e.x for e in E),min(e.y for e in E),max(e.y for e in E); nx,ny=61,101; G=np.array([(x0+(x1-x0)*i/(nx-1),y0+(y1-y0)*k/(ny-1),top) for k in range(ny) for i in range(nx)]); m2=bpy.data.meshes.new('foam'); m2.from_pydata(G.tolist(),[],[(k*nx+i,k*nx+i+1,(k+1)*nx+i+1,(k+1)*nx+i) for k in range(ny-1) for i in range(nx-1)]); m2.materials.append(me.materials[0]); m2.polygons.foreach_set('use_smooth',[True]*len(m2.polygons)); g_=bpy.data.objects.new('foamtop',m2); sc.collection.objects.link(g_); g_.matrix_world=o.matrix_world.copy(); W=np.array(o.matrix_world)
    S_=np.linalg.norm(W[:3,:3],axis=0); wx=G[:,0]*S_[0]+W[0,3]; wy=G[:,1]*S_[1]+W[1,3]; ed=np.minimum.reduce([wx-wx.min(),wx.max()-wx,wy-wy.min(),wy.max()-wy]); ed=np.clip(ed/.25,0,1); ed=ed*ed*(3-2*ed)
    def press(cx,cy,dep,sx,sy): Q=G.copy(); Q[:,2]-=dep*np.exp(-(((wx-cx)/sx)**2+((wy-cy)/sy)**2)/1.0)*ed/S_[2]; m2.vertices.foreach_set('co',Q.ravel()); m2.update()
    return press
def crossbar(x,y,z,l=4.,stand=True):
    b=tube('bar',[(x,y-l/2,z),(x,y,z-.012),(x,y+l/2,z)],.015,mat('bar',(.75,.75,.70),.35)); s2=mat('stripe',(.5,.03,.03),.35); st=[tube('st',[(x,y-l/2+a,z),(x,y-l/2+a+.3,z)],.0156,s2) for a in (.05,l/2-.15,l-.35)]
    if stand: [box('post',(x-.02,y+q*(l/2+.03),(z+.25)/2),(.06,.06,z+.25),STEEL) for q in (-1,1)]
    return [b]+st
class Curve:
    """J-shaped run-up. A runner who runs along +x is laid onto a line that starts straight at the bar and then bends to the left, ever tighter; path(se) = p1 with heading h1 (degrees).
    He leans into the bend as much as speed**2/radius asks for, so he passes the last steps leaning AWAY from the bar."""
    def __init__(s,se,p1,h1,kmax=.133,ramp=3.0,y=FY):
        s.y=y; s.se=se; L=rad(h1)/kmax+ramp/2; s.s0=se-L; s.k=lambda q:kmax*min(1,max(0,(q-s.s0)/ramp)); s.dx=.02; n=int(26/s.dx); x,yy,h=0.,0.,rad(h1); A=[(se,p1[0],p1[1],h)]; x,yy=p1
        for m in range(n): q=se-m*s.dx; x-=math.cos(h)*s.dx; yy-=math.sin(h)*s.dx; h-=s.k(q)*s.dx; A.append((q-s.dx,x,yy,h))
        s.A=A
    def at(s,q):
        if q>=s.se: a=s.A[0]; e=q-s.se; return V3((a[1]+math.cos(a[3])*e,a[2]+math.sin(a[3])*e,0)),a[3]
        u=min((s.se-q)/s.dx,len(s.A)-2); m=int(u); a,b=s.A[m],s.A[m+1]; w=u-m; return V3((mixf(a[1],b[1],w),mixf(a[2],b[2],w),0)),mixf(a[3],b[3],w)
    def lay(s,d,v):
        c,h=s.at(d['P'].x); L=math.atan(v*v*s.k(d['P'].x+.3)/9.81)*.9; Q=Matrix.Rotation(h,3,'Z')@Matrix.Rotation(-L,3,'X'); o0=V3((d['P'].x,s.y,0)); f=lambda p:c+Q@(p-o0); o=dict(d); o['P']=f(d['P'])
        for k in ('Rp','Rc'): o[k]=Q@d[k]
        o['Rh']=Matrix.Rotation(h,3,'Z')@Matrix.Rotation(-L*.35,3,'X')@d['Rh']
        for k in ('knee','wrist','elbow'): o[k]=[f(p) for p in d[k]]
        an=[]; fy=[]
        for a,y0 in zip(d['ankle'],d.get('fyaw',(0,0))): c2,h2=s.at(a.x); an.append(c2+Matrix.Rotation(h2,3,'Z')@V3((0,a.y-s.y+math.sin(L)*max(0,a.z-.2),a.z))); fy.append(y0+h2)
        o['ankle']=an; o['fyaw']=fy; return o
@scene(13)
def s04():
    S=Stadium(x=(-52,110)); H=hero(); X=50.; Z=2.08; bar=crossbar(X,FY,Z)
    AX,AY,H0=X-1.02,FY-1.45,48.                                # where the left foot takes off, and the direction of the run there (48 deg from square = 42 deg to the bar)
    ap=run(0,.1,lambda t:5.6+1.0*sm(t,0,1.2),1.72,.72,5,FY); ev=[e for e in ap.ev[0] if e[0]>1.55][0]; cv=Curve(ev[2]+.14,(AX,AY),H0); TD=-.17; se=ev[2]+.14; px,py=AX,AY
    def rn(q):
        u=ev[0]+q-TD; d=cv.lay(ap.pose(u),ap.speed(u)); c=math.cos(2*math.pi*(ap.at(ap.F,u)-.70)); arm(d,0,-34-38*c,44-12*c,20); arm(d,1,-14+46*c,82+14*c,14); return d
    st=Act([(0,dict(chest=(4,0),head=(14,0),sL=(6,20,10),sR=(6,20,10))),(1.2,dict(head=(-6,0),chest=(-2,0))),(2.2,dict(head=(-3,0),chest=(4,0))),(3,dict(chest=(12,0),P=(.05,0,.88)))],at=(X-13,FY-5))
    # the last contact: left foot far in front, body leaning back and away from the bar, both arms behind; then everything swings up
    to=Act([(TD,dict(P=(-.585,.20,.80),pel=(-12,-13),chest=(-14,-15),head=(-4,-10),aL=(0,.03,.075),aR=(-.72,-.10,.40),pR=75,sL=(-42,38,16),sR=(-46,38,16))),
            (-.11,dict(P=(-.26,.16,.880),pel=(-9,-9),chest=(-10,-10),aL=(0,.03,.075),aR=(-.34,-.12,.50),pR=62,sL=(-6,60,14),sR=(-6,60,14))),
            (-.055,dict(P=(-.03,.11,1.000),pel=(-6,-5),chest=(-7,-6),aL=g(0,.03,12),aR=(.10,-.11,.60),pR=30,pL=12,sL=(66,78,14),sR=(66,78,14))),
            (0,dict(P=(.12,.06,1.105),pel=(-5,-2),chest=(-9,-2),head=(-4,-14),aL=g(0,.03,56),aR=(.40,-.10,.76),pR=8,pL=56,sL=(122,58,14),sR=(126,50,14))),(.06,dict(aL=g(0,.03,64),pL=64,chest=(-18,-1),pel=(-10,-1),sL=(144,50,14),sR=(154,36,14)))],at=(AX,AY),face=H0)
    p0=to.pose(0)['P']; z0=p0.z; vz=4.78; T1=.98; v2=2.55; vx,vy=v2*math.cos(rad(H0+4))/math.cos(rad(H0+4))*.80,2.3
    # in the air (after M. Barshim and H. Kerr): he turns to the LEFT until his back is over the bar, arms come down beside the hips, head and shoulders drop behind the bar, hips stay highest; then the knees come to the chest
    fl=Act([(-.055,dict(air=1,yaw=H0,pel=(-4,-5),chest=(-5,-6),head=(-4,-12),fL=(-.09,.09,-.90),fR=(.22,-.09,-.46),sL=(66,78,14),sR=(66,78,14))),(0,dict(pel=(-5,-2),chest=(-9,-2),head=(-6,-14),fL=(-.10,.09,-.926),fR=(.31,-.09,-.40),sL=(122,58,14),sR=(126,50,14))),
            (.06,dict(yaw=H0+14,pel=(-10,-1),chest=(-20,-1),head=(-18,-20),fL=(-.11,.09,-.925),sL=(144,50,14),sR=(154,36,14))),
            (.12,dict(yaw=H0+36,pel=(-20,0),chest=(-41,0),head=(-44,-26),fL=(-.15,.10,-.919),fR=(.41,-.11,-.44),sL=(138,50,16),sR=(156,30,14))),
            (.25,dict(yaw=H0+82,pel=(-34,0),chest=(-62,0),head=(-86,-16),fL=(-.32,.11,-.872),fR=(.32,-.13,-.56),sL=(84,56,20),sR=(128,36,18))),
            (.34,dict(yaw=H0+108,pel=(-56,0),chest=(-92,0),head=(-124,-6),fL=(-.40,.14,-.76),fR=(-.10,-.15,-.66),sL=(20,84,34),sR=(64,30,34),spread=.12)),
            (.43,dict(yaw=172,pel=(-82,0),chest=(-126,0),head=(-156,0),fL=(-.54,.17,-.50),fR=(-.48,-.17,-.54),sL=(-12,100,42),sR=(4,14,58),spread=.25)),
            (.52,dict(yaw=178,pel=(-103,0),chest=(-152,0),head=(-178,0),fL=(-.55,.17,-.38),fR=(-.54,-.17,-.40),sL=(-22,104,44),sR=(-12,8,66),spread=.28)),
            (.58,dict(pel=(-114,0),chest=(-154,0),head=(-172,0),fL=(-.50,.17,-.34),fR=(-.49,-.17,-.35),sL=(-18,98,44),sR=(-10,10,66),spread=.25)),
            (.69,dict(pel=(-124,0),chest=(-134,0),head=(-124,0),fL=(.00,.15,-.76),fR=(.02,-.15,-.75),sL=(4,68,44),sR=(2,22,54),spread=.1)),
            (.82,dict(pel=(-126,0),chest=(-112,0),head=(-86,0),fL=(.44,.13,-.71),fR=(.46,-.13,-.69),sL=(22,44,40),sR=(18,26,44),spread=0)),
            (.98,dict(yaw=180,pel=(-116,0),chest=(-94,0),head=(-62,0),fL=(.66,.12,-.44),fR=(.70,-.12,-.36),sL=(34,34,40),sR=(32,24,42))),(1.10,dict(pel=(-108,0),chest=(-86,0),head=(-52,0),fL=(.72,.12,-.26),fR=(.74,-.12,-.18),sL=(30,28,52),sR=(28,20,54))),(1.30,dict(pel=(-104,0),chest=(-84,0),head=(-54,0),fL=(.62,.13,-.40),fR=(.66,-.13,-.32),sL=(26,24,60),sR=(24,18,62)))])
    LY=FY+1.0
    si=Act([(0,dict(P=(0,0,.745),pel=(-76,0),chest=(-72,0),head=(-66,0),aL=(.62,.16,1.02),aR=(.50,-.16,.98),pL=-60,pR=-50,sL=(8,14,58),sR=(8,14,58))),(.30,dict(P=(0,0,.735),pel=(-71,0),chest=(-65,0),head=(-61,0),aL=(.71,.16,.775),aR=(.59,-.16,.775),pL=-50,pR=-42,sL=(-6,12,56),sR=(-6,12,56))),(1.0,dict(chest=(-58,0),head=(-40,0),pL=-42,pR=-34,sL=(-7,12,55),sR=(-7,12,55))),(2.0,dict(P=(0,0,.74),pel=(-18,0),chest=(8,0),head=(-4,0),aL=(.60,.20,.80),aR=(.52,-.20,.80),pL=-6,pR=-6,sL=(40,30,18),sR=(40,30,18),spread=.2)),(2.7,dict(chest=(16,0),head=(24,0),sR=(70,110,18),sL=(50,20,18))),(3.2,dict(chest=(4,0),head=(-10,0),sR=(95,95,22))),(4,{})],at=(X+1.5,LY),face=-125)
    HJ=flight(lambda q:turn(fl.pose(q),(0,0,0),0,(p0.x+vx*min(q,T1),p0.y+vy*min(q,T1),max(z0+vz*q-4.9*q*q,.88)-.90)),0,T1,2.31); a0,v0=HJ.a,HJ.v
    # one path for the centre of mass from the run-up to the mat: run -> cubic through the last contact -> parabola -> soft, damped foam. No stop at the plant, none at take-off, no hovering above the mat
    hd=V3((math.cos(rad(H0)),math.sin(rad(H0)),0)); nl=V3((-hd.y,hd.x,0))
    for _ in range(3): e=com(to.pose(TD))-com(rn(TD)); se-=e.dot(hd); px+=nl.x*e.dot(nl); py+=nl.y*e.dot(nl); cv.__init__(se,(px,py),H0)
    c1=com(rn(TD)); v1=(com(rn(TD+.01))-com(rn(TD-.03)))/.04; v1.z=.7
    dl=turn(fl.pose(.98),(0,0,0),0); up=((dl['Rp']@V3((0,0,1))).lerp(dl['Rc']@V3((0,0,1)),.5)).normalized(); hc=com(dl).z-min(dl['P'].z,(dl['P']+up*TORSO).z,shoulder(dl,0).z)+.10; zc=.70+hc; tc=(v0.z+math.sqrt(v0.z**2-2*9.81*(zc-a0.z)))/9.81; vc=v0.z-9.81*tc
    def path(q):
        if q<TD: return com(rn(q))
        if q<0: T=-TD; u=(q-TD)/T; return c1*(2*u**3-3*u*u+1)+v1*T*(u**3-2*u*u+u)+a0*(3*u*u-2*u**3)+v0*T*(u**3-u*u)
        if q<tc: return a0+v0*q-V3((0,0,4.905*q*q))
        e=q-tc; w,zt=13.,.8; wd=w*math.sqrt(1-zt*zt); x0,x1=.12,vc; z=zc-.12+math.exp(-zt*w*e)*(x0*math.cos(wd*e)+(x1+zt*w*x0)/wd*math.sin(wd*e)); g_=.10*(1-math.exp(-e/.10)); return V3((a0.x+v0.x*(tc+g_),a0.y+v0.y*(tc+g_),z))
    def put(d,c,fix=(0,0)):
        "move the body so that its centre of mass is at c; a fixed foot stays on the ground"
        for _ in range(5 if any(fix) else 1):
            m=c-com(d); o=dict(d); o['P']=d['P']+m
            for k in ('knee','wrist','elbow'): o[k]=[p+m for p in d[k]]
            o['ankle']=[p+m*(1-w) for p,w in zip(d['ankle'],fix)]; d=o
        for i in (0,1):
            h=d['P']+d['Rp']@V3((0,.09*(1-2*i),-.04)); r=d['ankle'][i]-h
            if r.length>.892: d['ankle'][i]=h+r*(.892/r.length)
        return d
    def jump(q):
        c=path(q)
        if q<TD-.07: return rn(q)
        if q<TD+.005: return put(mix(rn(q),to.pose(q),sm(q,TD-.07,TD+.005)),c,(1,1-sm(q,TD-.05,TD)))
        if q>=.035: return put(fl.pose(q),c)
        A=put(to.pose(q),c,(1,0)); return A if q<-.035 else put(mix(A,put(fl.pose(q),c),sm(q,-.035,.035)),c,(1-sm(q,0,.035),0))
    # the foam gives way under him: the top of the mat is a fine grid that is pressed in
    foam=dent_top(X+1.75,FY,3.0,5.,.70)
    def press(c,depth,sx=.50,sy=.42): foam(c.x,c.y,max(0,depth),sx,sy)
    def f(t):
        k=cut(t,0,3,4.2,9); S.cheer(t,(.05,.2,.4,1)[k]); q=(t-5)/3.2; w=(math.sin((q-.6)*38)*math.exp(-(q-.6)*4)*.012 if k==2 and q>.6 else 0)
        for b in bar: b.location.z=w
        if k==0: d=st.pose(t); H.show(d,look=(0,.18*sm(t,1.0,1.3)),mood={'blink':sm(t,1.75,1.85)-sm(t,1.95,2.1),'open':.15}); h=head(d); S.light(h,(2.2,-2.6,1.2),k=140,r=380); S.shoot(h+V3((2.6-.25*t,-1.0,-.05)),h+V3((0,0,-.04)),95,h,2.8)
        elif k==1: u=t-3; d=rn(-.25-(1.2-u)); H.show(d,look=(-.25,.1),mood={'open':.25}); p=d['P']; S.light((p.x,p.y,1.3)); S.shoot((X-6.6+.5*u,FY-9.2,2.3),p.lerp(V3((X-1.2,FY-1.2,1.2)),.30-.12*sm(u,.3,1.2)),36+30*sm(u,.2,1.2),p,2.8)
        elif k==2:
            d=jump(q); c_=path(q); press(c_,.70-(c_.z-hc) if q>tc-.02 else 0); H.show(d,mood={'pain':.5,'open':.2}); S.light((X,FY,1.9),(-2.4,-3.8,2.0)); a=sm(q,-.25,.25); S.shoot((X-4.5+.5*sm(q,0,1.2),FY-5.6,1.25),(X-.75+1.15*a,FY-.95+1.05*a,1.12+.63*a),37+13*a,d['P'],2.8)
        else: u=t-9; d=si.pose(u); hshape(d,1,grip=.95*sm(u,1.9,2.6)); press(d['P'],.02,.24,.24); w=sm(u,2.6,3.1); H.show(d,mood={'open':.6*(1-sm(u,1.8,2.4)),'blink':sm(u,.3,.5)-sm(u,1.4,1.7)+.5*w,'joy':.95*sm(u,1.8,2.6),'shout':.45*w}); h=head(d); S.light(h,(-1.6,-3,1.6),(2.6,2.6,2)); S.shoot((X+.25,LY-3.3,1.45),(X+1.42,LY-.15,1.12),50,h,2.8)
    return f
# ================================================================ 5 400 m
@scene(12)
def s05():
    S=Stadium(x=(-52,118)); H=hero(); Rv=[(rival(i),yy) for i,yy in ((0,1.22),(3,2.44),(1,-1.22))]; quad('fin',99.95,100.05,-4.88,4.88,.005,FIN)
    A=[run(20,.1,8.6,1.98,.86,5)]+[run(18.6-.7*i,.35*i,8.45,1.98,.86,5,yy) for i,(_,yy) in enumerate(Rv)]; B=[run(66,.1,7.1,1.78,.72,5)]+[run(63.6-.8*i,.35*i,7.2,1.8,.74,5,yy) for i,(_,yy) in enumerate(Rv)]; v=lambda t:6.6-5.0*sm(t,.3,1.7); Cc=[run(98.0,.1,v,lambda t:1.7-.6*sm(t,.3,1.7),lambda t:.65-.6*sm(t,.2,1.5),9)]+[run(95.4-.8*i,.35*i,lambda t:6.4-4.4*sm(t,.8,3.4),lambda t:1.72-.7*sm(t,.8,3.4),lambda t:.6-.5*sm(t,.8,3.4),9,yy) for i,yy in enumerate((1.22,2.44,3.66))]
    c0=Cc[0]; c0.ev[1]=[e for e in c0.ev[1] if e[0]<1.5]+[(1.56,9,105.50),(10,11,106)]; c0.ev[0]=[(e[0],min(e[1],1.60),e[2]) for e in c0.ev[0] if e[0]<1.5]+[(1.88,9,105.54),(10,11,106)]
    x1=c0.at(c0.X,1.55); fa=Act([(1.40,dict(P=(105.18,0,.93),pel=(12,0),chest=(22,0),head=(16,0),sL=(20,60,14),sR=(20,60,14))),(1.62,dict(P=(105.52,0,.90),pel=(20,0),chest=(38,0),head=(30,0),sL=(34,40,16),sR=(10,50,16))),(1.90,dict(P=(105.76,0,.83),pel=(27,0),chest=(50,0),head=(40,0),sL=(40,30,16),sR=(34,34,16))),(2.10,dict(P=(105.90,0,.69),pel=(33,0),chest=(56,0),head=(46,0),sL=(46,20,16),sR=(46,20,16))),(2.28,dict(P=(105.99,0,.545),pel=(44,0),chest=(63,0),head=(50,0),sL=(42,10,14),sR=(42,10,14))),
            (2.55,dict(P=(106.02,0,.50),pel=(66,0),chest=(78,0),head=(66,0),sL=(74,3,9),sR=(74,3,9))),(2.8,dict(P=(106.02,0,.495),pel=(72,0),chest=(81,0),head=(78,0),sL=(80,2,8),sR=(80,2,8))),(3.2,dict(chest=(84,0),head=(86,0))),(3.6,dict(chest=(79,0),head=(68,0))),(4.0,dict(chest=(83,0),head=(80,0)))])
    LP=track([(1.88,(0,)),(2.0,(16,)),(2.28,(82,)),(2.5,(94,)),(4,(94,))])
    def f(t):
        k=cut(t,0,4,8); S.cheer(t,(.9,.9,.2)[k])
        D=[q.pose(t-(0,4,8)[k]) for q in (A,B,Cc)[k]]; [R.show(d) for (R,_),d in zip(Rv,D[1:])]; d=D[0]; u=t-(0,4,8)[k]; x=d['P'].x
        if k==0: H.show(d,mood={'open':.35,'pain':.2}); S.light((x,0,1.3)); S.shoot((x-2.4+1.9*u,-5.2,.75),(x+.2,.2,1.05),36,(x,0,1.2),2.8)
        elif k==1: d=lean(d,-3-3*u/4); H.show(d,mood={'pain':.6+.4*u/4,'open':.35+.2*math.sin(u*9)}); h=head(d); S.light(h,(4,-2.4,1.6),k=260); S.shoot((x+8.0-.5*u,-1.1,1.35),h+V3((0,.06,-.13)),165,h,3.2)
        else:
            if u>1.4:
                e=fa.pose(u); m=mix(d,e,sm(u,1.4,1.9))
                for i,(td,bx) in enumerate(((1.88,105.54),(1.56,105.50))):
                    if u>=td: stand(m,i,bx,.10-.20*i if 0 else d['ankle'][i].y,0,max(float(LP(u)[0]),d['pitch'][i]*(1-sm(u,td,td+.3))))
                    else: m['ankle'][i],m['knee'][i],m['pitch'][i]=d['ankle'][i],d['knee'][i],d['pitch'][i]
                d=m
            g_=sm(u,2.25,2.6)                                    # hands flat on the track, not in it
            if g_>0:
                for i in (0,1): w_=d['wrist'][i]; palm(d,i,(w_.x+.07,w_.y+.03*(1-2*i),0),(1,.25*(1-2*i),-.09),(-.09,0,-1),g_,.017,.6,-.1,.085); hshape(d,i,blade=.8*g_)
            b=.5+.5*math.sin(u*7); H.show(d,mood={'pain':.9,'open':.3+.35*b}); p=d['P']; S.light(p+V3((.3,0,.2)),(3,-3,2)); S.shoot((x1+4.1-.12*u,-2.7,.50),(max(p.x+.25,x1-1.6),0,mixf(1.0,.50,sm(u,1.7,2.6))),44,head(d),2.8)
    return f
# ================================================================ 6 hurdles
def hurdle(x,y,tilt=0,m=[]):
    if not m: m+=[mat('hbar',(.75,.75,.72),.5),mat('hleg',(.05,.05,.06),.4,.5),mat('hstripe',(.02,.05,.25),.5)]
    e=bpy.data.objects.new('hurdle',None); sc.collection.objects.link(e); P=[box('h',(0,0,1.032),(.022,1.18,.07),m[0]),*[box('h',(-.001,q*.35,1.032),(.024,.2,.071),m[2]) for q in (-1,0,1)]]
    for q in (-1,1): P+=[box('h',(0,q*.56,.52),(.03,.03,1.0),m[1]),box('h',(-.33,q*.56,.02),(.68,.05,.035),m[1])]
    for o in P: o.parent=e
    e.location=(x,y,0); return e
class Hurdler(Runner):
    """Three steps between hurdles, right foot takes off, left foot lands. Steps as in a real race: take-off 2.2 m before the hurdle, landing 1.45 m behind it, then 1.55, 2.1 and 1.89 m.
    HX = hurdle positions. In the air the centre of mass follows one parabola with g = 9.81."""
    def __init__(s,x0,v,HX,T,y=0):
        super().__init__(x0,0,lambda t:v,lambda t:v/4.57,lambda t:.95,T,y); s.v=v; s.x0=x0; s.HX=HX; at=lambda x:(x-x0)/v; ev=[[],[]]; K=[]; h0=HX[0]-9.14*6
        for k in range(18):
            h=h0+9.14*k; n=k*2
            for foot,x,a,b,ph in ((1,-2.17,-.36,.42,n+.5),(0,1.50,-.03,.64,n+1),(1,3.00,-.32,.52,n+1.5),(0,5.10,-.36,.52,n+2)): ev[foot].append((at(h+x+a),at(h+x+b),h+x+(.10 if x==1.5 else -.05))); K.append((at(h+x+a),ph))
        s.ev=[sorted(e) for e in ev]; N=len(s.F); s.F=list(np.interp([s.T0+i/s.HZ for i in range(N)],*zip(*sorted(K))))
        s.fl=[(at(h-1.75),at(h+1.47),flight(s.shape,at(h-1.75),at(h+1.47))) for h in HX if h+3>x0 and h-3<x0+v*T]
    def beta(s,t): return .21
    AIR=Act([(-2.8,dict(P=(0,0,.97),pel=(8,0),chest=(14,0),head=(2,0),sR=(60,60,12),sL=(-30,80,14))),(-2.15,dict(P=(0,0,.985),pel=(12,0),chest=(22,0),head=(2,0),sR=(90,50,8),sL=(-24,80,16))),(-1.75,dict(P=(0,0,1.085),pel=(16,0),chest=(32,0),sR=(112,34,4))),(-1.45,dict(P=(0,0,1.125),pel=(22,0),chest=(42,0),head=(6,0),sR=(126,20,3),sL=(-16,82,18))),
     (-1.0,dict(P=(0,0,1.145),pel=(30,0),chest=(53,0),sR=(134,10,2),sL=(-8,84,18))),(-.72,dict(P=(0,0,1.14),pel=(33,0),chest=(58,0),head=(8,0),sR=(132,10,3))),(-.25,dict(P=(0,0,1.18),pel=(33,0),chest=(58,0),sR=(120,16,8),sL=(0,86,18))),(.35,dict(P=(0,0,1.18),pel=(29,0),chest=(51,0),sR=(70,46,26),sL=(34,84,14))),(.90,dict(P=(0,0,1.15),pel=(21,0),chest=(38,0),head=(5,0),sR=(16,78,26),sL=(66,76,10))),(1.45,dict(P=(0,0,1.105),pel=(15,0),chest=(27,0),head=(3,0),sR=(-24,86,16),sL=(74,78,10))),(2.5,dict(P=(0,0,.985),pel=(9,0),chest=(14,0)))])
    # legs seen from the hip joint, by distance of the hips from the bar. Lead leg: up nearly straight, over the bar, straight down. Trail leg: stays low behind, then the knee comes round the side with the shin flat
    LA=staticmethod(track([(-2.4,(-.10,.0,-.62)),(-1.9,(.24,0,-.60)),(-1.6,(.46,0,-.40)),(-1.35,(.69,0,-.14)),(-1.0,(.872,0,.09)),(-.72,(.882,0,.10)),(-.25,(.884,0,-.07)),(.10,(.80,0,-.38)),(.50,(.58,0,-.67)),(.95,(.31,0,-.833)),(1.4,(.08,0,-.886))]))
    RA=staticmethod(track([(-1.75,(-.56,0,-.66)),(-1.35,(-.65,-.02,-.61)),(-1.0,(-.70,-.08,-.50)),(-.72,(-.65,-.18,-.28)),(-.40,(-.52,-.28,-.05)),(-.05,(-.41,-.33,-.02)),(.35,(-.25,-.34,.01)),(.62,(-.02,-.30,-.01)),(.95,(.24,-.17,-.10)),(1.4,(.38,-.07,-.34)),(2.5,(.40,0,-.5))]))
    RK=staticmethod(track([(-1.75,(-.17,-.02,-.41)),(-1.35,(-.27,-.10,-.35)),(-1.0,(-.28,-.17,-.33)),(-.72,(-.22,-.34,-.18)),(-.40,(-.11,-.42,-.08)),(-.05,(.02,-.45,.02)),(.35,(.20,-.39,.09)),(.62,(.33,-.28,.11)),(.95,(.42,-.13,.10)),(1.4,(.44,-.05,.05)),(2.5,(.36,0,-.2))]))
    def near(s,x): return min((x-h for h in s.HX),key=abs)
    REAL=None
    def real_air(s,e,dx):
        "trunk, head, arms and legs of a real clearance (3D recordings); the way of the hips stays ours"
        import mocap
        if Hurdler.REAL is None: Hurdler.REAL=mocap.Hurdle()
        o=s.REAL.at(float(np.interp(dx,(-3.2,-1.75,-.14,1.47,2.9),(-1.9,-1,0,1,1.9)))); e['Rp'],e['Rc'],e['Rh']=o['Rp'],o['Rc'],o['Rh']; e['meas']=[1,1]
        for i,k in enumerate('LR'): sh=shoulder(e,i); el=sh+o['ua'+k]*act.UPARM; wr=el+o['fa'+k]*act.FOREARM; e['wrist'][i]=wr; m=(sh+wr)/2; e['elbow'][i]=m+(el-m).normalized()*.6
        return o
    def shape(s,t):
        d=Runner.pose(s,t); x=d['P'].x; dx=s.near(x); w=sm(dx,-2.8,-1.65)*(1-sm(dx,1.5,3.2))
        if w<=0: return d
        e=turn(s.AIR.pose(dx),(0,0,0),0,(x,s.y,0)); o=s.real_air(e,dx); m=mix(d,e,w); m['plant']=d['plant']; m['foot']=[None,None]
        for i,A,wl in ((0,s.LA,sm(dx,-2.4,-1.6)*(1-sm(dx,1.42,1.70))),(1,s.RA,sm(dx,-1.75,-1.05)*(1-sm(dx,1.4,2.5)))):
            hp=m['P']+m['Rp']@V3((0,.09*(1-2*i),-.04)); hq=d['P']+d['Rp']@V3((0,.09*(1-2*i),-.04)); p=d['pitch'][i]; pl=d['plant'][i]
            if pl is not None:
                a=d['ankle'][i].copy()
                while (a-hp).length>.89 and p<72: p+=1; a=V3((pl,a.y,.017+.018*sm(p,15,55)))+foot_off(p)      # up on the toes
                m['ankle'][i]=a; m['pitch'][i]=p; m['knee'][i]=d['knee'][i].copy(); continue
            th,sh_=o['th'+'LR'[i]],o['sh'+'LR'[i]]; an=hp+(d['ankle'][i]-hq).lerp(th*THIGH+sh_*SHIN,wl); r=an-hp
            if r.length>.893: an=hp+r*(.893/r.length)
            fw=V3((-r.z,0,r.x)); kn=hp+r/2+fw.normalized()*.8+V3((0,.03*(1-2*i),0))
            kr=th*THIGH-r*(r.dot(th*THIGH)/r.length_squared); kr=kr+fw.normalized()*max(0,.05-kr.length); kn=kn.lerp(hp+r/2+kr.normalized()*.8,wl)
            m['ankle'][i]=an; m['knee'][i]=kn; m['pitch'][i]=p; k=bend2(hp,an,kn,THIGH,SHIN); sh=(an-k).normalized(); out=o['to'+'LR'[i]]
            m['foot'][i]=(tuple(out),tuple(-sh),sm(dx,-2.7,-1.1)*(1-sm(dx,.7,1.4)) if i==0 else sm(dx,-1.75,-.5)*(1-sm(dx,1.0,2.4)))
        return m
    def pose(s,t):
        for a,b,f in s.fl:
            if a<t<b: return f(t)
            t0=a-.096                                    # the push-off: from the running height smoothly onto the parabola, over the planted foot
            if t0<t<=a:
                if not hasattr(f,'c0'): f.c0=com(s.shape(t0)); f.v0=(f.c0-com(s.shape(t0-.004)))/.004
                q=(t-t0)/(a-t0); H=a-t0; c=f.c0*(2*q**3-3*q*q+1)+f.v0*H*(q**3-2*q*q+q)+f.a*(3*q*q-2*q**3)+f.v*H*(q**3-q*q); d=s.shape(t); m=com(d); return put(d,V3((m.x,m.y,c.z)),(0,1))
            if b<=t<b+.10:                               # the landing leg catches him
                if not hasattr(f,'c1'): f.c1=com(s.shape(b+.10)); f.v1=(com(s.shape(b+.104))-f.c1)/.004; f.b=com(s.shape(b))
                q=(t-b)/.10; H=.10; vz=f.v.z-9.81*(b-a); z=f.b.z*(2*q**3-3*q*q+1)+vz*H*(q**3-2*q*q+q)+f.c1.z*(3*q*q-2*q**3)+f.v1.z*H*(q**3-q*q); d=s.shape(t); m=com(d); return put(d,V3((m.x,m.y,z)),(1,0) if d['plant'][0] is not None else (0,0))
        return s.shape(t)
class Stumbler(Hurdler):
    "clips hurdle number hit with the trailing foot, lands pitched forward and saves himself with short, braking steps"
    ST=[(0,0,.09),(1,.18,.30),(0,.37,.50),(1,.57,.71),(0,.79,.95),(1,1.04,1.23),(0,1.33,1.6),(1,1.70,1.95),(0,2.0,2.2)]      # foot, lands, leaves; seconds after the landing
    def __init__(s,x0,v,HX,T,y,hit):
        super().__init__(x0,v,HX[:hit+1],T,y); s.xh=HX[hit]; s.tl=tl=(s.xh+1.47-x0)/v; f0=s.at(s.F,tl); sp=lambda t:max(1.6,v-4.3*max(0,t-tl)); x=None; K=[(tl,f0)]
        for i in range(len(s.X)):
            t=s.T0+i/s.HZ
            if t>tl: x=(s.X[i-1] if x is None else x)+sp(t)/s.HZ; s.X[i]=x
        s.ev=[[e for e in E if e[0]<tl-.02] for E in s.ev]
        for n,(f,a,b) in enumerate(s.ST): s.ev[f].append((tl+a,tl+b,s.xh+1.60 if n==0 else s.at(s.X,tl+(a+b)/2)+(.10 if n<6 else .08))); K.append((tl+a+1e-4*(n==0),f0+.5*n))
        s.F=[f if s.T0+i/s.HZ<=tl else float(np.interp(s.T0+i/s.HZ,*zip(*K))) for i,f in enumerate(s.F)]; b=s.tl; a=(s.xh-1.75-x0)/v; s.fl=[q for q in s.fl if q[0]<a-.1]+[(a,b,flight(s.shape,a,b))]
    HH=staticmethod(track([(-.2,(0,)),(0,(0,)),(.20,(-.06,)),(.5,(-.08,)),(.9,(-.065,)),(1.3,(-.02,)),(2,(0,))])); LE=staticmethod(track([(-.17,(0,)),(0,(9,)),(.24,(24,)),(.5,(25,)),(.8,(17,)),(1.2,(8,)),(1.8,(6,))]))
    AL=staticmethod(track([(-.2,(60,70,12)),(0,(84,46,30)),(.22,(100,20,56)),(.45,(-10,40,60)),(.72,(88,30,48)),(1.0,(-20,60,26)),(1.3,(30,70,14)),(2,(20,80,12))])); AR=staticmethod(track([(-.2,(20,76,26)),(0,(-10,50,40)),(.22,(-40,30,56)),(.45,(95,20,50)),(.72,(-30,40,48)),(1.0,(60,60,22)),(1.3,(10,70,14)),(2,(20,80,12))]))
    def height(s,t): return Runner.height(s,t)+(float(s.HH(t-s.tl)[0]) if hasattr(s,'tl') else 0)
    def shape(s,t):
        d=Hurdler.shape(s,t); u=t-s.tl if hasattr(s,'tl') else -9; dx=d['P'].x-s.HX[-1]; k=sm(dx,-.40,.05)*(1-sm(dx,.55,1.15)) if u<0 else 0
        if k>0: d['ankle'][1]=d['ankle'][1]-V3((0,0,.10*k)); d['knee'][1]=d['knee'][1]-V3((0,0,.10*k))
        if u<-.17: return d
        d=lean(d,float(s.LE(u)[0])); f=dict(d,wrist=[*d['wrist']],elbow=[*d['elbow']]); [arm(f,i,*map(float,A(u)),.2) for i,A in ((0,s.AL),(1,s.AR))]; m=mix(d,f,sm(u,-.14,.10)); m['plant']=d['plant']; m['foot']=d.get('foot')
        for i in (0,1):                              # the feet stay where they are; only the heel comes up
            hp=m['P']+m['Rp']@V3((0,.09*(1-2*i),-.04)); a=m['ankle'][i]; p=m['pitch'][i]; pl=m['plant'][i]
            if pl is not None:
                while (a-hp).length>.89 and p<80: p+=1; a=V3((pl,a.y,.017+.018*sm(p,15,55)))+foot_off(p)
            elif (a-hp).length>.893: a=hp+(a-hp)*(.893/(a-hp).length)
            m['ankle'][i]=a; m['pitch'][i]=p
        return m
@scene(12)
def s06():
    S=Stadium(x=(-52,118)); H=hero(); Rv=[(rival(i),yy) for i,yy in ((0,1.22),(2,-1.22),(4,2.44))]; HX=[13.72+9.14*i for i in range(10)]; BARS[:]=HX; hs={(i,yy):hurdle(x,yy) for i,x in enumerate(HX) for yy in (0,1.22,-1.22,2.44)}
    V=8.0; lane=lambda x0,yy,v=V:Hurdler(x0,v,HX,8,yy)
    A=[lane(18,0)]+[lane(18.2-.5*i,yy,7.94-.05*i) for i,(_,yy) in enumerate(Rv)]; B=[Stumbler(60.5,V,HX,8,0,6)]+[lane((61.0,65.5,60.0)[i],yy,8.0) for i,(_,yy) in enumerate(Rv)]; hit=6; xh=HX[hit]
    be=Act([(0,dict(P=(0,0,.86),pel=(18,0),chest=(40,0),head=(28,0),aL=g(.05,.17),aR=g(.05,-.17))),(1,dict(P=(-.10,0,.80),pel=(36,0),chest=(62,0),head=(58,0))),(1.9,dict(chest=(57,0))),(2.6,dict(chest=(62,0),head=(50,0))),(3.4,dict(head=(20,10))),(4,{})],at=(104,0),face=-35); tH=None
    def f(t):
        k=cut(t,0,5,8); S.cheer(t,(.9,.6,.2)[k])
        if k<2:
            u=t-(0,5)[k]; L=(A,B)[k]; q=u if k==0 else u*.8; D=[r.pose(q) for r in L]
            x=D[0]['P'].x; tl=0
            d=D[0]
            if k==1 and q>(xh+.27-60.5)/V: z=(q-(xh+.27-60.5)/V)/.45; tl=90*min(1,.35*z+.65*z*z)      # the foot knocks the bar over
            hs[(hit,0)].rotation_euler.y=rad(tl); [R.show(e) for (R,_),e in zip(Rv,D[1:])]; H.show(d,mood={'open':.3,'pain':0} if tl==0 else {'pain':.9,'open':.6}); p=d['P']
            S.light((p.x,0,1.3))
            if k==0: S.shoot((x+3.0-.25*u,-5.4,1.0),(x+.35,.2,1.12),38,(x,0,1.3),2.8)
            else: S.shoot((xh+4.6+.5*u,-4.2,.60),(max(p.x,xh-2.2)+.2,0,.98),46,p,2.8)
        else: u=t-8; d=be.pose(u); [hold(d,i,kneept(d,i)+V3((0,0,.06))+d['Rp']@V3((.03,0,.02)),.8,.1) for i in (0,1)]; [hshape(d,i,knee=1) for i in (0,1)]; [R.show(turn(r.pose(0),(0,0,0),0,(-60,0,0))) for (R,_),r in zip(Rv,B[1:])]; H.show(d,mood={'sad':1,'blink':1-sm(u,2.6,2.8),'open':.15}); h=head(d); S.light(h,(1.8,-3.2,1.0),k=150,r=420); S.shoot((106.2-.1*u,-2.6,.68),h+V3((-.12,.05,-.05)),58,h,2.8)
    return f
# ================================================================ 7 discus
@scene(13)
def s07():
    S=Stadium(x=(-52,110)); H=hero(); O=Athlete('Official',kit=(.02,.02,.025),trim=(.12,.12,.12),tone=(.85,.76,.70),detail=1,dense=.3,fuzz=False,tape=False,moods=False,**OFFICIAL); X=40.; quad('pad',X-1.6,X+1.6,FY-1.6,FY+1.6,.002,bpy.data.materials['concrete']); tube('ring',[(X+1.25*math.cos(a/16*math.pi),FY+1.25*math.sin(a/16*math.pi),.01) for a in range(33)],.012,WHITE)
    disc=mesh('discus',[(r*math.cos(a*math.pi/16),r*math.sin(a*math.pi/16),z) for r,z in ((.001,.022),(.05,.021),(.105,.007),(.105,-.007),(.05,-.021),(.001,-.022)) for a in range(32)],[(j*32+a,j*32+(a+1)%32,j*32+32+(a+1)%32,j*32+32+a) for j in range(5) for a in range(32)],mat('disc',(.35,.30,.22),.35,.3))
    fl={c:(tube('fp',[(0,0,0),(0,0,.1)],.008,WHITE),mesh('flag',[(0,0,0)]*40,[(j*8+i,j*8+i+1,j*8+i+9,j*8+i+8) for j in range(4) for i in range(7)],mat('flag'+c,col,.8))) for c,col in (('red',(.5,.015,.01)),('white',(.8,.8,.8)))}
    of=Act([(0,dict(sR=(20,20,8))),(.7,dict(sR=(172,4,8),chest=(-2,0))),(2,{})]); hh=Act([(0,dict(head=(-4,0),chest=(-4,0))),(.8,dict(head=(26,0),chest=(12,0),P=(0,0,.89))),(2,dict(head=(34,0)))],at=(X,FY),face=-60)
    # one and a half turns, right-handed, turning to the LEFT. Heading 180 = back to the field, 360 = first look at the field, 540 = back to the field again in the middle of the ring, 720 = release
    # both feet down -> right foot leaves 1.55 -> left leaves 2.02 -> short flight -> right lands in the middle 2.10 -> left lands at the front rim 2.30 -> release 2.52 -> the feet change places
    TR=2.52
    sp=Act([(0,dict(P=(-.93,.0,.82),yaw=180,twist=0,pel=(8,0),chest=(12,0),head=(6,0),sL=(80,14,58),sR=(-40,6,40))),(.85,dict(P=(-.93,.11,.79),yaw=160,twist=-60,pel=(8,0),chest=(14,0),sL=(88,12,40),sR=(-84,4,52))),(1.15,dict(P=(-.98,-.18,.75),yaw=186,twist=-42,pel=(9,0),chest=(14,0),sL=(86,8,70),sR=(-82,4,58))),
            (1.40,dict(P=(-.99,-.31,.735),yaw=240,twist=-36)),(1.55,dict(P=(-.95,-.34,.735),yaw=275,twist=-34,pel=(10,0),chest=(16,0))),(1.72,dict(P=(-.83,-.34,.75),yaw=318,twist=-34)),(1.90,dict(P=(-.57,-.28,.80),yaw=364,twist=-34,pel=(12,0),chest=(18,0),sL=(80,10,66))),(2.02,dict(P=(-.34,-.17,.845),yaw=405,twist=-42)),(2.10,dict(P=(-.19,-.09,.82),yaw=440,twist=-50,pel=(14,0),chest=(28,0),sL=(74,20,60),sR=(-80,3,56))),
            (2.20,dict(P=(-.01,-.02,.775),yaw=502,twist=-58,pel=(16,0),chest=(33,0),sL=(80,10,62))),(2.30,dict(P=(.15,.03,.775),yaw=566,twist=-60,pel=(15,0),chest=(32,0),sL=(88,8,72),sR=(-84,3,62))),(2.42,dict(P=(.33,.07,.87),yaw=648,twist=-52,pel=(7,0),chest=(13,5),head=(-6,0),sL=(60,60,62),sR=(-86,3,78))),
            (TR,dict(P=(.46,.10,.985),yaw=708,twist=8,pel=(-3,0),chest=(-5,-9),head=(-10,0),sL=(24,104,46),sR=(92,3,80))),(2.60,dict(P=(.52,.09,.99),yaw=766,twist=50,chest=(2,-6),sL=(4,100,40),sR=(110,14,50))),(2.76,dict(P=(.60,.04,.90),yaw=800,twist=44,pel=(10,0),chest=(20,0),head=(4,0),sL=(-6,70,50),sR=(92,44,26))),(3.05,dict(P=(.63,-.02,.87),yaw=830,twist=22,pel=(16,0),chest=(28,0),sL=(0,50,58),sR=(50,50,34))),(3.6,dict(P=(.60,-.03,.89),yaw=842,twist=8,pel=(8,0),chest=(14,0),sL=(16,40,40),sR=(26,40,34))),(3.95,dict(P=(.58,-.03,.90),yaw=836,chest=(8,0)))],at=(X,FY))
    # feet: ball x, ball y, heading, heel lift, height
    FL=track([(0,(-1.03,-.42,196,0,0)),(1.0,(-1.03,-.42,196,0,0)),(1.12,(-1.03,-.42,204,10,0)),(1.55,(-1.03,-.42,288,22,0)),(1.80,(-1.03,-.42,342,34,0)),(2.02,(-1.03,-.42,384,60,0)),(2.09,(-.70,-.24,420,78,.16)),(2.17,(-.08,.08,478,60,.20)),(2.25,(.56,.23,560,24,.09)),(2.30,(.75,.19,606,8,0)),(2.34,(.75,.19,620,0,0)),(TR,(.75,.19,690,4,0)),(2.62,(.75,.19,712,46,0)),(2.72,(.62,.26,745,70,.20)),(2.90,(.16,.36,800,74,.42)),(3.15,(-.02,.32,835,70,.34)),(3.6,(.16,.34,850,30,.03)),(3.7,(.16,.34,850,26,0)),(3.95,(.16,.34,850,24,0))])
    FR=track([(0,(-1.03,.42,164,0,0)),(1.12,(-1.03,.42,164,0,0)),(1.30,(-1.03,.42,172,16,0)),(1.55,(-1.03,.42,206,58,0)),(1.66,(-1.42,.22,246,60,.18)),(1.77,(-1.62,-.36,288,50,.32)),(1.87,(-1.30,-.92,328,42,.38)),(1.96,(-.74,-.90,368,40,.33)),(2.04,(-.28,-.42,412,40,.16)),(2.10,(-.05,-.03,452,30,0)),(2.30,(-.05,-.03,560,42,0)),(2.42,(-.04,-.03,634,54,0)),(TR,(-.01,-.03,686,66,0)),(2.58,(.10,-.06,712,72,.06)),(2.68,(.52,-.16,742,46,.14)),(2.76,(.86,-.14,764,12,0)),(3.05,(.86,-.14,800,0,0)),(3.95,(.86,-.14,806,0,0))])
    def throw(q):
        d=sp.pose(q); stand(d,0,*[a+b for a,b in zip(FL(q),(X,FY,0,0,0))]); stand(d,1,*[a+b for a,b in zip(FR(q),(X,FY,0,0,0))]); w=sm(q,2.24,2.36)*(1-sm(q,TR+.03,TR+.13))
        if w>0:                                      # the last half turn: the arm runs round a tilted circle, low behind him, climbing through the release
            D_=hd_(q)-hd_(TR); az=rad(hd_(q)-90+max(-16,min(10,D_*.14))); u_=max(0,1+D_/90); el=rad(-28+37*u_**2.2 if D_<0 else 9+45*math.sin(rad(min(80,D_*1.15)))); d['wrist']=[*d['wrist']]; d['elbow']=[*d['elbow']]; hold(d,1,d['wrist'][1].lerp(shoulder(d,1)+V3((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)))*.585,w),.4,.6)
        return d
    import mocap; dc=mocap.Clip('disc',(X-1.02,FY),.80); throw=lambda q:dc.pose(q-TR if q<TR else .62*(1-math.exp(-(q-TR)/.62)),stand)
    hd_=lambda q:float(act.pchip(sp.T,[[k['yaw']+k['twist']] for k in sp.K],q)[0])
    fin=Act([(0,dict(head=(-8,0),chest=(2,0),sL=(4,14,10),sR=(4,14,10))),(1.6,dict(head=(-10,0),chest=(-6,0))),(2.6,dict(head=(12,0),chest=(10,0),P=(0,0,.88))),(4,dict(head=(2,0),chest=(3,0)))],at=(X,FY),face=-40)
    def flag(c,d,t):
        for k,(p,m) in fl.items():
            if k!=c: p.location=(0,0,-9); m.location=(0,0,-9); continue
            p.location=m.location=(0,0,0); a=hand(d,1); w=d['wrist'][1]; u=(a-w).normalized(); move_tube(p,[a-u*.05,a+u*.62]); s_=d['Rp']@V3((0,-1,0)); v=[a+u*(.24+.36*j/4)+s_*(.44*i/7)+V3((0,0,-.012*i*i*.35))+d['Rp']@V3((.028*math.sin(i*1.1-t*9)*i/3,0,0)) for j in range(5) for i in range(8)]; m.data.vertices.foreach_set('co',np.array(v,'f').ravel()); m.data.update()
    far=turn(of.pose(0),(0,0,0),0,(0,-60,0)); hshape(far,1,grip=1)
    def f(t):
        k=cut(t,0,2,4,9,11); S.cheer(t,(.05,.05,.4,.7,1)[k]); disc.location=(0,0,-9)
        if k in (0,3): u=t-(0,9)[(k==3)]; d=turn(of.pose(u),(0,0,0),-70,(X+14,FY,0)); hshape(d,1,grip=1); O.show(d); H.show(turn(hh.pose(0),(0,0,0),0,(0,-50,0))); flag('red' if k==0 else 'white',d,t); p=d['P']; S.light(p+V3((0,0,.6)),(1.6,-3.4,1.6)); S.shoot(p+V3((1.0,-4.6,-.05)),p+V3((0,0,.62)),50,p+V3((0,0,.5)),2.8)
        elif k==1:
            u=t-2; d=hh.pose(u); w=sm(u,.1,.8); hc=head(d)
            for i in (0,1): y_=1-2*i; a=d['wrist'][i].copy(); f_=d['Rh']@V3((-.30,-y_,.16)); n_=d['Rh']@V3((.05,-.42*y_,-1)); hshape(d,i,knee=.9*w); hold(d,i,a.lerp(hc+d['Rh']@V3((-.030+.03*i,.100*y_,.108+.016*i)),w)+d['Rc']@V3((.20,.22*y_,0))*math.sin(math.pi*w),1.6,mixf(1,-.2,w)); d['grip']={**d.get('grip',{}),i:(tuple(f_),tuple(n_),w)}; e_=(shoulder(d,i)+d['wrist'][i])/2+(d['Rc']@V3((mixf(-.5,.42,w),y_,mixf(-.6,-.12,w)))).normalized()*.6; d['elbow'][i]=d['elbow'][i].lerp(e_,w)
            O.show(far); flag('',far,t); H.show(d,mood={'sad':1,'blink':sm(u,.8,1.0)}); h=head(d); S.light(h,(1.2,-3,1.3),k=150,r=400); S.shoot(h+V3((1.4,-2.5+.1*u,-.08)),h+V3((0,0,-.10)),70,h,2.8)
        elif k==2:
            q=(t-4)*.78; d=throw(q); O.show(far); flag('',far,t); 
            def fw_(dd):                                     # along the forearm, the wrist a little flatter
                w_=dd['wrist'][1]; v=w_-act.bend2(shoulder(dd,1),w_,dd['elbow'][1],act.UPARM,act.FOREARM); return V3((v.x,v.y,v.z*.55)).normalized()
            dn_=lambda dd:(V3((0,0,-1))-fw_(dd)*V3((0,0,-1)).dot(fw_(dd))).normalized(); a=lambda dd:dd['wrist'][1]+fw_(dd)*.077+dn_(dd)*.036; r2=sm(q,TR,TR+.07); d['grip']={**d['grip'],1:(tuple(fw_(d)),tuple(dn_(d)),1-sm(q,TR,TR+.3))}; hshape(d,1,disc=1-r2,flick=.7*r2*(1-sm(q,TR+.3,TR+.6)))
            disc.rotation_mode='QUATERNION'; e=throw(min(q,TR)); disc.rotation_quaternion=(-dn_(e)).to_track_quat('Z','Y')@Matrix.Rotation(-30*max(0,q-TR),3,'Z').to_quaternion()
            if q<TR: disc.location=a(d)
            else: s_=q-TR; e=a(throw(TR)); vd=(e-a(throw(TR-.004)))/.004; disc.location=e+vd*s_-V3((0,0,4.905*s_*s_)); f.vd=vd
            H.show(d,mood={'open':.25,'pain':.5*sm(q,1.9,2.4),'shout':.8*sm(q,2.4,2.6)*(1-sm(q,3.0,3.4))}); S.light((X,FY,1.2),(3,-3.4,2.4)); S.shoot((X+2.6-.5*t/9,FY-5.2,.85),(X+.05,FY,1.05),50,d['P'],2.8)
        else: u=t-9; d=fin.pose(u); O.show(far); flag('',far,t); H.show(d,mood={'open':.35*(sm(u,2.0,2.3)-sm(u,2.7,3.1)),'blink':sm(u,2.1,2.4)-sm(u,2.9,3.1),'joy':.75*sm(u,2.6,3.4)}); h=head(d); S.light(h,(1.6,-3,1.2),k=160); S.shoot(h+V3((1.9,-2.3,0)),h+V3((0,0,-.08)),78,h,2.8)
    return f
# ================================================================ 8 pole vault
PLT,PLX=float(os.environ.get('PLT',40)),float(os.environ.get('PLX',.24))      # the shoulders open while the pole goes up
@scene(16)
def s08():
    S=Stadium(x=(-52,110)); H=hero(); X=50.; Z=5.0; runway(5,X); foam=dent_top(X+3.6,FY,6.2,6.,.82); bar=crossbar(X+.45,FY,Z,4.5); pm=mat('pole',(.55,.50,.30),.3); N_=41; pole=tube('pole',[(0,0,0)]*(N_+1),.019,pm); BAR=[b.location.copy() for b in bar]
    se=Act([(0,dict(P=(0,0,.079),pel=(-14,0),chest=(34,0),head=(56,0),aL=(.52,.16,.075),aR=(.56,-.16,.075),sL=(60,50,6),sR=(60,50,6),spread=.15)),(2,dict(chest=(38,0),head=(62,0))),(3.2,dict(chest=(31,0),head=(30,0))),(4,dict(head=(12,0)))],at=(20,FY-1),face=-60)
    ms=Act([(0,dict(P=(.3,0,4.6),yaw=180,air=1,pel=(-60,8),chest=(-70,6),head=(-50,0),fL=(.35,.14,-.66),fR=(.10,-.16,-.78),sL=(110,30,50),sR=(60,40,60))),(.85,dict(P=(1.9,0,1.02),pel=(-92,0),chest=(-84,0),head=(-70,0),fL=(.42,.14,-.62),fR=(.36,-.14,-.66),sL=(60,20,70),sR=(60,20,70))),(1.0,dict(pel=(-84,0),chest=(-78,0),head=(-60,0),fL=(.56,.14,-.50),fR=(.50,-.14,-.54))),(1.3,dict(pel=(-88,0),chest=(-86,0),head=(-84,0),fL=(.07,.16,-.87),fR=(.12,-.16,-.83))),(3,dict(head=(-92,14)))],at=(X+.4,FY))
    ly=Act([(0,dict(P=(0,0,0),yaw=180,air=1,pel=(-74,0),chest=(-66,0),head=(-52,0),fL=(.40,.14,-.68),fR=(.46,-.14,-.62),sL=(100,24,62),sR=(100,24,62))),(.16,dict(pel=(-82,0),chest=(-72,0),head=(-58,0),fL=(.66,.16,-.44),fR=(.60,-.16,-.50),sL=(118,10,66),sR=(118,10,66))),(.6,dict(pel=(-88,0),chest=(-86,0),head=(-78,0),fL=(.12,.20,-.85),fR=(.07,-.20,-.88),sL=(120,8,72),sR=(120,8,72))),(1.6,dict(chest=(-84,0),sL=(100,60,50),sR=(100,60,50))),(3,dict(head=(-70,-20)))],at=(X+3.0,FY),face=22)
    # q = real seconds, 0 = the toe leaves the ground, R = the hand leaves the pole. One continuous way of the centre of mass from the run-up to the foam
    TD,R=-.105,1.50; AX=X-3.92; ap=run(0,.1,8.4,2.02,.9,4,FY); ev=[e for e in ap.ev[0] if e[0]>1.55][0]; sh=V3((AX+.13-ev[2],0,0)); rn=lambda q:turn(ap.pose(ev[0]+q-TD),(0,0,0),0,sh)
    e0=rn(TD); fr=e0['ankle'][1]-e0['P']
    to=Act([(TD,dict(P=(-.42,0,.88),pel=(-2,0),chest=(-4,0),head=(-8,0),aL=(0,.045,.075),aR=(-.42+fr.x,-.08,.88+fr.z),pR=e0['pitch'][1])),(-.05,dict(P=(-.08,0,.95),aL=g(0,.045,6),pL=6,aR=(.03,-.09,.50),pR=60)),(0,dict(P=(.31,0,1.062),pel=(2,0),chest=(-8,0),aL=g(0,.045,50),pL=50,aR=(.68,-.09,.62),pR=8)),(.03,{})],at=(AX,FY))
    v1=Act([(-.03,dict(air=1,pel=(1,0),chest=(-7,0),head=(-10,0),fL=(-.16,.05,-.915),fR=(.32,-.09,-.44),sL=(168,6,8),sR=(168,6,8))),(0,dict(pel=(2,0),chest=(-8,0),fL=(-.29,.05,-.885),fR=(.38,-.09,-.42))),(.12,dict(pel=(3,0),chest=(-12,0),head=(-14,0),fL=(-.48,.08,-.79),fR=(.36,-.09,-.46))),(.28,dict(pel=(-30,0),chest=(-28,0),head=(-20,0),fL=(-.03,.09,-.915),fR=(.30,-.09,-.66))),(.42,dict(twist=-16,pel=(-64,0),chest=(-50,0),head=(-32,0),fL=(.40,.09,-.80),fR=(.42,-.09,-.70))),(.55,dict(pel=(-102,0),chest=(-82,0),head=(-58,0),fL=(.60,.09,-.66),fR=(.58,-.09,-.64))),(.70,dict(twist=-16,pel=(-140,0),chest=(-120,0),head=(-96,0),fL=(.60,.09,-.66),fR=(.57,-.09,-.66))),(.86,dict(twist=0,pel=(-168,0),chest=(-156,0),head=(-136,0),fL=(.32,.08,-.86),fR=(.29,-.08,-.87))),(1.02,dict(pel=(-179,0),chest=(-176,0),head=(-166,0),fL=(.05,.08,-.935),fR=(.02,-.08,-.935))),(1.15,dict(yaw=-14,pel=(-180,0),chest=(-180,0),head=(-176,0),sL=(160,20,10))),(1.32,dict(yaw=-66,sL=(104,80,20)))])
    v2=Act([(1.32,dict(yaw=-66,air=1,pel=(180,0),chest=(180,0),head=(184,0),fL=(.05,.08,-.935),fR=(.02,-.08,-.935),sL=(104,80,20),sR=(170,4,8))),(1.50,dict(yaw=-142,pel=(164,0),chest=(172,0),head=(160,0),fL=(.08,.08,-.93),fR=(.04,-.08,-.93),sL=(-30,28,29),sR=(-24,93,15))),(1.62,dict(yaw=-172,pel=(134,0),chest=(156,0),head=(138,0),fL=(.26,.09,-.82),fR=(.22,-.09,-.84),sL=(-29,73,62),sR=(9,29,16))),(1.76,dict(yaw=-180,pel=(98,0),chest=(136,0),head=(118,0),fL=(.42,.09,-.74),fR=(.40,-.09,-.75),sL=(-30,31,21),sR=(17,97,20))),(1.95,dict(pel=(62,0),chest=(100,0),head=(68,0),fL=(.40,.10,-.74),fR=(.36,-.10,-.77),sL=(-22,122,50),sR=(-18,122,50))),(2.05,dict(head=(50,0),sL=(70,134,84),sR=(64,134,84))),(2.15,dict(pel=(34,0),chest=(44,0),head=(26,0),fL=(.30,.11,-.79),fR=(.24,-.11,-.81),sL=(136,66,52),sR=(128,74,52))),(2.38,dict(pel=(-4,0),chest=(-14,0),head=(4,0),fL=(.20,.12,-.78),fR=(.28,-.12,-.74),sL=(164,22,30),sR=(156,30,30))),(2.70,dict(pel=(-62,0),chest=(-54,0),head=(-34,0),fL=(.36,.13,-.70),fR=(.42,-.13,-.66),sL=(128,26,46),sR=(122,30,46)))])
    body=lambda q:turn((v1 if q<1.32 else v2).pose(q),(0,0,0),0,(X-3+2*q,FY,2.))
    for _ in range(4): sh.x+=com(to.pose(TD)).x-com(rn(TD)).x
    c0=com(rn(TD)); w0=(com(rn(TD))-com(rn(TD-.04)))/.04; w0.z=.2; a0=com(to.pose(0)); v0=V3((6.8,0,2.25)); vR=V3((1.62,0,2.60)); SIDE=-.21      # he passes the pole on its right: it stays on his left side (real: Duplantis, seen from behind) and he turns left, towards it
    KN=[(0,(a0.x-X,0,a0.z)),(.15,(-2.74,.0,1.43)),(.32,(-2.06,-.11,1.77)),(.52,(-1.56,-.225,2.22)),(.72,(-1.20,-.235,2.88)),(.92,(-.90,SIDE,3.62)),(1.12,(-.56,-.25,4.33)),(1.32,(-.24,-.28,4.88)),(R,(.03,-.25,5.29))]
    way=cspline([k[0] for k in KN],[k[1] for k in KN],v0,vR); O=V3((X,FY,0)); BASE=V3((X,FY,-.05)); aR_=O+V3(way(R)); foot_=lambda c:.95
    zr=.93; hc=com(turn(v2.pose(2.68),(0,0,0),0,(0,0,0))).z
    def path(q):
        if q<TD: return com(rn(q))
        if q<0: return bridge(c0,w0,a0,v0,-TD,q-TD)
        if q<R: return O+V3(way(q))
        e=q-R; return aR_+vR*e-V3((0,0,4.905*e*e))
    def jump(q):
        c=path(q)
        if q<TD+.004: w=sm(q,TD-.085,TD); d=rn(q); return put(mix(d,to.pose(TD),w),c,(1,1)) if w>0 else d
        if q<-.03: return put(to.pose(q),c,(1,0))
        if q<.03: return put(mix(put(to.pose(q),c,(1,0)),put(body(q),c),sm(q,-.03,.03)),c,(1-sm(q,-.004,.03),0))
        return put(body(q),c)
    jump=freeleg(jump,1,-.215,-.004,[(-.17,-4,104),(-.14,0,112),(TD,14,118),(-.075,36,114),(-.045,56,104),(-.02,68,92)],path)
    jr=jump; TWQ=[-.50,-.38,-.30,-.22,-.12,-.03,.10,.22,.34,.46,.58,.70,.82,.92,1.08]; TWA=[0,-20,-36,-32,-8,-4,-10,-4,0,0,0,0,0,0,0]; TWP=[0,0,0,0,0,0,0,0,2,7,12,10,3,2,0]
    def jump(q):
        "the chest turns so that the lower hand reaches the pole"
        d=dict(jr(q)); d['Rc']=d['Rc']@Matrix.Rotation(rad(float(np.interp(q,TWQ,TWA))),3,'Z')@Matrix.Rotation(rad(float(np.interp(q,TWQ,TWP))),3,'Y')@Matrix.Rotation(rad(float(np.interp(q,(-.10,-.03,.05,.14),(0,-8,-9,0)))),3,'X'); return d
    # where the top hand is: at the end of the stretched arm while he hangs, later on the straight pole
    HIT=-.045; ARMD=lambda q:V3((float(np.interp(q,(-.1,0,.15,.30,.45,.60,.8,1.0,1.2),(-.22,-.42,-.56,-.62,-.62,-.50,-.28,-.08,.0))),0,1)).normalized(); LEN=lambda q:float(np.interp(q,(-.30,-.09,-.045,.60,.80,1.0,1.2),(.62,.645,.60,.60,.57,.52,.46)))
    hang=lambda q:shoulder(jump(q),1)+ARMD(q)*LEN(q)
    def flat(p): return V3((p.x,FY,p.z))
    L=(flat(hang(HIT))-BASE).length; TOPZ=[(q,flat(hang(q))) for q in np.arange(HIT,1.121,.045)]; TH=[(q,p) for q,p in TOPZ if q<1.0]
    ang=lambda p:math.atan2(p.z-BASE.z,BASE.x-p.x); qs=[q for q,_ in TH]+[1.20,1.34,1.70]; cs=[(p-BASE).length for _,p in TH]+[L,L,L]; an=[ang(p) for _,p in TH]+[rad(86.5),rad(89.5),rad(91.5)]
    CH=lambda q:min(L,float(act.pchip(qs,[[c] for c in cs],q)[0])); AN=lambda q:float(act.pchip(qs,[[a] for a in an],q)[0])
    for _ in range(3): cs=[cs[0]]+[cs[i]*.5+(cs[i-1]+cs[i+1])*.25 for i in range(1,len(TH)-1)]+cs[len(TH)-1:]; an=[an[0]]+[an[i]*.5+(an[i-1]+an[i+1])*.25 for i in range(1,len(TH)-1)]+an[len(TH)-1:]
    # he turns round his long axis while the pole still unbends, so that the pole always stays in front of his chest: q, (tilt, turn, shift) - calculated (nine/vopt.py): both arms reach, the pole never touches the trunk
    INV=track([(.08,(0,0,0,0,0)),(0.24,(-9.3,-11.1,-0.011,0.007,0.021)),(0.30,(-10.4,-15.4,-0.017,0.012,0.032)),(0.36,(-7.6,-15.3,-0.019,0.015,0.035)),(0.42,(-4.0,-12.5,-0.017,0.016,0.031)),(0.48,(-0.8,-8.1,-0.014,0.014,0.025)),(0.54,(1.3,-2.5,-0.010,0.012,0.018)),(0.60,(2.4,4.3,-0.005,0.008,0.011)),(0.66,(2.9,12.7,-0.001,0.003,0.005)),(0.72,(3.1,22.7,0.004,-0.005,0.001)),(0.78,(3.6,33.9,0.007,-0.013,-0.002)),(0.84,(5.0,44.7,0.008,-0.021,-0.001)),(0.90,(7.1,51.6,0.006,-0.028,0.004)),(0.96,(10.8,57.4,0.001,-0.034,0.014)),(1.02,(16.0,62.5,-0.005,-0.038,0.025)),(1.08,(21.9,63.6,-0.011,-0.039,0.036)),(1.14,(24.9,61.1,-0.013,-0.036,0.042)),(1.20,(19.7,51.6,-0.006,-0.028,0.035)),(1.26,(11.8,38.3,0.001,-0.018,0.024)),(1.32,(5.0,23.5,0.005,-0.010,0.013)),(1.38,(1.4,9.2,0.003,-0.003,0.005)),(1.50,(0,0,0,0,0))]); jp=jump
    def jump(q):
        d=jp(q)
        if not .08<q<1.50: return d
        z=INV(q); c=com(d); M_=Matrix.Rotation(rad(float(z[0])),3,'Y')@Matrix.Rotation(rad(float(z[1])),3,d['Rc']@V3((0,0,1))); o=dict(d); g_=lambda p:M_@(p-c)+c+V3((float(z[2]),float(z[3]),float(z[4]))); o['P']=g_(d['P']); o.update({k:M_@d[k] for k in ('Rp','Rc','Rh')}); o.update({k:[g_(p) for p in d[k]] for k in ('ankle','knee','wrist','elbow')}); return o
    topw=lambda q:BASE+V3((-math.cos(AN(q)),0,math.sin(AN(q))))*CH(q)
    def bow(a,b,Ls,n=N_,k=1):
        "bent pole: a half wave over the line a-b whose length stays Ls; it bulges up and towards the pit"
        a,b=V3(a),V3(b); c=(b-a).length; u=(b-a)/c; nn=V3((u.z,0,-u.x)); T=np.linspace(0,1,201); lo,hi=0,Ls
        ln=lambda h:float(np.hypot(np.diff(T)*c,np.diff(h*np.sin(np.pi*T))).sum())
        if ln(0)<Ls:
            for _ in range(26): m=(lo+hi)/2; lo,hi=(m,hi) if ln(m)<Ls else (lo,m)
        h=lo*k; D=np.concatenate([[0],np.cumsum(np.hypot(np.diff(T)*c,np.diff(h*np.sin(np.pi*T))))]); ts=np.interp(np.linspace(0,D[-1],n),D,T); return [a+u*(c*x)+nn*(h*math.sin(math.pi*x)) for x in ts]
    GAP=.54; got=lambda z,i:z['wrist'][i]+V3(z['grip'][i][0])*.089+V3(z['grip'][i][1])*.0345
    def vault(q):
        "whole pose with both hands on the pole, and the points of the pole"
        d=jump(q)
        if q<HIT:
            w=sm(q,-.52,-.06); d=dict(d,Rc=d['Rc']@Matrix.Rotation(rad(-PLT*4*w*(1-w)),3,'Z'),wrist=[*d['wrist']],elbow=[*d['elbow']]); s0=shoulder_mid(d); ch=s0+V3((-.22,-.23,-.36)); up=shoulder(d,1)+ARMD(q)*LEN(q); up=V3((up.x,mixf(ch.y,FY,w),up.z)); rh=ch.lerp(up,w)+V3((PLX,-.17,0))*4*w*(1-w); tz=float(np.interp(q,(-1.5,-.95,-.55,-.25,-.10,HIT),(2.75,2.45,1.65,.62,.06,-.05)))
            wy=mixf(.95,0,sm(q,-.75,-.10)); dz=rh.z-tz; dr=V3((math.sqrt(max(.1,L*L-dz*dz-wy*wy)),wy+(FY-rh.y)*w,-dz)).normalized(); wf=lambda f_:V3((.2,.3,-.9)).lerp(f_,w)+V3((0,-3.2*w*(1-w),0)); z=dict(d,wrist=[*d['wrist']],elbow=[*d['elbow']])
            for _ in range(4): grasp(z,1,rh,dr,1,1,.8,.4,way=wf); rh=rh.lerp(got(z,1),.9)
            grasp(d,1,rh,dr,1,1,.8,.4,way=wf); grasp(d,0,rh+dr*GAP,dr,-1,1,.8,.4); vault.err=(got(d,0)-(rh+dr*GAP)).length; vault.gap=GAP; return d,[rh+dr*(L*(1-i/(N_-1))) for i in range(N_)]+[rh-dr*.16]
        top=topw(q); k=mixf(.25,1,sm(q,HIT,.10)); ch=(top-BASE).length; ps=bow(top+(BASE-top)*((L-max(0,L-ch)*k*k)/ch),top,L);      # the tip slides the last hand's width along the box
        seg=[(ps[i],ps[i-1]) for i in range(N_-1,0,-1)]; a_=0; low=None
        for p1,p0 in seg:
            l_=(p0-p1).length
            if a_+l_>=GAP: low=(p1.lerp(p0,(GAP-a_)/l_),(p0-p1).normalized()); break
            a_+=l_
        a1=(ps[-2]-ps[-1]).normalized(); w1,w0=1-sm(q,R,R+.14),1-sm(q,1.22,1.52); q_=min(q,R)
        if q>R: b_=turn(d,(0,0,0),0,(0,0,0))
        grasp(d,1,top,a1,1,w1); vault.err=(got(d,1)-top).length if w1==1 else 0
        if w0>0: grasp(d,0,low[0],low[1],-1,w0); vault.err0=(got(d,0)-low[0]).length if w0==1 else 0
        [hshape(d,i,**{'hook' if i else 'grip':1-w_,'open':.35*w_}) for i,w_ in ((1,sm(q,R,R+.10)),(0,sm(q,1.22,1.36)))]
        if q>1.34 and 1 in d.get('grip',{}):                                         # letting go: the hand turns slowly into line with the arm
            k_=sm(q,R-.06,R+.20); fa_=(d['wrist'][1]-act.bend2(shoulder(d,1),d['wrist'][1],d['elbow'][1],act.UPARM,act.FOREARM)).normalized(); f0,n0,_=d['grip'][1]; d['grip'][1]=(tuple(V3(f0).lerp(fa_,k_)),n0,1-sm(q,R+.18,R+.5))
        if q>R: s_=q-R; A=AN(R)-rad(34*s_*s_*2.4+7*s_); A=max(A,rad(4)); dv=V3((-math.cos(A),0,math.sin(A))); ps=[BASE+dv*(L*i/(N_-1)) for i in range(N_)]; a1=-dv
        return d,ps+[ps[-1]-a1*.16]
    # failed attempt: a free fall, then the foam gives way, swallows him and lifts him again
    MS=flight(ms.pose,0,.85); fa=MS.a; fv=MS.v
    def sink(c,v,e,rest,w=15.,zt=.62):
        "damped foam: e seconds after the back touches it"
        wd=w*math.sqrt(1-zt*zt); x0=c.z-rest; gx=.11*(1-math.exp(-e/.11)); return V3((c.x+v.x*gx,c.y+v.y*gx,rest+math.exp(-zt*w*e)*(x0*math.cos(wd*e)+(v.z+zt*w*x0)/wd*math.sin(wd*e))))
    REST=.875; tm=(fv.z+math.sqrt(fv.z**2+19.62*(fa.z-REST-.02)))/9.81; fpar=lambda q:fa+fv*q-V3((0,0,4.905*q*q)); fp=lambda u:fpar(u) if u<tm else sink(fpar(tm),fv-V3((0,0,9.81*tm)),u-tm,REST)
    ZL=REST+.03; lc=V3((X+1.80,FY,ZL+.02)); lv=V3((1.45,0,-9.0)); lt=.045; lp=lambda u:lc+lv*(u-lt)-V3((0,0,4.905*(u-lt)**2)) if u<lt else sink(lc,lv,u-lt,ZL)
    def f(t):
        k=cut(t,0,4,7,13); S.cheer(t,(.05,.2,.5,1)[k]); [setattr(b,'location',l) for b,l in zip(bar,BAR)]; foam(X,FY,0,.5,.5)
        for b in bar: b.rotation_euler=(0,0,0)
        move_tube(pole,[(0,0,-9-i) for i in range(N_+1)])
        if k==0:
            d=se.pose(t); w=[kneept(d,i) for i in (0,1)]; [hold(d,i,w[i]+V3((0,0,.03))+d['Rc']@V3((.09,-.05*(1-2*i),0)),1.2,.6) for i in (0,1)]; [hshape(d,i,knee=.35) for i in (0,1)]; H.show(d,look=(0,.2*sm(t,3,3.6)),mood={'sad':1,'blink':1-sm(t,2.8,3.1)}); h=head(d); S.light(h,(-1.0,-2.6,2.6),(-2.4,2.6,1.5),70,420); S.shoot((22.4-.12*t,FY-4.9,.62),h+V3((-.02,.05,-.22)),66,h,2.8)
        elif k==1:
            u=(t-4)*.62; c=fp(u); d=put(ms.pose(u),c); foam(c.x-.05,c.y,max(0,.10+REST-c.z),1.05,.95); H.show(d,mood={'pain':.7,'open':.3,'blink':sm(u,1.1,1.3),'sad':.6*sm(u,1.1,1.4)}); fz=lambda s_:max(Z-4.9*s_*s_,.86+.05*abs(math.sin(s_*9))*max(0,1.3-s_)); s_=max(0,u-.02); b_z=fz(s_)
            for b in bar: b.location=V3((min(1.1,1.3*s_),0,b_z-Z)); b.rotation_euler=(0,0,0)
            p=d['P']; S.light((X+2,FY,1.6),(-2.6,-3.8,2.6)); S.shoot((X-.6,FY-6.6,1.7),(X+1.5+.3*sm(u,.2,.9),FY,max(1.12,p.z-.25)),34,p,2.8)
        elif k==2:
            u=t-7; q1=1.45; z=min(1,max(0,(u-q1+.14)/.28)); r_=1/1.72; q=u-q1 if u<q1-.14 else (u-q1)*r_ if u>q1+.14 else -.14+.28*(z-(1-r_)*(z**3-z**4/2)); d,ps=vault(q); move_tube(pole,ps); H.show(d,mood={'open':.3} if q<0 else {'pain':.5*(1-sm(q,1.7,1.9)),'shout':.9*sm(q,1.95,2.2),'open':.3*(1-sm(q,0,.3))}); p=d['P']; w=sm(q,-.45,0); x=p.x
            a=sm(q,-.12,.25); S.light(V3((x,FY,1.4)).lerp(p+V3((0,0,.2)),a),(-2.8,-4.2,1.4),(2,3.6,2.6),260,520) if q>=0 else S.light((x,FY,1.4))
            S.shoot((mixf(X-6.2,X-2.2+6.2*sm(q,.55,1.75),sm(q,-.2,.5)),FY-6.4-1.0*sm(q,-.2,.5)+1.2*sm(q,.8,1.75),1.0+.9*sm(q,.2,1.1)+3.45*sm(q,.75,1.75)),V3((x+1.6-1.1*w,FY,1.35+.45*w)).lerp(V3((mixf(p.x,X+.1,.45),FY,p.z-.05)),sm(q,-.05,.5)),mixf(42,54,sm(q,1.0,1.7)),p,2.8)
        else:
            u=t-13; c=lp(u); d=put(ly.pose(u),c); foam(c.x+.05,c.y,max(0,.10+ZL-c.z),1.05,.95); h=head(d); c=V3((lc.x+.55,FY+.1,ZL-.05)).lerp(h,.35); H.show(d,mood={'shout':.8*(1-sm(u,.9,1.4)),'joy':sm(u,.2,.8),'blink':.7*sm(u,.7,1.1)}); S.light(h,(-1.6,-2.8,2.4),(2,2.4,1.6),190,460); S.shoot(c+V3((-1.7+.1*u,-3.1,1.35)),c+V3((-.12,.0,-.05)),52,h,2.8)
    f.vault=vault; f.path=path; f.L=L; f.CH=CH; return f
# ================================================================ 9 javelin
@scene(11)
def s09():
    S=Stadium(x=(-52,150)); H=hero(); X=40.; runway(0,X,FY); [quad('arc',X-.0,X+.07,FY-2,FY+2,.004,WHITE)]
    def spear():
        pr=[(-1.32,.004),(-1.0,.008),(-.3,.0125),(-.08,.0135),(-.08,.0165),(.08,.0165),(.08,.0135),(.7,.011),(1.05,.007),(1.32,.001)]; vs=[(x,r*math.cos(a*math.pi/6),r*math.sin(a*math.pi/6)) for x,r in pr for a in range(12)]; return mesh('jav',vs,[(j*12+a,j*12+(a+1)%12,j*12+12+(a+1)%12,j*12+12+a) for j in range(9) for a in range(12)],mat('jav',(.70,.60,.12),.3,.2))
    J=spear(); aimj=lambda p,v:(setattr(J,'location',p),setattr(J,'rotation_mode','QUATERNION'),setattr(J,'rotation_quaternion',V3(v).to_track_quat('X','Z')))
    st=Act([(0,dict(chest=(0,0),head=(6,0),sL=(5,15,9))),(2,dict(chest=(4,0),head=(0,0)))],at=(12,FY))
    # q = real seconds, 0 = release. (lands, leaves, ball x, ball y, heading) of every step; he runs sideways: chest to the right, javelin far back, the right leg crosses in front
    EL=[(-2.36,-2.20,-16.6,.05,-28),(-1.91,-1.75,-13.7,.05,-28),(-1.47,-1.31,-10.85,.05,-28),(-1.02,-.86,-8.0,.05,-28),(-.57,-.42,-5.12,.05,-26),(-.115,.30,-1.80,.12,-8),(.75,.9,-1.7,.16,20)]
    ER=[(-2.14,-1.98,-15.2,-.05,-52),(-1.69,-1.53,-12.3,-.05,-52),(-1.25,-1.09,-9.45,-.05,-52),(-.80,-.64,-6.6,-.05,-52),(-.29,.03,-3.32,-.06,-46),(.27,.9,-.92,-.10,4)]
    PX=cspline([-2.36,-2.14,-1.91,-1.69,-1.47,-1.25,-1.02,-.80,-.57,-.29,-.115,0,.12,.27,.42,.60],[-17.02,-15.60,-14.12,-12.70,-11.27,-9.86,-8.42,-7.0,-5.37,-3.60,-2.55,-2.07,-1.77,-1.47,-1.28,-1.22],6.4,0); PZ=track([(-2.36,(.87,)),(-1.13,(.87,)),(-.95,(.89,)),(-.80,(.86,)),(-.68,(.87,)),(-.57,(.85,)),(-.49,(.86,)),(-.38,(.93,)),(-.29,(.875,)),(-.20,(.82,)),(-.115,(.835,)),(-.05,(.915,)),(0,(.975,)),(.10,(.98,)),(.27,(.88,)),(.42,(.83,)),(.6,(.85,))])
    lb=lambda T,h:(-T*math.cos(rad(h)),T*math.sin(-rad(h)))                      # trunk leaning T degrees back against the run, for a body that faces heading h
    bd=Act([(-2.36,dict(P=(0,0,0),yaw=-42,twist=-24,pel=lb(6,-42),chest=lb(9,-66),head=(-4,44))),(-.80,dict(twist=-26,pel=lb(6,-42),chest=lb(10,-68))),(-.57,dict(yaw=-46,twist=-26,pel=lb(8,-46),chest=lb(13,-72))),(-.29,dict(yaw=-42,twist=-32,pel=lb(13,-42),chest=lb(20,-74))),(-.18,dict(yaw=-26,twist=-42,pel=lb(14,-26),chest=lb(24,-68))),(-.115,dict(yaw=-8,twist=-46,pel=lb(13,-8),chest=lb(25,-54),head=(-6,30))),(-.05,dict(yaw=8,twist=-22,pel=lb(8,8),chest=lb(16,-14),head=(-6,8))),(0,dict(yaw=14,twist=8,pel=lb(-2,14),chest=(3,-14),head=(-6,-10))),(.10,dict(yaw=20,twist=22,pel=(18,0),chest=(34,-8),head=(8,-16))),(.27,dict(yaw=26,twist=20,pel=(26,0),chest=(48,0),head=(16,-20))),(.45,dict(yaw=22,twist=14,pel=(20,0),chest=(38,0)))],at=(X,FY)); TR=0.
    def leg(ev,q,h,side):
        "ball x, ball y, heading, heel lift, height of one foot"
        for n,e in enumerate(ev):
            if e[0]<=q<=e[1]: u=(q-e[0])/(e[1]-e[0]); return e[2],e[3],e[4],52*sm(u,.45,1),0
            if n and ev[n-1][1]<q<e[0]:
                o=ev[n-1]; u=(q-o[1])/(e[0]-o[1]); u=u**.75 if side>0 and n==5 else u; v=u*u*(3-2*u)*.7+u*.3; return mixf(o[2],e[2],v),mixf(o[3],e[3],v)+side*math.sin(math.pi*u),mixf(o[4],e[4],v),mixf(52,0,sm(u,.45,1))+26*math.sin(math.pi*min(1,u*1.5))*(u<.667),h*math.sin(math.pi*u)**1.2
        return ev[-1][2],ev[-1][3],ev[-1][4],0,0
    AR_=track([(0,(-.525,-.13,-.075)),(.35,(-.42,-.20,.17)),(.62,(-.16,-.20,.44)),(1,(.24,-.34,.40))]); AF=track([(0,(.24,-.34,.40)),(.05,(.50,-.06,.24)),(.12,(.46,.16,-.16)),(.24,(.26,.26,-.40)),(.45,(.20,.20,-.48))]); AL_=track([(-2.4,(.46,-.26,-.02)),(-.29,(.50,-.22,.06)),(-.17,(.52,-.02,.10)),(-.10,(.40,.26,.06)),(-.04,(.08,.34,-.14)),(.02,(-.02,.22,-.26)),(.15,(-.20,.26,-.26)),(.45,(-.10,.30,-.36))])
    def body_(q):
        d=bd.pose(q); d=turn(d,(0,0,0),0,(float(PX(q)),0,float(PZ(q)[0]))); l=leg(EL,q,.20,.10); rr=leg(ER,q,.26,-.16)
        if -.115<=q<=.30: l=(EL[5][2],EL[5][3],EL[5][4],mixf(-16,0,sm(q,-.115,-.085))+48*sm(q,.12,.30),.05*(1-sm(q,-.115,-.085)))
        if -.29<=q<=.03: rr=(ER[4][2]+float(DR_(q)[0]),ER[4][3],mixf(-46,-4,sm(q,-.24,-.04)),mixf(0,74,sm(q,-.25,-.06)),0)
        elif .03<q<.27: u=(q-.03)/.24; rr=(mixf(ER[4][2]+.78,ER[5][2],u*u*(3-2*u)),-.08-.08*math.sin(math.pi*u),mixf(-4,4,u),mixf(74,8,sm(u,.45,1))+24*math.sin(math.pi*min(1,u*1.6)),.46*math.sin(math.pi*u)**.9)
        stand(d,0,X+l[0],FY+l[1],*l[2:]); stand(d,1,X+rr[0],FY+rr[1],*rr[2:]); hold(d,0,shoulder(d,0)+V3(AL_(q)),.8,.7); return d
    DR_=track([(-.17,(0,)),(-.11,(.20,)),(-.03,(.60,)),(0,(.74,)),(.05,(.80,))]); QJ=None; off_=lambda q:(lambda z:z[0]*.084+z[1]*.029)(whip(q)); trail=lambda q:shoulder(body_(q),1)+V3(AR_(0))+off_(q)
    def throw(q):
        nonlocal QJ
        if QJ is None: QJ=launch(trail,shoulder(body_(0),1)+V3(AR_(1))*.965+off_(0),v0,TR,.05,.14)
        d=body_(q); hold(d,1,shoulder(d,1)+V3(AR_(0)) if q<QJ[0] else QJ[1](q)-off_(q)+V3((0,-.10,.08))*math.sin(math.pi*min(1,max(0,(q-QJ[0])/(TR-QJ[0]))))**2 if q<=0 else shoulder(d,1)+V3(AF(q)),.9,.1 if q<.02 else .5); return d
    import mocap; jc=mocap.Clip('jav',(X-1.80,FY),1.,(3.72,.10)); throw=lambda q:jc.pose(q,stand)      # a real throw (3D recording); the left foot blocks 1.8 m behind the line
    ro=Act([(0,dict(P=(0,0,.86),pel=(12,0),chest=(22,0),head=(-4,0),aL=g(.1,.16),aR=g(-.18,-.16),sL=(20,40,18),sR=(20,40,18))),(.9,dict(P=(0,0,.86),chest=(16,0),head=(-10,0))),(1.35,dict(P=(0,0,.88),pel=(6,0),chest=(20,0),head=(4,0),sL=(-20,70,20),sR=(30,120,16))),(1.7,dict(P=(0,0,.91),pel=(-4,0),chest=(-10,0),twist=18,head=(-22,0),sL=(-30,95,22),sR=(150,30,16))),(3,dict(chest=(-7,0)))],at=(X-1.2,FY),face=-50); v0=V3((24,0,15.5)); D=V3((math.cos(rad(33)),0,math.sin(rad(33)))); U3=V3((-D.z,0,D.x))
    def jfing(D_,n_): F0=n_.cross(-D_); return F0*math.cos(rad(48))-D_*math.sin(rad(48))      # where the fingers point when the javelin D_ lies on palm n_ (tail at the thumb)
    def whip(q):
        "the recorded palm; the javelin lies across it, 28 degrees off the line of the fingers (measured), until it leaves"
        f1,n1=jc.hand(q); n0=(n1-D*n1.dot(D)).normalized(); F0=n0.cross(-D); f0=F0*math.sin(rad(28))-D*math.cos(rad(28)); b=sm(q,TR-.03,TR+.11); return f0.lerp(f1,b).normalized(),n0.lerp(n1,b).normalized()
    def f(t):
        k=cut(t,0,2,5,8); S.cheer(t,(.05,.5,.7,1)[k])
        if k==0: d=st.pose(t); h=head(d); p=h+d["Rc"]@V3((-.05,-.19,.10))+V3((.06,-.02,.04)); jx=V3((1,0,.10)).normalized(); jn=V3((-.10,.62,1)); jn=(jn-jx*jn.dot(jx)).normalized(); palm(d,1,p,jfing(jx,jn),jn,gap=.031,out=.3,down=2.5,reach=.092); jf=jfing(jx,jn); jf=(jf-jn*jf.dot(jn)).normalized(); aimj(d['wrist'][1]+jf*.084+jn*.029,jx); hshape(d,1,jav=1); H.show(d,look=(-.0,.05),mood={'blink':sm(t,.6,.68)-sm(t,.74,.86)}); S.light(h,(2.4,2.2,1),k=140,r=420); S.shoot(h+V3((2.05-.12*t,1.05,.04)),h+V3((.02,-.06,.03)),92,h+V3((.05,-.03,.02)),2.8)
        elif k==1:
            u=t-2; T1=1.40; q=-.41-(T1-u) if u<T1 else -.41+(u-T1)/1.9; d=throw(q); w=sm(q,-.12,0); hshape(d,0,blade=.7*(1-w),fist=.8*w); f_,n_=whip(q); r2=sm(q,TR-.005,TR+.04); hshape(d,1,jav=1-r2,flick=r2*(1-sm(q,.22,.40))); d['grip']={**d['grip'],1:(tuple(f_),tuple(n_),1-sm(q,TR+.14,TR+.34))}
            if q<TR: aimj(d['wrist'][1]+f_*.084+n_*.029,D)
            else: e2=throw(TR); f2,n2=whip(TR); aimj(e2['wrist'][1]+f2*.084+n2*.029+v0*q-V3((0,0,4.905*q*q)),D)
            H.show(d,mood={'pain':.5*sm(q,-.4,-.2),'shout':sm(q,-.12,.02)}); x=d['P'].x; S.light((x,FY,1.4)); S.shoot((x+3.6+.3*u,FY-4.9,.7),(x+.25,FY,1.28),47,d['P'],2.8)
        elif k==2: u=(t-5); s_=.15+u*.55; p=V3((X,FY,2.0))+V3((24*s_,0,15.5*s_-4.9*s_*s_)); v=V3((24,0,15.5-9.8*s_)); H.show(ro.pose(0)); aimj(p,v); S.light(p,(0,-4,1.5),(-2,3,1),160,420); S.shoot(p+V3((-3.4+.5*u,-3.4,-.5)),p+V3((.35,0,.05)),40,p,2.8)
        else: u=t-8; d=ro.pose(u); w=sm(u,1.4,1.7); J.location=(0,0,-9); H.show(d,mood={'open':.25*(1-w),'shout':w,'pain':.35*w}); h=head(d); S.light(h,(2.6,-2.4,1.3)); S.shoot((X+1.1-.1*u,FY-3.3,.75),(X-1.2,FY,1.42),50,h,2.8)
    return f
# ================================================================ 10 1500 m
@scene(24)
def s10():
    S=Stadium(x=(-52,128)); H=hero(); Y=younger(); Rv=[(rival(i),yy) for i,yy in ((0,.35),(3,1.15),(2,-.35))]; quad('fin',99.95,100.05,-4.88,4.88,.005,FIN); C=confetti(); GH=Ghost(Y); grn=rain(620,w=.62,th=.55); wt=bpy.data.materials['track']
    a=[run(8,.1,6.3,1.7,.45,5,-.2)]+[run(9.7+1.0*i,.3*i+.2,6.3,1.66+.03*i,.45,5,yy) for i,(_,yy) in enumerate(Rv)]; b=run(24,.1,6.9,1.72,.6,9,-.45); vy=lambda t:6.9-.62*sm(t,1,6); by=run(26.0,.35,vy,1.70,.6,9,.55); c=[run(95.6,.1,lambda t:7.2-4.4*sm(t,1.0,3.8),lambda t:1.75-.6*sm(t,1.0,3.8),lambda t:.65-.6*sm(t,1.0,3.6),9,0)]+[run(90.2-i,.3*i,6.6,1.7,.55,5,yy) for i,(_,yy) in enumerate(Rv)]
    W=106.; fa=Act([(0,dict(P=(0,0,.965),pel=(4,0),chest=(6,0),head=(-6,0),aL=g(.05,.12),aR=g(-.2,-.12,10),sL=(20,30,18),sR=(20,30,18))),(.24,dict(P=(-.005,0,.955),aR=(-.02,-.13,.20),pR=14)),(.50,dict(P=(-.04,0,.875),aR=g(.12,-.15),pR=0)),(.76,dict(P=(-.16,0,.60),pel=(-8,0),chest=(4,0),head=(0,0),sL=(30,30,30),sR=(30,30,30))),(1.10,dict(P=(-.42,0,.16),pel=(-44,0),chest=(-26,0),head=(-16,0),aL=g(.05,.12),aR=g(.12,-.15),sL=(-10,10,36),sR=(-10,10,36))),(1.45,dict(P=(-.44,0,.125),pel=(-88,0),chest=(-86,0),head=(-95,0),sL=(20,60,40),sR=(-9,8,56))),(2.6,dict(chest=(-83,0))),(4,dict(chest=(-87,0),head=(-94,0)))],at=(W,0),face=-150)
    base=dict(at=(W,0),face=-150)
    up=Act([(0,dict(P=(-.44,0,.108),pel=(-70,0),chest=(-62,0),head=(-44,0),aL=g(.05,.12),aR=g(.12,-.15),sL=(30,20,30),sR=(70,10,10))),(1.2,dict(P=(-.44,0,.112),pel=(-44,0),chest=(-34,0),head=(-20,0))),(2.2,dict(P=(-.06,0,.55),pel=(6,0),chest=(24,0),head=(-4,0),sL=(20,30,20))),(3.0,dict(P=(.08,0,1.0),pel=(2,0),chest=(2,0),head=(2,0))),(4.0,dict(P=(.09,.022,.998))),(5,dict(P=(.075,-.012,1.0),chest=(4,0)))],**base)
    he=Act([(0,dict(P=(0,0,.86),pel=(12,0),chest=(26,0),head=(24,0),aL=g(-.05,.17),aR=g(.12,-.17),sL=(10,30,12))),(.8,dict(P=(.02,0,.70),pel=(46,0),chest=(70,0),head=(34,0))),(1.2,dict(P=(.0,0,.70),pel=(44,0),chest=(66,0),head=(30,0))),(2.2,dict(P=(-.14,0,.82),pel=(6,0),chest=(12,0),head=(16,0))),(3.0,dict(P=(-.04,0,.995),pel=(2,0),chest=(4,0),head=(4,0))),(4.0,dict(P=(-.055,-.022,.993))),(5,dict(P=(-.035,.012,.995)))],at=(W-.74,-.42),face=30)
    off=lambda R:R.show(turn(D0p,(0,0,0),0,(0,-70,0))); D0p=Act([(0,{})]).pose(0)
    def f(t):
        k=cut(t,0,4,11,15,19); S.cheer(t,(.6,.5,1,1,.9)[k]); 
        if k!=1: off(Y); grn(0,(0,-300))
        if k==0: D=[q.pose(t) for q in a]; [R.show(d) for (R,_),d in zip(Rv,D[1:])]; d=lean(D[0],4); H.show(d,mood={'pain':.7,'open':.35+.2*math.sin(t*8)}); x=d['P'].x; S.light((x+.5,0,1.3)); S.shoot((x+4.4-.3*t,-4.2,1.0),(x+1.0,.1,1.12),42,head(d),2.8)
        elif k==1:
            u=t-4; [off(R) for R,_ in Rv]; d=lean(b.pose(u),3); e=by.pose(u); w=sm(u,2.6,3.4)*(1-sm(u,5.2,5.9)); d['Rh']=Matrix.Rotation(rad(48*w),3,'Z')@d['Rh']; e['Rh']=Matrix.Rotation(rad(-34*w),3,'Z')@e['Rh']; H.show(d,look=(.25*w,0),mood={'pain':.6*(1-sm(u,3,5)),'open':.35,'joy':.5*sm(u,4.6,5.6)}); Y.show(e,look=(-.2*w,0),mood={'sad':.5,'open':.2}); GH(1.05-1.1*sm(u,5.0,6.8)); grn(t,(e['P'].x+.1,e['P'].y if u<6.3 else -300)); x=(d['P'].x*.6+e['P'].x*.4); u>6.5 and off(Y); S.light((x,0,1.4),(3.2,-3,2.0),(-1.6,3.2,2.2),230,620); S.shoot((x+3.7-.2*u,-2.9+.15*u,1.40),(x+.15,.05,1.32),50,head(d),2.8)
        elif k==2: u=t-11; D=[q.pose(u) for q in c]; [R.show(d) for (R,_),d in zip(Rv,D[1:])]; d=D[0]; q=dict(d,wrist=[*d['wrist']],elbow=[*d['elbow']]); [arm(q,i,146+3*math.sin(u*7+i),11,50,-.2) for i in (0,1)]; w=sm(u,.35,1.1); d=mix(d,lean(q,-12),w); H.show(d,mood={'shout':w,'joy':.6*w,'blink':.8*w,'pain':.6*(1-w)}); x=d['P'].x; C.fall(u,(x+1,0,0)); S.light((x,0,1.5),(4,-2.6,1.8)); S.shoot((x+5.2-.3*u,-1.1,1.0),(x,.05,1.30),46,head(d),2.8)
        elif k==3:
            u=t-15; [off(R) for R,_ in Rv]; d=fa.pose(u); b_=.5+.5*math.sin(u*6); z=sm(u,1.2,1.6); d['Rc']=Matrix.Rotation(rad(-3.2*b_*z),3,d['Rc']@V3((0,1,0)))@d['Rc']; c_=shoulder_mid(d)+d['Rc']@V3((.135+.012*b_,.02,-.20)); palm(d,0,c_,d['Rc']@V3((0,-1,.25)),d['Rc']@V3((-1,0,0)),sm(u,1.2,1.75),.03,.8,.2); hshape(d,0,blade=.4*z)
            H.show(d,mood={'open':.3+.35*b_,'blink':sm(u,1.3,1.6),'joy':.7*sm(u,2.2,3.2)}); C.fall(u+4,(W,0,0)); p=d['P']; S.light((W-.6,0,.6),(-2.4,-3.2,2.6)); S.shoot((W-1.0,-3.9+.15*u,1.05),(W-.15+.25*sm(u,.6,1.5),0,mixf(1.0,.28,sm(u,.5,1.4))),42,head(d),2.8)
        else:
            u=t-19; d=up.pose(u); e=he.pose(u); m=(shoulder(d,1)+shoulder(e,1))/2+V3((0,0,-.10)); w=sm(u,.1,.85); br_=math.sin(u*4.2)
            for z,k_ in ((d,1.6),(e,.8)): z['Rc']=Matrix.Rotation(rad(-k_*br_),3,z['Rc']@V3((0,1,0)))@z['Rc']
            gl=1-sm(u,1.2,1.75)
            if gl>0: bk=Matrix.Rotation(rad(-150),3,'Z'); gp=V3((W,0,0))+bk@V3((*PROP[:2],0)); gp.z=.0; pf_=gp-shoulder(d,0); pf_.z=0; palm(d,0,gp,bk@V3((*PROP[2:4],0)),(0,0,-1),gl*sm(u,-.2,.35),.03,*PROP[4:])      # he props himself up on the other hand
            for z in (d,e):                                      # palm against palm, thumbs up, fingers round the other hand
                f_=m-shoulder(z,1); f_.z=0; f_=f_.normalized()+V3((0,0,.12)); palm(z,1,m,f_,V3((0,0,1)).cross(f_),w,.024,.6,.6,.080); hshape(z,1,grip=.5*w)
            v=sm(u,3.1,3.9); 
            if v>0: sq=shoulder(d,1); f_=sq-shoulder(e,0); f_.z=0; f_.normalize(); hshape(e,0,knee=.45*v); palm(e,0,sq+f_*.0+V3((0,0,.078+.10*math.sin(math.pi*v))),f_+V3((0,0,-.18)),f_*-.15+V3((0,0,-1)),v,.026,.8,.2)      # hand on the shoulder: it comes from above and rests on top
            Rv[0][0].show(e); off(Rv[1][0]); off(Rv[2][0]); H.show(d,mood={'joy':.5+.5*sm(u,2.4,3.4),'open':.25*(1-sm(u,2,3)),'blink':(1-sm(u,.5,.9))}); C.fall(u+8,(W,0,0)); S.light((W-.6,-.3,1.1),(-1.0,-3.8,2.0),(1.5,3.4,2.4)); S.shoot((W-1.2+.25*u,-4.6,1.0),(W-.55,-.2,mixf(.72,1.12,sm(u,1.4,3))),44,head(d),2.8)
    return f
@scene(5)
def s11():
    # the same picture as the silver medal in the rain, four years later: dry, gold, and he smiles
    S=Stadium(x=(30,126)); H=hero(); C=confetti(200); md=medal((1.0,.76,.34))
    st=Act([(0,dict(head=(16,0),chest=(5,0))),(1.0,{}),(2.2,dict(head=(0,4),chest=(-2,0))),(5,dict(head=(-5,8),chest=(-3,0)))],at=(80,0),face=-75)
    def f(t):
        d=st.pose(t); md(d); S.cheer(t,1); H.show(d,look=(0,-.2*(1-sm(t,1.2,1.8))),mood={'joy':sm(t,1.7,3.0),'blink':(1-sm(t,.7,.9))+sm(t,3.7,3.78)-sm(t,3.82,3.94)})
        h=head(d); C.fall(t+5,(80.5,0,0)); S.light(h,(1.2,-3.4,1.5),(-2.4,2.8,1.8),165,560); s=sm(t,0,1.6)*.40; S.shoot(h+V3((.95+.5*s,-2.75-.16*t,-.02)),h+V3((s,.1*s,-.19)),88,h+V3((.03,-.08,0)),3.2)
    return f
if __name__=='__main__':
    n,out,W_,H_,spp,fr=sys.argv[1:7]; sec,mk=SCENES[n]; os.makedirs(out,exist_ok=True); t0=time.time(); f=mk(); quality(int(W_),int(H_),int(spp));
    if int(spp)<12:                      # same picture, a third less time: two bounces, and the lamps' visible glass does not send out extra light rays
        sc.cycles.max_bounces=2; sc.cycles.adaptive_threshold=.06
        for m in bpy.data.materials:
            if m.name.startswith(('floodlight','strip','far')): m.cycles.emission_sampling='NONE'
    pass; print(n,'built',round(time.time()-t0,1),flush=True)
    r,st=(fr.split('/')+['1'])[:2]; a_,b_=(r.split('-')+[r])[:2] if '-' in r else (r,r); b_=min(int(b_),sec*FPS)
    for i in ([int(q) for q in os.environ['ONLY'].split(',')] if os.environ.get('ONLY') else range(int(a_),b_+1,int(st))):
        p=f'{out}/{n}_{i:04d}.jpg'
        if os.path.exists(p): continue
        t0=time.time(); human_now(n,i-1); f((i-1)/FPS); sc.cycles.seed=i; sc.render.filepath=p+'.part.jpg'; bpy.ops.render.render(write_still=True); os.replace(p+'.part.jpg',p); print('FRAME',n,i,round(time.time()-t0,1),flush=True)
    print('DONE',n,flush=True)
