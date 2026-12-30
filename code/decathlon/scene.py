"""Stadium, equipment, cameras and shots.   blender -b -P scene.py -- <shot> <out folder> [first-last | every:N] [width]
Athletes and implements are key-framed from assets/clips/*.npz (60 samples per second); time in a shot maps to clip time, so slow motion is exact."""
import bpy,sys,os,math,json,numpy as np
from mathutils import Matrix,Vector,Quaternion
HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); FPS=24; HZ=60; G=9.81; RNG=np.random.default_rng(7)
unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def smooth(x,a,b): u=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return u*u*(3-2*u)
bpy.ops.wm.read_homefile(use_empty=True); sc=bpy.context.scene; COL=sc.collection
# ---------------------------------------------------------------- materials and meshes
def mat(name,rgb,rough=.6,metal=0,emit=0,noise=None,bump=0,stripes=None,img=None,sheen=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; N,L=t.nodes,t.links; b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Sheen Weight'].default_value=sheen
    if emit: b.inputs['Emission Color'].default_value=(*rgb,1); b.inputs['Emission Strength'].default_value=emit
    if noise or stripes or bump:
        g=N.new('ShaderNodeNewGeometry'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=(noise or (0,8))[1]; n.inputs['Detail'].default_value=6; L.new(g.outputs['Position'],n.inputs['Vector'])
        r=N.new('ShaderNodeMapRange'); L.new(n.outputs[0],r.inputs[0]); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; k=(noise or (0,8))[0]; r.inputs[3].default_value=1-k; r.inputs[4].default_value=1+k; f=r.outputs[0]
        if stripes:
            s=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],s.inputs[0]); q=N.new('ShaderNodeMath'); q.operation='SINE'; w=N.new('ShaderNodeMath'); w.operation='MULTIPLY'; w.inputs[1].default_value=math.pi/stripes; L.new(s.outputs[0],w.inputs[0]); L.new(w.outputs[0],q.inputs[0])
            z=N.new('ShaderNodeMapRange'); L.new(q.outputs[0],z.inputs[0]); z.inputs[1].default_value=-.12; z.inputs[2].default_value=.12; z.inputs[3].default_value=.86; z.inputs[4].default_value=1.14; y=N.new('ShaderNodeMath'); y.operation='MULTIPLY'; L.new(f,y.inputs[0]); L.new(z.outputs[0],y.inputs[1]); f=y.outputs[0]
        h=N.new('ShaderNodeHueSaturation'); h.inputs['Color'].default_value=(*rgb,1); L.new(f,h.inputs['Value']); L.new(h.outputs[0],b.inputs['Base Color'])
        if bump: n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=bump[1]; n2.inputs['Detail'].default_value=3; L.new(g.outputs['Position'],n2.inputs['Vector']); u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=bump[0]; u.inputs['Distance'].default_value=.01; L.new(n2.outputs[0],u.inputs['Height']); L.new(u.outputs[0],b.inputs['Normal'])
    if img: i=N.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(img); L.new(i.outputs[0],b.inputs['Base Color'])
    return m
def mesh(name,V,F,m=None,parent=None,smooth_=False,uv=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(map(int,f)) for f in F]); 
    if smooth_: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if uv is not None: l=me.uv_layers.new(); l.data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    if m: me.materials.append(m)
    o=bpy.data.objects.new(name,me); COL.objects.link(o); o.parent=parent; return o
BOXF=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
def boxv(c,s,R=np.eye(3)): return np.array([[x,y,z] for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)])*np.array(s)@np.asarray(R).T+np.array(c)
def boxes(name,L,m,parent=None,bevel=0):
    V=[];F=[]
    for b in L: k=len(V)*8; V.append(boxv(*b)); F+=[tuple(i+k for i in f) for f in BOXF]
    o=mesh(name,np.concatenate(V),F,m,parent)
    if bevel: d=o.modifiers.new('b','BEVEL'); d.width=bevel; d.segments=3
    return o
def tube(name,P,r,m,parent=None,n=12):
    "round bar through points P with radius r (number or one per point)"
    P=np.asarray(P,float); r=np.broadcast_to(r,len(P)); d=unit(np.gradient(P,axis=0)); up=np.array([0,0,1.]) if abs(d[0,2])<.9 else np.array([1.,0,0]); a=unit(np.cross(d,up)); b=np.cross(d,a); th=np.linspace(0,2*np.pi,n,endpoint=False)
    V=(P[:,None]+r[:,None,None]*(np.cos(th)[None,:,None]*a[:,None]+np.sin(th)[None,:,None]*b[:,None])).reshape(-1,3); F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(P)-1) for j in range(n)]+[tuple(range(n)),tuple((len(P)-1)*n+j for j in range(n))[::-1]]
    return mesh(name,V,F,m,parent,True)
# ---------------------------------------------------------------- stadium (true sizes: 400 m track, 8 lanes of 1.22 m)
HOLES=[(10.0,18.98,-31.36,-28.64),(9.0,10.08,19.79,20.21)]; STR=42.195; R0=36.5; LW=1.22
def oval(r,ns=24,nc=64):
    a=np.linspace(-np.pi/2,np.pi/2,nc); x=np.linspace(-STR,STR,ns)[1:-1]
    return np.concatenate([np.c_[STR+r*np.cos(a),r*np.sin(a)],np.c_[x[::-1],0*x+r],np.c_[-STR-r*np.cos(a),r*np.sin(a[::-1])],np.c_[x,0*x-r]])
def sweep(name,prof,m,closed=False):
    "profile of (distance from the centre line of the bends, height) carried round the oval"
    n=len(oval(1)); V=np.concatenate([np.c_[oval(r),np.full(n,z)] for r,z in prof]); k=len(prof); F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)]; return mesh(name,V,F,m)
def strip(name,x0,x1,y0,y1,z,m,parent=None): return mesh(name,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],m,parent)
RED=mat('track',(.30,.055,.032),.78,noise=(.10,1.3),bump=(.35,420)); WHITE=mat('white',(.82,.82,.80),.6); GRASS=mat('grass',(.052,.135,.022),.85,noise=(.22,3.),bump=(.9,160),stripes=6.,sheen=.15); GREY=mat('concrete',(.36,.36,.37),.85,noise=(.08,.6)); STEEL=mat('steel',(.62,.63,.65),.32,1); DARK=mat('dark',(.03,.03,.035),.5); APRON=mat('apron',(.045,.10,.17),.8,noise=(.08,1.))
GROUND=mat('ground',(.05,.12,.025),.9)
def stadium():
    strip('land',-3500,3500,-3500,3500,-.5,GROUND)
    def clip(P,ax,v,sg):                                # keep the part of a polygon on one side of a line
        out=[]
        for a,b in zip(P,P[1:]+P[:1]):
            da,db=sg*(a[ax]-v),sg*(b[ax]-v)
            if da>=0: out.append(a)
            if da*db<0: u=da/(da-db); out.append((a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u))
        return out
    pieces=[[tuple(q) for q in oval(R0-.02)]]
    for x0,x1,y0,y1 in HOLES:                           # openings for the sand pit and the vault box
        new=[]
        for P in pieces: m_=clip(clip(P,0,x0,1),0,x1,-1); new+=[clip(P,0,x0,-1),clip(P,0,x1,1),clip(m_,1,y0,-1),clip(m_,1,y1,1)]
        pieces=[q for q in new if len(q)>2]
    for P in pieces: mesh('infield',[(*q,0) for q in P],[tuple(range(len(P)))],GRASS)
    sweep('kerb',[(R0-.05,0),(R0-.05,.05),(R0,.05),(R0,0)],WHITE); sweep('track',[(R0,.0),(R0+8*LW+.3,.0)],RED); sweep('apron',[(R0+8*LW+.3,-.002),(53,-.002)],APRON)
    for k in range(1,9): sweep(f'lane{k}',[(R0+k*LW-.025,.004),(R0+k*LW+.025,.004)],WHITE)
    strip('chute',-82,-STR,-R0-8*LW-.3,-R0,.002,RED); boxes('chutelines',[((-62,-R0-k*LW,.005),(40,.05,.002)) for k in range(9)],WHITE)
    boxes('finish',[((STR+.025,-R0-4*LW,.006),(.05,8*LW,.002)),((STR-100-.025,-R0-4*LW,.007),(.05,8*LW,.002)),((STR-110-.025,-R0-4*LW,.007),(.05,8*LW,.002))],WHITE)
    for s in(-1,1):                                    # artificial surface in both bends
        a=np.linspace(-np.pi/2,np.pi/2,60); mesh(f'dee{s}',np.r_[np.c_[s*(STR+6+(R0-7.5)*np.cos(a)),(R0-1.5)*np.sin(a),0*a+.012]],[tuple(range(60)) if s>0 else tuple(range(60))[::-1]],RED)
    sweep('boards',[(53,0),(53,1.0),(53.12,1.0),(53.12,0)],mat('board',(.02,.045,.12),.4)); 
    sweep('boardline',[(52.99,.42),(52.99,.58)],mat('boardline',(.9,.45,.03),.5,emit=.15))
    prof=[(53.5,0),(53.5,1.6)]; rows=[]
    for i in range(30): r=53.9+i*.82; z=1.6+i*.44; prof+=[(r,z),(r+.82,z),(r+.82,z+.44)]; rows.append((r+.42,z))
    sweep('stand',prof,GREY); top=prof[-1]; sweep('wall',[(top[0],top[1]),(top[0],19.2)],mat('wall',(.18,.2,.24),.7)); sweep('roof',[(60.5,20.2),(60.3,20.9),(80,18.6),(80,18.0),(60.5,20.2)],mat('roof',(.62,.64,.67),.5)); sweep('outer',[(80,18.3),(80,-.1)],mat('outer',(.35,.37,.42),.6))
    n=len(oval(1)); P=oval(61)[::4]; Q=oval(79)[::4]; V=[];F=[]
    for a,b in zip(P,Q):
        k=len(V); d=unit(b-a); s=np.array([-d[1],d[0]])*.12
        for p,z in((a,20.1),(b,17.9),(b,16.6),(a,19.8)): V+=[(*(p+s),z),(*(p-s),z)]
        F+=[(k,k+2,k+4,k+6),(k+1,k+7,k+5,k+3),(k+6,k+4,k+5,k+7)]
    mesh('truss',V,F,STEEL); L=[]
    for a in oval(60.8)[::6]: L.append(((*a,20.0),(1.2,1.2,.25)))
    boxes('lamps',L,mat('lamp',(1,.95,.85),.4,emit=6)); return rows
def person(kind):
    "low-detail spectator, about 200 faces; returns vertices, faces, material index and the arm vertices"
    V=[];F=[];M=[];arm=[]
    def ring(P,r,m,n=7,a=0,sq=1.):
        k=len(V); P=np.array(P,float); d=unit(np.gradient(P,axis=0)); up=np.array([0,1.,0]) if abs(d[0,1])<.9 else np.array([1.,0,0]); u=unit(np.cross(d,up)); w=np.cross(d,u); th=np.linspace(0,2*np.pi,n,endpoint=False)
        for p,q,uu,ww in zip(P,np.broadcast_to(r,len(P)),u,w): 
            for t in th: V.append(p+q*(np.cos(t)*uu*sq+np.sin(t)*ww))
        for i in range(len(P)-1):
            for j in range(n): F.append((k+i*n+j,k+i*n+(j+1)%n,k+(i+1)*n+(j+1)%n,k+(i+1)*n+j)); M.append(m)
        F.append(tuple(k+j for j in range(n))[::-1]); M.append(m); F.append(tuple(k+(len(P)-1)*n+j for j in range(n))); M.append(m); return list(range(k,len(V)))
    st=kind>=3; h=.88 if st else .45                     # hip height: standing or on a seat;  +x looks at the field
    ring([(0,0,h),(.0,0,h+.2),(.02,0,h+.42),(0,0,h+.54),(0,0,h+.58)],[.15,.155,.18,.13,.06],0,9,sq=.72); ring([(0,0,h+.55),(.01,0,h+.64)],.05,1); ring([(.01,0,h+.62),(.02,0,h+.68),(.02,0,h+.76),(.01,0,h+.83),(0,0,h+.86)],[.055,.085,.095,.075,.03],1,9); ring([(-.03,0,h+.68),(-.022,0,h+.76),(-.012,0,h+.82),(-.004,0,h+.87),(0,0,h+.90)],[.075,.105,.112,.088,.03],2,9)
    for s in(-1,1):
        if st: ring([(0,s*.09,h),(.01,s*.1,.45),(-.02,s*.1,.03)],[.085,.06,.045],3,6)
        else: ring([(0,s*.09,h),(.42,s*.12,h+.03),(.42,s*.12,0.02)],[.085,.07,.05],3,6)
        sh=np.array([0,s*.2,h+.5]); i=ring([sh,sh+[.05,s*.06,-.26]],[.055,.045],0,6); j=ring([sh+[.05,s*.06,-.26],sh+[.28,s*.0,-.22],sh+[.36,-s*.02,-.2]],[.042,.035,.045],1,6); arm.append((sh,np.array(i+j)))
    return np.array(V),F,M,arm
def crowd(rows,keep):
    P=[];D=[]
    for r,z in rows:
        o=oval(r,200,300); o=np.r_[o,o[:1]]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))]; q=np.arange(0,s[-1],.56); q=q[(RNG.random(len(q))<.9)&((q%14)>1.1)]; q=q+RNG.normal(0,.05,len(q)); x=np.interp(q,s,o[:,0]); y=np.interp(q,s,o[:,1]); P.append(np.c_[x,y,0*x+z]); cx=np.clip(x,-STR,STR); D.append(np.arctan2(-y,cx-x)+RNG.normal(0,.18,len(x)))
    P=np.concatenate(P); D=np.concatenate(D); m=keep(P); P,D=P[m],D[m]; print('spectators',len(P),flush=True)
    me=bpy.data.meshes.new('seats'); me.vertices.add(len(P)); me.vertices.foreach_set('co',P.astype(np.float32).ravel()); o=bpy.data.objects.new('seats',me); COL.objects.link(o)
    a=me.attributes.new('rot','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.c_[0*D,0*D,D].astype(np.float32).ravel()); a=me.attributes.new('scl','FLOAT','POINT'); a.data.foreach_set('value',RNG.uniform(.9,1.08,len(P)).astype(np.float32)); a=me.attributes.new('pick','INT','POINT'); a.data.foreach_set('value',RNG.choice(8,len(P),p=[.2,.17,.17,.13,.12,.09,.07,.05]).astype(np.int32))
    def rnd(name,cols,rough):
        m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; i=t.nodes.new('ShaderNodeObjectInfo'); r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements
        while len(e)<len(cols): e.new(.5)
        for k,c in enumerate(cols): e[k].position=k/len(cols); e[k].color=(*c,1)
        w=t.nodes.new('ShaderNodeMath'); w.operation='FRACT'; g=t.nodes.new('ShaderNodeMath'); g.operation='MULTIPLY'; g.inputs[1].default_value={'c0':1.,'c1':7.3,'c2':13.7,'c3':23.1}[name]; t.links.new(i.outputs['Random'],g.inputs[0]); t.links.new(g.outputs[0],w.inputs[0]); t.links.new(w.outputs[0],r.inputs[0]); b=t.nodes['Principled BSDF']; t.links.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; return m
    mats=[rnd('c0',[(.42,.42,.42),(.035,.05,.14),(.30,.035,.03),(.55,.55,.52),(.015,.015,.02),(.06,.15,.22),(.40,.24,.05),(.07,.15,.06),(.2,.2,.22),(.45,.36,.25),(.12,.04,.10),(.03,.09,.25)],.8),rnd('c1',[(.62,.38,.27),(.5,.29,.19),(.12,.055,.03),(.66,.43,.32),(.3,.16,.09),(.58,.36,.24)],.55),rnd('c2',[(.03,.02,.015),(.1,.05,.025),(.25,.15,.06),(.02,.02,.02),(.35,.33,.3),(.5,.05,.05)],.7),rnd('c3',[(.03,.04,.08),(.02,.02,.02),(.2,.17,.12),(.1,.1,.12)],.85)]
    pc=bpy.data.collections.new('people'); act=[]
    for k in range(8):
        V,F,M,arm=person(k); q=mesh(f'p{k}',V,F); COL.objects.unlink(q); pc.objects.link(q); me=q.data; [me.materials.append(x) for x in mats]; me.polygons.foreach_set('material_index',M); me.polygons.foreach_set('use_smooth',[True]*len(M)); act.append((me,V,arm,k))
    ng=bpy.data.node_groups.new('crowd','GeometryNodeTree'); ng.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry'); ng.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N,L=ng.nodes,ng.links; I=N.new('NodeGroupInput'); O=N.new('NodeGroupOutput'); c=N.new('GeometryNodeCollectionInfo'); c.inputs[0].default_value=pc; c.inputs['Separate Children'].default_value=True; c.inputs['Reset Children'].default_value=True; p=N.new('GeometryNodeInstanceOnPoints'); p.inputs['Pick Instance'].default_value=True; mp=N.new('GeometryNodeMeshToPoints')
    def at(n,typ): x=N.new('GeometryNodeInputNamedAttribute'); x.data_type=typ; x.inputs[0].default_value=n; return next(s for s in x.outputs if s.enabled)
    L.new(I.outputs[0],mp.inputs[0]); L.new(mp.outputs[0],p.inputs['Points']); L.new(c.outputs[0],p.inputs['Instance']); L.new(at('pick','INT'),p.inputs['Instance Index']); er=N.new('FunctionNodeEulerToRotation'); L.new(at('rot','FLOAT_VECTOR'),er.inputs[0]); L.new(er.outputs[0],p.inputs['Rotation']); L.new(at('scl','FLOAT'),p.inputs['Scale']); L.new(p.outputs[0],O.inputs[0]); o.modifiers.new('g','NODES').node_group=ng
    def update(t):                                      # clap, wave, sit still: each type has its own rhythm
        for me,V,arm,k in act:
            W=V.copy(); W[:,2]+=(.03*abs(math.sin(5.1*t+k)) if k in(5,6,7) else .006*math.sin(1.7*t+k)); W[:,1]+=.02*math.sin(.9*t+2*k)
            for s,(sh,ix) in zip((-1,1),arm):
                a={0:.05,1:.35+.06*math.sin(11*t),2:.1+.05*math.sin(1.3*t),3:.5+.05*math.sin(13*t),4:.0,5:.55+.07*math.sin(12*t+1),6:2.0+.35*math.sin(6*t+s),7:2.35+.25*math.sin(4.7*t+s*1.5)}[k]; b=s*(.10*math.sin((11 if k==1 else 13 if k==3 else 12)*t) if k in(1,3,5) else 0)
                c_,s_=math.cos(-a),math.sin(-a); X=W[ix]-sh; X=np.c_[X[:,0]*c_+X[:,2]*s_,X[:,1]+b*np.maximum(X[:,0],0)*2,-X[:,0]*s_+X[:,2]*c_]; W[ix]=X+sh
            me.vertices.foreach_set('co',W.astype(np.float32).ravel()); me.update()
    return update
# ---------------------------------------------------------------- clips -> key frames
SK=json.load(open(HERE+'/assets/skeleton.json'))
def fcurves(idb,path,arr,frames,name='a'):
    "arr (n,k): linear keys"
    if not idb.animation_data: idb.animation_data_create()
    if not idb.animation_data.action: idb.animation_data.action=bpy.data.actions.new(name)
    act=idb.animation_data.action; arr=np.asarray(arr,float).reshape(len(frames),-1)
    for i in range(arr.shape[1]):
        fc=act.fcurve_ensure_for_datablock(idb,path,index=i); fc.keyframe_points.add(len(frames)); fc.keyframe_points.foreach_set('co',np.c_[frames,arr[:,i]].astype(np.float32).ravel()); fc.keyframe_points.foreach_set('interpolation',np.ones(len(frames),np.int32)); fc.update()
def mat2quat(M):
    M=np.asarray(M,float); w=np.sqrt(np.maximum(0,1+M[...,0,0]+M[...,1,1]+M[...,2,2]))/2; x=np.sqrt(np.maximum(0,1+M[...,0,0]-M[...,1,1]-M[...,2,2]))/2; y=np.sqrt(np.maximum(0,1-M[...,0,0]+M[...,1,1]-M[...,2,2]))/2; z=np.sqrt(np.maximum(0,1-M[...,0,0]-M[...,1,1]+M[...,2,2]))/2
    v=[M[...,2,1]-M[...,1,2],M[...,0,2]-M[...,2,0],M[...,1,0]-M[...,0,1]]; big=w>.1; d=4*np.where(big,w,1)      # small turns: divide by w, because the root of a small difference is not exact
    return np.stack([w]+[np.where(big,a/d,np.copysign(r,a)) for a,r in zip(v,(x,y,z))],-1)
def lerp(A,tc):
    f=np.clip(tc*HZ,0,len(A)-1.0001); i=f.astype(int); u=(f-i).reshape(-1,*[1]*(A.ndim-1)); return A[i]*(1-u)+A[i+1]*u
class Clip:
    "one athlete playing one clip inside its own frame (an empty at loc, turned by yaw degrees)"
    def __init__(s,name,loc,yaw=0,tmap=lambda t:t,grip=None):
        s.d=d=np.load(f'{HERE}/assets/clips/{name}.npz',allow_pickle=True); s.who=str(d['who']); s.name=name; s.E=bpy.data.objects.new('E_'+name,None); COL.objects.link(s.E); s.E.location=loc; s.E.rotation_euler.z=math.radians(yaw); s.loc=np.array(loc,float); a=math.radians(yaw); s.Rz=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]); s.tmap=tmap; s.root=d['root']; s.pr=d['prop'] if 'prop' in d.files else None
        s.grip=grip or {}
    def world(s,p): return np.asarray(p)@s.Rz.T+s.loc
    def at(s,t,key='root'): return s.world(lerp(s.d[key],np.atleast_1d(s.tmap(np.atleast_1d(np.asarray(t,float))))))
    def build(s,frames):
        with bpy.data.libraries.load(HERE+'/assets/athletes.blend') as (a,b): b.collections=['ath_'+s.who]
        COL.children.link(b.collections[0]); rig=[o for o in b.collections[0].objects if o.type=='ARMATURE'][0]; rig.parent=s.E; s.rig=rig; bones=rig.data.bones; tc=s.tmap(frames/FPS); n=len(s.root); Gp={}; 
        for bn in bones:
            par=bn.parent.name if bn.parent else None; gp=Gp[par] if par else np.broadcast_to(np.eye(3),(n,3,3))
            if 'G_'+bn.name not in s.d.files: Gp[bn.name]=gp; continue
            g=s.d['G_'+bn.name].astype(float); Gp[bn.name]=g; r0=np.array(bn.matrix_local.to_3x3()); q=mat2quat(r0.T@np.swapaxes(gp,1,2)@g@r0); 
            for i in range(1,n): 
                if (q[i]*q[i-1]).sum()<0: q[i]=-q[i]
            fcurves(rig,f'pose.bones["{bn.name}"].rotation_quaternion',unit(lerp(q,tc)),frames)
        b0=bones['root']; r0=np.array(b0.matrix_local.to_3x3()); fcurves(rig,'pose.bones["root"].location',lerp((s.root-np.array(b0.head_local))@r0,tc),frames)
        B=SK[s.who]['bones']
        for q in 'LR':                                  # finger curl about the axis that closes the hand; grip = list of (clip time, closure 0..1)
            w,i,p,k=[np.array(B[x][0]) for x in (f'wrist.{q}',f'finger2-1.{q}',f'finger5-1.{q}',f'finger3-1.{q}')]; f=unit(k-w); v=np.cross(f,unit(i-p)); v=unit(v*np.sign(-v[2])); g=s.grip.get(q,[(0,.25)]); cl=np.interp(tc,*map(np.array,zip(*g))) if len(g)>1 else np.full(len(tc),g[0][1])
            for bn in bones:
                if bn.name.startswith('finger') and bn.name.endswith('.'+q):
                    F,J=int(bn.name[6]),int(bn.name[8]); d_=unit(np.array(bn.tail_local)-np.array(bn.head_local)); ax=unit(np.cross(d_,v)); mx=(28,30,35)[J-1] if F==1 else (62,78,48)[J-1]; r0=np.array(bn.matrix_local.to_3x3()); la=r0.T@ax; h=np.radians(mx*cl)/2; fcurves(rig,f'pose.bones["{bn.name}"].rotation_quaternion',np.c_[np.cos(h),np.sin(h)[:,None]*la],frames)
        return s
    def prop_at(s,tc):
        "implement: in the hand up to the release, then free flight, then on the ground"
        d=s.d; k=int(d['rel'])/HZ; T=float(d['T']); g=np.array([0,0,-(G-float(d['lift']))]); a=np.clip(tc-k,0,T)[:,None]; fl=d['prel']+d['vrel']*a+.5*g*a*a; return np.where((tc<k)[:,None],lerp(d['prop'],np.minimum(tc,k)),fl),k,T,g
def key_object(o,P,Q,frames): 
    o.rotation_mode='QUATERNION'; Q=Q.copy()
    for i in range(1,len(Q)):
        if (Q[i]*Q[i-1]).sum()<0: Q[i]=-Q[i]
    fcurves(o,'location',P,frames); fcurves(o,'rotation_quaternion',Q,frames)
def frame_z(z,x=None):
    z=unit(z); x=np.broadcast_to([.3,.1,1.],z.shape) if x is None else x; y=unit(np.cross(z,x)); return np.stack([np.cross(y,z),y,z],-1)
# ---------------------------------------------------------------- equipment
def hurdle(x,y):
    p=.7; W=1.18; boxes('hurdle_bar',[((x,y,1.067-.035),(.02,W,.07))],WHITE); boxes('hurdle_marks',[((x,y+s*.42,1.067-.035),(.022,.16,.071)) for s in(-1,1)],DARK); boxes('hurdle_legs',[((x,y+s*W*.46,.5),(.03,.03,1.0)) for s in(-1,1)]+[((x-p/2+.02,y+s*W*.46,.025),(p,.035,.035)) for s in(-1,1)]+[((x,y,.62),(.02,W*.92,.02))],STEEL)
def cloth_mat(name,rgb): return mat(name,rgb,.55,noise=(.05,2.),bump=(.15,30))
def mat_object(c,x0,x1,y0,y1,top,col,name):
    "foam mat: the cover is pushed down by every body surface point below its rest height"
    s=.07; nx,ny=int((x1-x0)/s)+1,int((y1-y0)/s)+1; X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny),indexing='ij'); X,Y=X.ravel(),Y.ravel(); V=np.c_[X,Y,0*X+top]; F=[(i*ny+j,(i+1)*ny+j,(i+1)*ny+j+1,i*ny+j+1) for i in range(nx-1) for j in range(ny-1)]; m=cloth_mat(name,col); o=mesh(name,V,F,m,c.E,True); c0=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; mesh(name+'_side',[(x,y,z) for z in(top,.03) for x,y in c0],[(i,(i+1)%4,4+(i+1)%4,4+i)[::-1] for i in range(4)],cloth_mat(name+'s',tuple(q*.7 for q in col)),c.E)
    ks=[('hipL',.11),('hipR',.11),('shoL',.08),('shoR',.08),('neck',.07),('head',.11),('chest',.12),('kneeL',.06),('kneeR',.06),('ankleL',.05),('ankleR',.05),('heelL',.04),('heelR',.04),('elbL',.05),('elbR',.05),('wriL',.04),('wriR',.04),('fingL',.03),('fingR',.03)]; d=c.d; ks=[(k,r) for k,r in ks if 'o_'+k in d.files]; ed=np.minimum(np.minimum(X-x0,x1-X),np.minimum(Y-y0,y1-Y)); ew=np.clip(ed/.25,0,1)
    def update(t):
        tc=np.atleast_1d(c.tmap(np.atleast_1d(float(t)))); P=[(lerp(d['o_'+k],tc)[0],r) for k,r in ks]; hc=[P[i][0] for i in range(4)]; mid=np.mean(hc,0); P+=[(mid,.12),((hc[0]+hc[1])/2,.12),((hc[2]+hc[3])/2,.11)]
        for a,b in((2,0),(3,1)): P+=[(P[a][0]*(1-u)+P[b][0]*u,.11) for u in(.33,.66)]
        for a,b in(('kneeL','ankleL'),('kneeR','ankleR'),('hipL','kneeL'),('hipR','kneeR'),('shoL','elbL'),('shoR','elbR'),('elbL','wriL'),('elbR','wriR')):
            A,B=[lerp(d['o_'+q],tc)[0] for q in(a,b)]; P+=[(A*(1-u)+B*u,.05) for u in(.25,.5,.75)]
        z=np.full(len(X),top+0.)
        for p,r in P:
            if p[2]-r<top: z=np.minimum(z,p[2]-r-.012+((X-p[0])**2+(Y-p[1])**2)/(2*.17))
        W=V.copy(); W[:,2]=top-(top-np.minimum(z,top))*ew; o.data.vertices.foreach_set('co',W.astype(np.float32).ravel()); o.data.update()
    return update
def bar(c,h,x,half,rad=.015): return tube('bar',[(x,-half,h-rad),(x,0,h-rad-.004),(x,half,h-rad)],rad,mat('barm',(.85,.75,.05),.4),c.E)
def standards(c,h,x,half,tall,y0=0):
    boxes('stands',[((x,y0+s*(half+.10),tall/2),(.07,.05,tall)) for s in(-1,1)]+[((x,y0+s*(half+.10),.04),(.7,.4,.08)) for s in(-1,1)]+[((x,y0+s*(half+.03),h-.045),(.05,.09,.02)) for s in(-1,1)],STEEL,c.E)
def pole_object(c,frames):
    d=c.d; tc=c.tmap(frames/FPS); P=lerp(d['pole'].astype(float),tc); cu=bpy.data.curves.new('pole','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.018; cu.bevel_resolution=4; s=cu.splines.new('POLY'); e=P[:,-1]+unit(P[:,-1]-P[:,-2])*.32; e0=P[:,0]+unit(P[:,0]-P[:,1])*.32; pre=(tc*HZ<int(d['takeoff']))[:,None]; Q=np.concatenate([np.where(pre,e0,P[:,0])[:,None],P[:,1:] if False else P,np.where(pre,P[:,-1],e)[:,None]],1); s.points.add(Q.shape[1]-1); 
    for i in range(Q.shape[1]): s.points[i].co=(*Q[0,i],1)
    for i in range(Q.shape[1]): fcurves(cu,f'splines[0].points[{i}].co',np.c_[Q[:,i],np.ones(len(Q))],frames)
    o=bpy.data.objects.new('pole',cu); COL.objects.link(o); o.parent=c.E; cu.materials.append(mat('polem',(.75,.62,.12),.25)); return o
def sand(c,frames):
    "pit surface with the marks of heels and seat, and grains thrown out ballistically"
    d=c.d; kl=int(d['land'])/HZ; x0=float(d['board'])+2.0; x1=x0+9; m=mat('sand',(.56,.43,.27),.95,noise=(.14,9.),bump=(.8,130)); s=.05; ys=1.375; X,Y=np.meshgrid(np.arange(x0,x1+.01,s),np.arange(-ys,ys+.01,s),indexing='ij'); nx,ny=X.shape; X,Y=X.ravel(),Y.ravel(); rn=np.random.default_rng(3); H=sum(a*np.sin(kx*X+ky*Y+p) for a,kx,ky,p in zip(rn.uniform(.002,.006,14),rn.uniform(-9,9,14),rn.uniform(-9,9,14),rn.uniform(0,6,14)))+rn.normal(0,.0015,len(X)); base=H*.6
    o=mesh('sand',np.c_[X,Y,base],[(i*ny+j,(i+1)*ny+j,(i+1)*ny+j+1,i*ny+j+1) for i in range(nx-1) for j in range(ny-1)],m,c.E,True); boxes('kerbs',[(((x0+x1)/2,q*(ys+.05),.0),(x1-x0+.2,.1,.03)) for q in(-1,1)]+[((x0-.05,0,0),(.1,2*ys,.03)),((x1+.05,0,0),(.1,2*ys,.03))],GREY,c.E)
    ks=[('heelL',.035),('heelR',.035),('ballL',.04),('ballR',.04),('tipL',.03),('tipR',.03),('ankleL',.05),('ankleR',.05),('hipL',.12),('hipR',.12),('fingL',.03),('fingR',.03)]
    rn=np.random.default_rng(4); n=1500; te=kl+np.sort(rn.exponential(.05,n)).clip(0,.35); src=np.stack([lerp(d['o_heel'+'LR'[i]],np.array([t]))[0] for i,t in zip(rn.integers(0,2,n),te)]); fly=spray(c,te,src,.75,m,.75)
    def update(t):
        tc=float(c.tmap(np.array([float(t)]))[0]); Z=base.copy()
        if tc>kl-.05:
            for q in np.arange(kl-.05,tc,1/HZ):
                for k,r in ks:
                    p=lerp(d['o_'+k],np.array([q]))[0]; dd=(X-p[0])**2+(Y-p[1])**2; dep=max(0,.0-(p[2]-r))
                    if dep>0: Z=np.minimum(Z,p[2]-r+dd/(2*.05)); Z=Z+.0012*np.exp(-(np.sqrt(dd)-.16)**2/.004)*min(1,dep/.05)
        o.data.vertices.foreach_set('co',np.c_[X,Y,Z].astype(np.float32).ravel()); o.data.update()
        fly(t)
    return update
def spray(c,te,src,speed,m,spread=.75,seed=5):
    "grains or turf thrown up at times te from points src; each follows its own free-fall path and stays where it lands"
    n=len(te); rn=np.random.default_rng(seed); src=src.copy(); src[:,2]=.01; src[:,:2]+=rn.normal(0,.05,(n,2)); az=rn.normal(0,spread,n); el=np.radians(rn.uniform(18,75,n)); sp=rn.gamma(2.2,speed,n)*np.exp(-(te-te.min())/.12); vel=np.c_[sp*np.cos(el)*np.cos(az),sp*np.cos(el)*np.sin(az),sp*np.sin(el)]; size=rn.uniform(.0025,.009,n)
    tet=np.array([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]])/1.7; gr=mesh('grains',np.zeros((n*4,3)),[(4*i+a,4*i+b,4*i+e) for i in range(n) for a,b,e in((0,1,2),(0,3,1),(0,2,3),(1,3,2))],m,c.E); ft=(2*vel[:,2]/G)
    def update(t):
        a=float(c.tmap(np.array([float(t)]))[0])-te; q=np.clip(a,0,ft)[:,None]; p=src+vel*q-np.array([0,0,.5*G])*q*q; p[a<=0,2]=-1.; gr.data.vertices.foreach_set('co',(p[:,None]+tet[None]*size[:,None,None]).reshape(-1,3).astype(np.float32).ravel()); gr.data.update()
    return update
def implement(c,kind,frames):
    tc=c.tmap(frames/FPS); P,k,T,g=c.prop_at(tc); d=c.d; v=d['vrel']+g*np.clip(tc-k,0,T)[:,None]
    if kind=='shot':
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.060,segments=40,ring_count=20); o=bpy.context.object; o.data.materials.append(mat('iron',(.42,.30,.10),.33,1)); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); P=P.copy(); P[tc>=k+T,2]=.035; Q=np.tile([1.,0,0,0],(len(tc),1))
    if kind=='discus':
        r=.1100; pr=[(0,.022),(.028,.022),(.05,.02),(r-.008,.0085),(r,.006),(r,-.006),(r-.008,-.0085),(.05,-.02),(.028,-.022),(0,-.022)]; th=np.linspace(0,2*np.pi,48,endpoint=False); V=np.concatenate([np.c_[a*np.cos(th),a*np.sin(th),0*th+z] for a,z in pr]); F=[(i*48+j,i*48+(j+1)%48,(i+1)*48+(j+1)%48,(i+1)*48+j) for i in range(len(pr)-1) for j in range(48)]; o=mesh('discus',V,F,mat('rim',(.55,.56,.6),.3,1),smooth_=True); w=mat('plate',(.75,.12,.04),.4); o.data.materials.append(w); o.data.polygons.foreach_set('material_index',[0 if 3<=f//48<=5 else 1 for f in range(len(F))])
        nr=lerp(d['palm'],np.minimum(tc,k)); fr=lerp(d['fdir'],np.minimum(tc,k)); rel=unit(lerp(d['palm'],np.array([k])))[0]; rel=rel*np.sign(rel[2]); n0=nr*np.sign((nr*rel).sum(1,keepdims=True)); vh=unit(d['vrel']); want=unit(np.array([0,0,1.])-vh[2]*vh+.17*np.cross(vh,[0,0,1.])); print('discus: palm to flight plane %.0f deg'%np.degrees(np.arccos(np.clip(rel@want,-1,1)))); w_=smooth(tc,k-.20,k)[:,None]; n0=unit(n0*(1-w_)+want*w_); M=frame_z(n0,fr); spin=-2*np.pi*6*np.clip(tc-k,0,T); cs,sn=np.cos(spin),np.sin(spin); Z=np.stack([np.stack([cs,-sn,0*cs],-1),np.stack([sn,cs,0*cs],-1),np.tile([0,0,1.],(len(cs),1))],1); Q=mat2quat(M@Z); P=P.copy(); P[tc>=k+T,2]=.03
    if kind=='javelin':
        L=2.62; x=np.array([-1.56,-1.4,-.9,-.10,-.08,.08,.10,.55,.78,.80,L-1.56]); r=np.array([.004,.006,.0105,.0128,.0152,.0152,.0128,.0128,.0118,.0118,.002]); o=tube('jav',np.c_[0*x,0*x,x],r,mat('javm',(.85,.20,.03),.35),n=14); tube('javgrip',np.c_[0*x[3:7],0*x[3:7],x[3:7]],[.0135,.0162,.0162,.0135],mat('cord',(.8,.75,.6),.9),o); tube('javtip',np.c_[0*x[8:],0*x[8:],x[8:]],r[8:]+.001,STEEL,o)
        jd=lerp(d['jdir'],np.minimum(tc,k)); w=smooth(tc,k,k+.06)[:,None]; dv=unit(v); nose=unit(jd*(1-w)+dv*w); e=dv[-1] if tc[-1]>=k+T else dv[-1]; M=frame_z(nose); Q=mat2quat(M); P=P.copy(); st=tc>=k+T; tip=.98
        wob=np.where(st,.035*np.exp(-6*(tc-k-T))*np.sin(75*(tc-k-T)),0); P=P+0; 
        over=np.maximum(0,tip*(-nose[:,2])-P[:,2]); k2=np.argmax(over>.12) if (over>.12).any() else None        # the point goes 12 cm into the grass, then the javelin stops and shakes
        if k2: P[k2:]=P[k2]; Q[k2:]=Q[k2]; q=wob; h=.035*np.exp(-5*np.maximum(0,tc-tc[k2]))*np.sin(70*np.maximum(0,tc-tc[k2])); Mx=frame_z(nose[k2][None]+0*nose+np.c_[0*h,h,0*h]); Q[k2:]=mat2quat(Mx)[k2:]
    o.parent=c.E; key_object(o,P,Q,frames)
    if kind!='javelin': n=260 if kind=='shot' else 90; te=np.full(n,k+T)+np.linspace(0,.03,n); return spray(c,te,np.tile(d['land_at'],(n,1)).astype(float),.55 if kind=='shot' else .4,mat('turf',(.05,.055,.02),.95),1.1)
    return lambda t:None
exec(open(HERE+'/shots.py',encoding='utf-8').read())
