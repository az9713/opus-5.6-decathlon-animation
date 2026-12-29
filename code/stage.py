"""The invented stadium at night: track, field, crowd made of real human figures, floodlights. No rings, logos or lettering.
Track runs along +X; the main stand is at +Y; the field (jumps, throws) is at -Y."""
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
from athlete_bl import mat, nodes, mesh, refine, co
from human import Human, SI, wsum
from rig import *
s=bpy.context.scene; rad=math.radians
def surf(n,a,c,scale,rough,bump,fine=60):
    m=mat(n,a,rough); N,L,p=nodes(m); t=N.new('ShaderNodeTexCoord'); x=N.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=scale; x.inputs['Detail'].default_value=8; L(t.outputs['Object'],x.inputs['Vector']); r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.35; e[1].position=.65; e[0].color=(*a,1); e[1].color=(*c,1); L(x.outputs[0],r.inputs[0]); L(r.outputs[0],p.inputs['Base Color'])
    v=N.new('ShaderNodeTexNoise'); v.inputs['Scale'].default_value=fine; L(t.outputs['Object'],v.inputs['Vector']); b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.6; b.inputs['Distance'].default_value=bump; L(v.outputs[0],b.inputs['Height']); L(b.outputs[0],p.inputs['Normal']); return m
def quad(n,x0,x1,y0,y1,z,m): return mesh(n,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],m)
def box(n,c,d,m,rot=None):
    v=[Vector((a*d[0]/2,b*d[1]/2,e*d[2]/2)) for a in(-1,1) for b in(-1,1) for e in(-1,1)]; v=[(rot@p if rot else p)+Vector(c) for p in v]
    o=mesh(n,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m); o.data.polygons.foreach_set('use_smooth',np.zeros(6,bool)); return o
def tube(n,pts,r,m,res=4):
    cu=bpy.data.curves.new(n,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=res; cu.use_fill_caps=True; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for q,p in zip(sp.points,pts): q.co=(*p,1)
    o=bpy.data.objects.new(n,cu); s.collection.objects.link(o); cu.materials.append(m); return o
def move_tube(o,pts):
    for q,p in zip(o.data.splines[0].points,pts): q.co=(*p,1)
def lamp(loc,aim,e,c,size,name='lamp'):
    l=bpy.data.lights.new(name,'AREA'); l.energy=e; l.size=size; l.color=c; o=bpy.data.objects.new(name,l); s.collection.objects.link(o); put(o,loc,aim); return o
def put(o,loc,aim): o.location=loc; o.rotation_mode='QUATERNION'; o.rotation_quaternion=(Vector(aim)-Vector(loc)).to_track_quat('-Z','Y')
WHITE=mat('paint',(.8,.8,.8),.6); STEEL=mat('steel',(.5,.5,.52),.3,.8)
def people(n=9,seed=3):
    "small set of spectators; every copy gets its own shirt colour from Cycles"
    rnd=random.Random(seed); H=Human(muscle=.1); rg=Rig('crowd'); out=[]; hair=H.V[:,2]; ex=H.eye['L']
    sk=mat('c skin',(.5,.3,.2),.6); N,L,p=nodes(sk); oi=N.new('ShaderNodeObjectInfo'); r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=(.05,.025,.015,1); e[1].color=(.62,.38,.26,1); L(oi.outputs['Random'],r.inputs[0]); L(r.outputs[0],p.inputs['Base Color'])
    sh=mat('c shirt',(.3,.3,.3),.8); N,L,p=nodes(sh); oi=N.new('ShaderNodeObjectInfo'); w=N.new('ShaderNodeTexWhiteNoise'); w.noise_dimensions='1D'; L(oi.outputs['Random'],w.inputs['W']); r=N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; cs=[(.16,.018,.018),(.20,.19,.17),(.015,.03,.11),(.17,.11,.02),(.018,.018,.022),(.015,.07,.04),(.09,.09,.10),(.015,.08,.12)]
    e=r.color_ramp.elements; e[0].color=(*cs[0],1); e[1].position=1/8; e[1].color=(*cs[1],1)
    for i in range(2,8): q=e.new(i/8); q.color=(*cs[i],1)
    L(w.outputs[0],r.inputs[0]); L(r.outputs[0],p.inputs['Base Color']); tr=mat('c dark',(.02,.02,.028),.8); W=H.W; F=np.array(H.F); f=lambda *k:wsum(W,*k)[F].mean(1)
    head=f('head','neck'); hands=f('hand.L','hand.R','forearm.L','forearm.R'); legs=f('thigh.L','thigh.R','shin.L','shin.R','foot.L','foot.R','pelvis'); c=H.V[F].mean(1); hr=(head>.5)&((c[:,2]>ex[2]+.055)|((c[:,0]<ex[0]-.085)&(c[:,2]>ex[2]-.05)))
    ix=np.where(legs>.5,2,1); ix[(head>.5)|(hands>.5)]=0; ix[hr]=2
    for i in range(n):
        up=i<4; P=Vector((0,0,.93)); lean=rnd.uniform(-2,8); d=dict(P=P,Rp=rot(lean),Rc=rot(lean+rnd.uniform(-3,6),rnd.uniform(-.2,.2)),Rh=rot(rnd.uniform(-6,6),rnd.uniform(-.3,.3)),ankle=[Vector((0,.12*k,.07)) for k in (1,-1)],knee=[Vector((.9,.12*k,.5)) for k in (1,-1)],wrist=[0,0],elbow=[0,0],pitch=[0,0])
        for j in (0,1):
            if i>6: fk_arm(d,j,rnd.uniform(-4,8),rnd.uniform(6,24),rnd.uniform(4,10),.2)      # stands and watches, arms down
            elif up: fk_arm(d,j,rnd.uniform(125,175),rnd.uniform(5,50),rnd.uniform(8,30),-.2)
            else: fk_arm(d,j,rnd.uniform(10,40),rnd.uniform(70,120),rnd.uniform(5,14),1.2)
        rg.set(d); bpy.context.view_layer.update(); V0=H.V.copy()
        for j in (0,1):                                      # nobody cheers with the same hand
            sh_=(('open','fist','blade','open','fist') if up else ('fist','relax','knee','run'))[(i*2+j*(1+i%2))%(5 if up else 4)]; side=(H.V[:,1]>0)==(j==0)
            if sh_!='relax': H.V[side]+=H.shape(sh_)[side]
        V,_=H.pose(rg.joints()); H.V=V0; me=bpy.data.meshes.new('fan'); me.from_pydata(V.tolist(),[],H.F)
        for m in (sk,sh,tr): me.materials.append(m)
        me.polygons.foreach_set('material_index',ix.astype('i')); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); out.append(me)
    return out
class Stadium:
    def __init__(a,crowd=1.,x=(-30,130),seed=5):
        r=random.Random(seed); quad('grass',-250,300,-160,200,-.012,surf('grass',(.012,.045,.010),(.028,.085,.018),.7,.9,.02,45)); quad('track',-80,200,-4.88,4.88,0,surf('track',(.21,.030,.018),(.30,.050,.030),1.3,.72,.0025,180))
        for i in range(9): quad('line',-80,200,-4.88+i*1.22-.025,-4.88+i*1.22+.025,.004,WHITE)
        con=surf('concrete',(.05,.05,.058),(.085,.085,.095),.5,.85,.004); steps=mesh('stand',[p for i in range(30) for p in ((-120,9+i*.85,.9+i*.48),(240,9+i*.85,.9+i*.48),(240,9+i*.85+.85,.9+i*.48),(-120,9+i*.85+.85,.9+i*.48))],[(4*i,4*i+1,4*i+2,4*i+3) for i in range(30)]+[(4*i+3,4*i+2,4*i+5,4*i+4) for i in range(29)],con); steps.data.polygons.foreach_set('use_smooth',np.zeros(59,bool))
        box('wall',(60,8.85,.5),(360,.2,1.0),mat('board',(.012,.03,.10),.45)); box('strip',(60,8.72,.93),(360,.04,.05),mat('strip',(.10,.32,.9),.4,0,1.6)); a.fans=[]; a.pair=[]; a.calm=False; F=people() if crowd else []
        col=bpy.data.collections.new('crowd'); s.collection.children.link(col); a.crowd=col
        def fan(p,yaw):
            g_=r.choice(F[:7]); o=bpy.data.objects.new('fan',g_); a.pair.append((g_,F[(4,5,6,7,8,7,8,7,8)[len(a.pair)%9]])); col.objects.link(o); o.location=p; o.rotation_euler=(0,0,yaw); k=r.uniform(.9,1.05); o.scale=(k,k,k); a.fans.append((o,p[2],r.uniform(0,6.28),r.uniform(5,9),r.random()))
        if crowd:
            for i in range(24):
                n=int((x[1]-x[0])/.62)
                for j in range(n):
                    if r.random()<.90*crowd: fan((x[0]+j*.62+r.uniform(-.1,.1),9.35+i*.85+r.uniform(-.08,.08),.9+i*.48),rad(-90)+r.uniform(-.35,.35))
        # far side of the bowl: one curved band of tiny lit dots is enough at that distance
        far=mat('far',(.02,.022,.03),.9); N,L,p=nodes(far); t=N.new('ShaderNodeTexCoord'); v=N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=1.35; L(t.outputs['Object'],v.inputs['Vector']); mx=N.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; rr=N.new('ShaderNodeValToRGB'); rr.color_ramp.elements[0].position=.12; rr.color_ramp.elements[1].position=.42; rr.color_ramp.elements[0].color=(.75,.68,.62,1); rr.color_ramp.elements[1].color=(.02,.02,.03,1); L(v.outputs['Distance'],rr.inputs[0]); L(rr.outputs[0],mx.inputs[1]); L(v.outputs['Color'],mx.inputs[2]); L(mx.outputs[0],p.inputs['Base Color']); L(mx.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.10
        vs=[];fs=[]; K=72
        for i in range(K+1):
            g=2*math.pi*i/K; cx,cy=60+105*math.cos(g)*(1.0),-45+82*math.sin(g)
            for q,z in ((1,1.1),(1.28,17)): vs.append((60+(cx-60)*q,-45+(cy+45)*q,z))
            if i: fs.append((2*i-2,2*i,2*i+1,2*i-1))
        fs=[f for f in fs if not(sum(vs[k][1] for k in f)/4>4 and -115<sum(vs[k][0] for k in f)/4<235)]; mesh('bowl',vs,fs,far)
        glow=mat('floodlight',(1,.93,.82),.4,0,42)
        for g in range(0,360,20):
            c=Vector((60+150*math.cos(rad(g)),-45+122*math.sin(rad(g)),34)); f=Matrix.Rotation(rad(g),3,'Z')
            for u in range(-2,3):
                for w in range(2): m=box('flood',c+f@Vector((0,u*1.5,w*1.5)),(.3,1.1,1.1),glow,f)
        for x0 in (-10,45,100): lamp((x0,-34,34),(x0,3,0),13000,(1,.90,.78),12); lamp((x0+20,38,34),(x0+20,-4,0),9000,(.62,.78,1),12)
        w=bpy.data.worlds.new('night'); s.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.010,.018,.045,1); bg.inputs[1].default_value=.9
        a.key=lamp((0,0,0),(1,0,0),1,(1,.76,.55),1.8,'key'); a.rim=lamp((0,0,0),(1,0,0),1,(.55,.73,1),1.8,'rim')
        cd=bpy.data.cameras.new('cam'); a.cam=bpy.data.objects.new('cam',cd); s.collection.objects.link(a.cam); s.camera=a.cam; cd.dof.use_dof=True; cd.sensor_width=36; cd.clip_end=600; a.hop=1.
    def light(a,at,key=(3,-3.6,2.6),rim=(-3,3.4,2.8),k=230,r=420): at=Vector(at); a.key.data.energy=k; a.rim.data.energy=r; put(a.key,at+Vector(key),at); put(a.rim,at+Vector(rim),at)
    def shoot(a,loc,aim,lens=50,focus=None,f=2.8): put(a.cam,loc,aim); c=a.cam.data; c.lens=lens*.74; c.dof.focus_distance=((Vector(focus) if focus is not None else Vector(aim))-Vector(loc)).length; c.dof.aperture_fstop=f
    def cheer(a,t,level=1.):
        if a.calm!=(level<.3):                               # the stands fall quiet: most arms come down
            a.calm=level<.3
            for (o,*_),p in zip(a.fans,a.pair): o.data=p[a.calm]
        for o,z,ph,sp,q in a.fans: o.location.z=z+(max(0,math.sin(t*sp+ph))*.11*level if q<.7*level+.1 else 0)
def quality(w,h,spp,bounces=4):
    r=s.render; r.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=bounces; c.transparent_max_bounces=40; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.sample_clamp_indirect=3; c.caustics_reflective=c.caustics_refractive=False
    r.resolution_x,r.resolution_y,r.resolution_percentage=w,h,100; r.use_persistent_data=True; r.use_motion_blur=False; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; r.image_settings.file_format='JPEG'; r.image_settings.quality=95
