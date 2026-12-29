"""A jointed athlete skeleton for Blender, with inverse kinematics (IK) on legs and arms, and a runner whose feet never slide.
Bones: pelvis, spine, chest, head, thigh/shin/foot and upper arm/forearm on each side.
Controls: ankle, knee, wrist, elbow. Move a control and the limb bends to reach it."""
import bpy, math, json, os
from mathutils import Vector, Matrix
rad=math.radians
THIGH=SHIN=.45; UPARM,FOREARM=.30,.265; TORSO=.55; BALL=(.13,.056)      # ball of the foot: ahead of and below the ankle
def sm(t,a,b): u=max(0,min(1,(t-a)/(b-a))); return u*u*(3-2*u)
def mixf(a,b,u): return a+(b-a)*u
def rot(lean,yaw=0,roll=0): return Matrix.Rotation(yaw,3,'Z')@Matrix.Rotation(rad(lean),3,'Y')@Matrix.Rotation(roll,3,'X')
def foot_off(pitch):
    "ankle position seen from the ball of the foot; pitch = heel lift in degrees"
    a=rad(pitch); return Vector((-BALL[0]*math.cos(a)+BALL[1]*math.sin(a),0,BALL[0]*math.sin(a)+BALL[1]*math.cos(a)))
class Rig:
    def __init__(s,name):
        arm=bpy.data.armatures.new(name); s.o=bpy.data.objects.new(name,arm); bpy.context.scene.collection.objects.link(s.o); bpy.context.view_layer.objects.active=s.o
        bpy.ops.object.mode_set(mode='EDIT'); E=arm.edit_bones; P=Vector((0,0,1)); up=Vector((0,0,1)); s.P0=P
        def b(n,h,t,par=None,conn=False):
            e=E.new(n); e.head=h; e.tail=t; e.roll=0
            if par: e.parent=E[par]; e.use_connect=conn
        b('pelvis',P,P+up*.12); b('chest',P+up*.30,P+up*TORSO); b('head',P+up*(TORSO+.09),P+up*(TORSO+.30)); b('spine',P+up*.12,P+up*.30,'pelvis')
        for q,y in (('L',1),('R',-1)):
            h=P+Vector((0,.09*y,-.04)); k=h+Vector((.03,0,-.449)); a=k+Vector((-.03,0,-.449)); b('thigh.'+q,h,h+(k-h).normalized()*THIGH,'pelvis'); k=E['thigh.'+q].tail.copy(); b('shin.'+q,k,k+(a-k).normalized()*SHIN,'thigh.'+q,True); a=E['shin.'+q].tail.copy()
            b('foot.'+q,a,a+Vector((BALL[0],0,-BALL[1])))
            sh=P+Vector((0,.198*y,.468)); el=sh+Vector((-.03,0,-1)).normalized()*UPARM; w=el+Vector((.03,0,-1)).normalized()*FOREARM; b('upperarm.'+q,sh,el,'chest'); b('forearm.'+q,el,w,'upperarm.'+q,True)
            for n,p in (('ankle',a),('knee',k+Vector((.5,0,0))),('wrist',w),('elbow',el-Vector((.5,0,0)))): b(n+'.'+q,p,p+up*.08)
        s.rest={e.name:e.matrix.copy() for e in E}; bpy.ops.object.mode_set(mode='OBJECT'); pb=s.pb=s.o.pose.bones
        for x in pb: x.rotation_mode='QUATERNION'
        c=pb['spine'].constraints.new('STRETCH_TO'); c.target=s.o; c.subtarget='chest'
        for q in 'LR':
            for bone,t,pole in (('shin.','ankle.','knee.'),('forearm.','wrist.','elbow.')):
                c=pb[bone+q].constraints.new('IK'); c.target=s.o; c.subtarget=t+q; c.pole_target=s.o; c.pole_subtarget=pole+q; c.chain_count=2; c.use_stretch=False; c.iterations=200
                best=None                                   # find the pole angle that bends the joint toward its control
                for ang in (-90,0,90,180):
                    c.pole_angle=rad(ang); pb[t+q].matrix=Matrix.Translation(Vector((0,.1 if q=='L' else -.1,.35)) if t=='ankle.' else Vector((.05,.2 if q=='L' else -.2,1.10)))@s.rest[t+q].to_3x3().to_4x4(); bpy.context.view_layer.update()
                    d=(pb[bone+q].head-pb[pole+q].head).length
                    if best is None or d<best[0]: best=(d,ang)
                c.pole_angle=rad(best[1])
        for x in pb: x.matrix_basis=Matrix()
        bpy.context.view_layer.update()
    def attach(s,obj,bone,M):
        "fix a body part to a bone; M = where it sits while standing in the rest pose"
        obj.parent=s.o; obj.parent_type='BONE'; obj.parent_bone=bone; bpy.context.view_layer.update(); obj.matrix_world=M
    def set(s,d,frame=None):
        P,Rp,Rc,Rh=d['P'],d['Rp'],d['Rc'],d['Rh']; up=(Rp@Vector((0,0,1))).lerp(Rc@Vector((0,0,1)),.5).normalized(); s.N=N=P+up*TORSO; s.d=d
        def put(n,p,R=None): s.pb[n].matrix=Matrix.Translation(p)@((R.to_4x4() if R else Matrix())@s.rest[n].to_3x3().to_4x4())
        put('pelvis',P,Rp); cu=Rc@Vector((0,0,1)); put('chest',N-cu*.25,Rc); hu=Rh@Vector((0,0,1)); s.nk=N+(cu+hu)*.045; put('head',s.nk,Rh); s.hc=s.nk+hu*.098+(Rh@Vector((1,0,0)))*.022
        for i,q in enumerate('LR'):
            for n in ('ankle','knee','wrist','elbow'): put(n+'.'+q,d[n][i])
            Q=Matrix.Rotation(d.get('fyaw',(0,0))[i],3,'Z')@Matrix.Rotation(rad(d['pitch'][i]),3,'Y'); fo=(d.get('foot') or (None,None))[i]
            if fo:                                             # free foot in the air: where the toes point, where the instep looks, weight
                u=Vector(fo[1]).normalized(); f=Vector(fo[0]); f=(f-u*f.dot(u)).normalized(); Q=Q.to_quaternion().slerp(Matrix((f,u.cross(f),u)).transposed().to_quaternion(),fo[2]).to_matrix()
            s.pb['foot.'+q].matrix=Matrix.Translation(d['ankle'][i])@Q.to_4x4()@s.rest['foot.'+q].to_3x3().to_4x4()
        if frame is not None:
            for n in ('pelvis','chest','head',*(a+'.'+q for q in 'LR' for a in ('ankle','knee','wrist','elbow','foot'))): s.pb[n].keyframe_insert('location',frame=frame); s.pb[n].keyframe_insert('rotation_quaternion',frame=frame)
    def joints(s):
        "real joint positions after Blender has solved the skeleton"
        p=s.pb; o=[s.d['P'],s.N,s.d['Rh']@Vector((1,0,0)),s.d['Rh']@Vector((0,0,1))]
        for q in 'LR': o+=[p['thigh.'+q].head,p['shin.'+q].head,p['shin.'+q].tail,p['foot.'+q].tail]
        for q in 'LR': o+=[p['upperarm.'+q].head,p['forearm.'+q].head,p['forearm.'+q].tail]
        return [Vector(v) for v in o]
def fk_arm(d,i,s,e,ab,inward=.4):
    "arm from angles: s shoulder swing (forward +), e elbow bend, ab outward"
    y=1 if i==0 else -1; Rc=d['Rc']; D=lambda g,a: Vector((math.sin(rad(g))*math.cos(rad(a)),math.sin(rad(a)),-math.cos(rad(g))*math.cos(rad(a))))
    yaw=Matrix.Rotation(math.atan2((Rc@Vector((0,1,0))).y,(Rc@Vector((0,1,0))).x)-math.pi/2,3,'Z'); up=((d['Rp']@Vector((0,0,1))).lerp(Rc@Vector((0,0,1)),.5)).normalized()
    sh=d['P']+up*TORSO-Rc@Vector((0,0,1))*.25+Rc@Vector((0,.198*y,.168)); el=sh+yaw@D(s,ab*y)*UPARM; wr=el+yaw@D(s+e,-ab*y*inward)*FOREARM
    d['wrist'][i]=wr; m=(sh+wr)/2; d['elbow'][i]=m+(el-m).normalized()*.6
# ---- one full stride in swing: (share of swing, ankle ahead of hips, ankle height, heel lift in degrees). Knee drive and heel recovery of a sprinter
SWING=[(0,-.55,.17,55),(.12,-.60,.40,78),(.27,-.33,.60,98),(.43,.06,.57,62),(.60,.40,.50,22),(.76,.60,.34,2),(.90,.54,.16,-4),(1,.27,.085,6)]
def spline(K,u):
    n=len(K); i=max(0,min(n-2,next((j for j in range(n-1) if u<=K[j+1][0]),n-2))); a,b=K[i],K[i+1]; h=b[0]-a[0]; w=(u-a[0])/h; out=[]
    for c in range(1,4):
        sl=lambda j:(K[min(n-1,j+1)][c]-K[max(0,j-1)][c])/(K[min(n-1,j+1)][0]-K[max(0,j-1)][0])
        out.append((2*w**3-3*w*w+1)*a[c]+(w**3-2*w*w+w)*h*sl(i)+(-2*w**3+3*w*w)*b[c]+(w**3-w*w)*h*sl(i+1))
    return out
class Runner:
    hand='run'                                   # runner's soft fist; sprinters may use 'blade'
    """speed(t) in m/s, cadence(t) strides per second, effort(t) 1 sprint .. 0 jog.
    Every footfall is planned first; the foot then stays on that exact spot until it leaves the ground."""
    HZ=960
    def __init__(s,x0,phase,speed,cadence,effort,T,y=0):
        s.y=y; s.T0=-.8; n=int((T+1.6)*s.HZ); s.X=[0]; s.F=[0]; s.effort=effort; s.cad=cadence; s.speed=speed
        for i in range(n):
            t=s.T0+i/s.HZ; s.X.append(s.X[-1]+speed(t)/s.HZ); s.F.append(s.F[-1]+cadence(t)/s.HZ)
        x,f=s.at(s.X,0),s.at(s.F,0); s.X=[a-x+x0 for a in s.X]; s.F=[a-f+phase+4 for a in s.F]; s.ev=[]
        for off in (0,.5):                                     # footfalls of left, right
            L=[]; i=0; k=math.ceil(s.F[0]+off)
            while True:
                i=next((j for j in range(i,len(s.F)) if s.F[j]+off>=k),None)
                if i is None: break
                td=s.T0+i/s.HZ; b=s.beta(td); to=td+b/cadence(td); L.append((td,to,s.at(s.X,(td+to)/2)-.04)); k+=1
            s.ev.append(L)
    def at(s,A,t): u=(t-s.T0)*s.HZ; i=max(0,min(len(A)-2,int(u))); return A[i]+(A[i+1]-A[i])*(u-i)
    REACH=.86                                    # metres the body travels over one planted foot
    def beta(s,t): return max(.15,min(.40,s.REACH*s.cad(t)/max(.5,s.speed(t))))
    # the free leg from toe-off (0) to landing (1): time, thigh angle (forward +), knee angle; sprint, 1500 m pace, jog
    LEG=[(1.,[(0,-23,156),(.12,-20,118),(.25,-6,72),(.40,26,44),(.55,54,54),(.68,65,86),(.80,58,122),(.90,43,148),(1,30,153)]),(.5,[(0,-24,158),(.12,-21,122),(.25,-9,86),(.40,14,66),(.55,38,72),(.69,51,98),(.82,46,130),(.92,34,150),(1,26,155)]),(0.,[(0,-20,158),(.14,-16,126),(.28,-4,102),(.44,12,94),(.60,26,102),(.75,30,126),(.90,24,150),(1,20,156)])]
    def leg(s,u,e):
        "ankle seen from the hip joint, and heel lift"
        L=s.LEG; e=max(0,min(1,e)); (e1,A),(e0,B)=(L[0],L[1]) if e>=.5 else (L[1],L[2]); w=(e-e0)/(e1-e0); f=lambda K:spline([(k[0],k[1],k[2],0) for k in K],u); q=[mixf(y,x,w) for x,y in zip(f(A),f(B))]; th,kn=q[0],min(176,q[1]); ph=180-kn-th
        return THIGH*math.sin(rad(th))-SHIN*math.sin(rad(ph)),-THIGH*math.cos(rad(th))-SHIN*math.cos(rad(ph)),ph+mixf(16,-4,sm(u,0,.5))
    def height(s,t): e=s.effort(t); return mixf(.955,.988,min(1,e*2))-mixf(.026,.020,e)*math.cos(4*math.pi*(s.at(s.F,t)-s.beta(t)/2))
    def hipat(s,t): return Vector((s.at(s.X,t),0,s.height(t)-.04))
    def stance(s,ev,t):
        "planted foot: lands on the forefoot, sinks to the heel, rolls off over the ball; the heel comes up as far as the leg needs"
        u=max(0,min(1,(t-ev[0])/(ev[1]-ev[0]))); e=s.effort(t); p=4+mixf(3,13,e)*(1-sm(u,0,.32))+mixf(42,54,e)*sm(u,.45,1); h=s.hipat(t)
        for q in range(70):
            a=Vector((ev[2],0,.017+.018*sm(p,15,55)))+foot_off(p)
            if (a-h).length<=.886 or p>=75: break
            p+=1
        return a,p
    def foot(s,i,t):
        y=Vector((0,s.y+(.045 if i==0 else -.045),0))
        for k,ev in enumerate(s.ev[i][:-1]):
            nx=s.ev[i][k+1]
            if ev[0]<=t<ev[1]: a,p=s.stance(ev,t); return a+y,p,ev[2]
            if ev[1]<=t<nx[0]:
                u=(t-ev[1])/(nx[0]-ev[1]); F=lambda w,T:(lambda r:(s.hipat(T)+Vector((r[0],0,r[1])),r[2]))(s.leg(w,s.effort(T))); a,p=F(u,t); a0,p0=s.stance(ev,ev[1]); a1,p1=s.stance(nx,nx[0]); r0,q0=F(0,ev[1]); r1,q1=F(1,nx[0]); w0,w1=max(0,1-u/.55)**2*(1+2*u/.55),max(0,(u-.55)/.45)**2*(3-2*(u-.55)/.45)
                return a+(a0-r0)*w0+(a1-r1)*w1+y,p+(p0-q0)*w0+(p1-q1)*w1,None
    inn=.9; bk=0.                                # bk 1 = out of the blocks: the arm behind goes up to shoulder height and opens (A. Eaton, M. Boling)
    real=True; ARMS=None
    def swing(s,d,i,f,b,e):
        """arm swing measured on real athletes with 3D cameras (AthleticsPose, Suzuki et al. 2025, CC BY-NC-SA 4.0), see arms.json"""
        if Runner.ARMS is None: Runner.ARMS=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'arms.json')))
        ph=(f+(0 if i==0 else .5)-(b+(1-b)*.68))%1*40; j=int(ph)%40; w=ph-int(ph); q=sm(e,.45,1); T=lambda k:[mixf(mixf(s.ARMS['running'][j][k+c],s.ARMS['running'][(j+1)%40][k+c],w),mixf(s.ARMS['sprint'][j][k+c],s.ARMS['sprint'][(j+1)%40][k+c],w),q) for c in range(3)]
        y=1-2*i; Rc=d['Rc']; up0=((d['Rp']@Vector((0,0,1))).lerp(Rc@Vector((0,0,1)),.5)).normalized(); SH=lambda z:d['P']+up0*TORSO-Rc@Vector((0,0,1))*.25+Rc@Vector((0,.198*z,.168)); up=((SH(1)+SH(-1))/2-(d['P']+d['Rp']@Vector((0,0,-.04)))).normalized(); l=SH(1)-SH(-1); l=(l-up*l.dot(up)).normalized(); fw=l.cross(up); D=lambda v:(fw*v[0]+l*(v[1]*y)+up*v[2]).normalized()
        el=SH(y)+D(T(0))*UPARM; wr=el+D(T(3))*FOREARM; d['wrist'][i]=wr; m=(SH(y)+wr)/2; d['elbow'][i]=m+(el-m).normalized()*.6; d['meas']=[1,1]
    def pose(s,t,arm=1):
        e=s.effort(t); f=s.at(s.F,t); b=s.beta(t); L=lambda p:math.cos(2*math.pi*(p-.70)); l=L(f); x=s.at(s.X,t); mid=b/2
        P=Vector((x,s.y,s.height(t)))
        twist=l*mixf(5,9,e); d=dict(P=P,Rp=rot(mixf(3,8,e),rad(-twist),rad(3*math.sin(2*math.pi*(f-mid)))),Rc=rot(mixf(2,7,e),rad(twist*1.25)),Rh=rot(mixf(0,3,e),0),ankle=[0,0],knee=[0,0],wrist=[0,0],elbow=[0,0],pitch=[0,0],plant=[None,None],open=.35*e+.15,blink=0)
        for i in (0,1):
            a,p,pl=s.foot(i,t); hip=P+d['Rp']@Vector((0,.09*(1-2*i),-.04)); r=a-hip
            if r.length>.893:                                  # leg fully stretched: lift the heel a little more, never drag the foot
                if pl is None: a=hip+r*(.893/r.length)
                else:
                    p0,a0=p,a
                    for q in range(60):
                        p+=1; a=Vector((pl,a.y,.017+.018*sm(p,15,55)))+foot_off(p)
                        if (a-hip).length<=.893 or p>=80: break
                    if (a-hip).length>.893: p=max(p0,min(p,80)); a=hip+(a-hip)*(.893/(a-hip).length); pl=None      # out of reach: the toe has left the ground
            d['ankle'][i]=a; d['pitch'][i]=p; d['plant'][i]=pl; m=(hip+a)/2; v=(a-hip).normalized(); fwd=Vector((-v.z,0,v.x)); d['knee'][i]=m+fwd*.8+Vector((0,.03*(1-2*i),0))
            c=l*(1-2*i); s.swing(d,i,f,b,e) if s.real else fk_arm(d,i,-14-arm*mixf(24,54,e)*c,92-16*c,mixf(12,10,e),s.inn if c<0 else .2)
        d['hands']=[{s.hand:1},{s.hand:1}]
        return d
def set_position(line,y,look,breath=0):
    "crouched on the start line: hands down, hips high"
    P=Vector((line-.497,y,.804+.002*breath)); d=dict(P=P,Rp=rot(101,0),Rc=rot(103.5+.5*breath,0),Rh=rot(look,0),ankle=[0,0],knee=[0,0],wrist=[0,0],elbow=[0,0],pitch=[34,58],plant=[None,None],open=.08+.06*breath,blink=0)
    for i,bx in enumerate((-.62,-1.02)):
        s=1-2*i; d['ankle'][i]=Vector((line+bx,y+.09*s,.05))+foot_off(d['pitch'][i]); hip=P+Vector((0,.09*s,0)); m=(hip+d['ankle'][i])/2; d['knee'][i]=m+Vector((.8,.04*s,-.25)); d['wrist'][i]=Vector((line-.113,y+.232*s,.1605)); d['elbow'][i]=Vector((line-.45,y+.40*s,.40))
    d['hands']=[{'bridge':1},{'bridge':1}]; d['grip']={i:((.262,.72*(1-2*i),-.643),(-.66,-.352*(1-2*i),-.663),1) for i in (0,1)}      # fingers outward, thumb inward: an arch behind the line (calculated, see SHAPES bridge)
    return d
