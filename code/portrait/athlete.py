"""Portrait study of the athlete:
MakeHuman CC0 head + painted complexion + sculpted wrinkles + skin that lets light through + real hair strands, rendered in Cycles.
python athlete.py OUT.png WIDTH HEIGHT SAMPLES [save]      1 unit = 1 cm, origin between the eyes, face looks towards -Y"""
import bpy as b, sys, random, numpy as np
from math import sin,cos,pi
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
OUT,W,H,SPP=sys.argv[1],*map(int,sys.argv[2:5]); SAVE='save' in sys.argv; CROP=[float(x) for x in sys.argv[-1][5:].split(',')] if sys.argv[-1].startswith('crop=') else None
import os; MH=Path(os.environ.get('MH_DATA',Path(__file__).resolve().parent.parent/'makehuman/data'))   # MakeHuman data folder
random.seed(100); rng=np.random.default_rng(100); R=random.uniform
# ---------------------------------------------------------------- the face
lines=(MH/'3dobjs/base.obj').read_text().splitlines()
v=np.array([[float(a) for a in l.split()[1:4]] for l in lines if l.startswith('v ')])
def target(n,w):
    for l in open(MH/'targets'/(n+'.target')):
        if l.strip() and l[0]!='#': i,*d=l.split(); v[int(i)]+=w*np.array(d[:3],float)
target('macrodetails/caucasian-male-young',1)
target('macrodetails/universal-male-young-maxmuscle-averageweight',.6); target('macrodetails/universal-male-young-averagemuscle-averageweight',.4)
FACE={'head/head-fat-decr':.5,'head/head-oval':.4,'head/head-scale-horiz-decr':.22,'chin/chin-width-incr':.25,'chin/chin-prominent-incr':.2,'chin/chin-bones-incr':.35,'nose/nose-hump-incr':.18,'nose/nose-width2-decr':.2,
 'nose/nose-point-width-decr':.2,'mouth/mouth-upperlip-volume-incr':.25,'mouth/mouth-lowerlip-volume-incr':.25,'mouth/mouth-cupidsbow-incr':.3,'forehead/forehead-temple-decr':.15}
for k,w in FACE.items(): target(k,w)
for s in 'lr':
    target(f'cheek/{s}-cheek-bones-incr',.4); target(f'cheek/{s}-cheek-volume-decr',.3); target(f'eyes/{s}-eye-bag-incr',.12)
EXPR={'eyebrows-left-inner-up':.42,'eyebrows-right-inner-up':.42,'eyebrows-left-down':.12,'eyebrows-right-down':.12,'mouth-compression':.10,'mouth-depression':.10,'eye-left-opened-up':.12,'eye-right-opened-up':.12,'nose-left-dilatation':.2,'nose-right-dilatation':.2}
for k,w in EXPR.items(): target('expression/units/caucasian/'+k,w)
grp={}; cur=None
for l in lines:
    if l.startswith('g '): cur=l[2:].strip(); grp.setdefault(cur,[])
    elif l.startswith('f '): grp[cur].append([int(t.split('/')[0])-1 for t in l.split()[1:]])
centre=lambda k:v[sorted({i for f in grp[k] for i in f})].mean(0)
org=centre('joint-l-eye').copy(); EX=abs(org[0])*10; org[0]=0; v=(v-org)*10
# ---------------------------------------------------------------- tools
b.ops.wm.read_factory_settings(use_empty=True); s=b.context.scene
def mat(n,rgb,rough=.5,metal=0,emit=0):
    m=b.data.materials.new(n); m.use_nodes=True; p=next(k for k in m.node_tree.nodes if k.type=='BSDF_PRINCIPLED')
    for k,x in (('Base Color',(*rgb,1)),('Roughness',rough),('Metallic',metal),('Emission Color',(*rgb,1)),('Emission Strength',emit)): p.inputs[k].default_value=x
    m['p']=p.name; return m
def nodes(m): t=m.node_tree; return t.nodes,t.links.new,t.nodes[m['p']]
def mesh(n,vs,fs,m,sub=0):
    me=b.data.meshes.new(n); me.from_pydata([tuple(p) for p in vs],[],fs); me.update(); o=b.data.objects.new(n,me); s.collection.objects.link(o); me.materials.append(m)
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    if sub:
        k=o.modifiers.new('s','SUBSURF'); k.levels=k.render_levels=sub; b.context.view_layer.objects.active=o; b.ops.object.modifier_apply(modifier='s')
    return o
def co(o): a=np.empty(len(o.data.vertices)*3,'f'); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
def nor(o): a=np.empty(len(o.data.vertices)*3,'f'); o.data.vertices.foreach_get('normal',a); return a.reshape(-1,3)
def strands(n,paths,rad,m):
    cu=b.data.curves.new(n,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=0
    for p in paths:
        sp=cu.splines.new('POLY'); sp.points.add(len(p)-1); q=np.ones((len(p),4),'f'); q[:,:3]=np.asarray(p)[:,:3]; sp.points.foreach_set('co',q.ravel()); sp.points.foreach_set('radius',np.asarray(p,'f')[:,3])
    o=b.data.objects.new(n,cu); s.collection.objects.link(o); cu.materials.append(m); return o
G=lambda dx,dz,sx,sz:np.exp(-(dx/sx)**2-(dz/sz)**2)
S=lambda t,a,z:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(z-a),0,1))
# ---------------------------------------------------------------- skin
def scalp(x,y,z):
    a=np.abs(x); line=np.interp(y,[-1.5,1,3,4.3,5.2,5.9,6.5,9.5,10.5,13,17],[5.75,5.7,4.9,3.0,.5,-.3,1.8,1.6,-1.8,-4.6,-5.6])
    edge=S(z-line+.35*np.sin(a*5.1+y*3)*.5+.2*np.sin(a*11.3),-.5,1.3); ear=1-S(a,7.6,8.0)*(z<2.2); return edge*ear*(z>-6.5)
skin=mat('Skin',(.5,.25,.17),.46); N,L,p=nodes(skin)
p.inputs['Subsurface Weight'].default_value=.36; p.inputs['Subsurface Scale'].default_value=.13; p.inputs['Subsurface Radius'].default_value=(1,.32,.16)
tc=N.new('ShaderNodeTexCoord').outputs['Object']
def tex(kind,scale,detail=2):
    t=N.new(kind); t.inputs['Scale'].default_value=scale; L(tc,t.inputs['Vector'])
    if 'Detail' in t.inputs: t.inputs['Detail'].default_value=detail
    return t
fine=tex('ShaderNodeTexNoise',5.5,6); blot=tex('ShaderNodeTexNoise',.9,4); lump=tex('ShaderNodeTexNoise',2.1,4); shine=tex('ShaderNodeTexNoise',7.5,4)
def math(op,a,c,d=None):
    m=N.new('ShaderNodeMath'); m.operation=op
    for k,x in enumerate((a,c,d)):
        if x is None: continue
        if isinstance(x,(int,float)): m.inputs[k].default_value=x
        else: L(x,m.inputs[k])
    return m.outputs[0]
warp=N.new('ShaderNodeVectorMath'); warp.operation='MULTIPLY_ADD'; L(fine.outputs[1],warp.inputs[0]); warp.inputs[1].default_value=(.10,.10,.10); L(tc,warp.inputs[2])       # bends the pattern so it never looks like a grid
def cells(kind,scale):
    q=N.new('ShaderNodeTexVoronoi'); q.feature=kind; q.inputs['Scale'].default_value=scale; L(warp.outputs[0],q.inputs['Vector']); return q.outputs['Distance']
pore=math('MULTIPLY',math('SUBTRACT',1,math('SMOOTH_MIN',math('MULTIPLY',cells('F1',5.6),3.3),1,.2)),1); small=math('SUBTRACT',1,math('MINIMUM',math('MULTIPLY',cells('F1',10.5),2.6),1))
crease=math('SUBTRACT',1,math('MINIMUM',math('MULTIPLY',cells('DISTANCE_TO_EDGE',4.2),7),1)); crease2=math('SUBTRACT',1,math('MINIMUM',math('MULTIPLY',cells('DISTANCE_TO_EDGE',8.5),6),1))
at=N.new('ShaderNodeVertexColor'); at.layer_name='Complexion'
def ramp(src,lo,hi,a,z):
    r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=lo; e[1].position=hi; e[0].color=(*a,1); e[1].color=(*z,1); L(src,r.inputs[0]); return r.outputs[0]
def mul(a,c):
    m=N.new('ShaderNodeMixRGB'); m.blend_type='MULTIPLY'; m.inputs[0].default_value=1; L(a,m.inputs[1]); L(c,m.inputs[2]); return m.outputs[0]
pa=N.new('ShaderNodeAttribute'); pa.attribute_name='Pores'; pm=math('MULTIPLY',pa.outputs['Fac'],math('ADD',.45,math('MULTIPLY',blot.outputs[0],1.0)))
col=mul(mul(at.outputs[0],ramp(fine.outputs[0],.32,.68,(.84,.75,.70),(1.09,1.08,1.07))),ramp(blot.outputs[0],.34,.66,(.99,.87,.84),(1.01,1.05,1.05)))
L(mul(mul(col,ramp(math('MULTIPLY',pore,pm),.3,1,(1,1,1),(.74,.61,.55))),ramp(crease,.4,1,(1,1,1),(.985,.965,.955))),p.inputs['Base Color'])
height=math('ADD',math('ADD',math('MULTIPLY',math('MULTIPLY',pore,pm),-1.25),math('MULTIPLY',crease,math('MULTIPLY',blot.outputs[0],-.34))),math('ADD',math('MULTIPLY',crease2,-.16),math('ADD',math('MULTIPLY',small,-.35),math('MULTIPLY',fine.outputs[0],.75))))
b0=N.new('ShaderNodeBump'); b0.inputs['Strength'].default_value=.7; b0.inputs['Distance'].default_value=.07; L(lump.outputs[0],b0.inputs['Height'])
b1=N.new('ShaderNodeBump'); b1.inputs['Strength'].default_value=1; b1.inputs['Distance'].default_value=.021; L(height,b1.inputs['Height']); L(b0.outputs[0],b1.inputs['Normal']); L(b1.outputs[0],p.inputs['Normal'])
wet=N.new('ShaderNodeAttribute'); wet.attribute_name='Oil'; L(math('ADD',wet.outputs['Fac'],math('MULTIPLY',math('SUBTRACT',shine.outputs[0],.5),.75)),p.inputs['Roughness'])
faces=[f for f in grp['body'] if all(v[i,1]>-36 and abs(v[i,0])<27 for i in f)]
idx=sorted({i for f in faces for i in f}); mp={k:i for i,k in enumerate(idx)}
body=mesh('Athlete (MakeHuman CC0)',[(x,-d,z) for x,z,d in v[idx]],[[mp[i] for i in f] for f in faces],skin,3)
P=co(body); X,Y,Z=P.T.copy(); A=np.abs(X); front=S(-Y,-4,0)*S(Z,-13,-11)
wr=0
for j in range(3): wr=wr+G(X,Z-(3.0+j*.62+.12*np.cos(A*1.1)+.05*np.sin(X*2.3+j)),3.3,.075)*(.030-.004*j)           # worry lines
wr=wr+.02*G(A-.42,Z-1.75,.1,.6)+.018*G(A-1.75+.5*(Z+4.9),Z+4.9,.16,1.1)
for j in range(2): wr=wr+.014*G(A-4.9,Z+.3+(A-4.3)*(.4*j-.2),.7,.05)
P[:,1]+=wr*front; body.data.vertices.foreach_set('co',P.ravel()); body.data.update()
blush=front*(G(A-3.9,Z+2.9,1.7,1.5)+.9*G(X,Z+3.6,1.0,1.0))+.8*S(A,6.4,7.4)*G(Y-6,Z+1.5,3,3.4)
lipz=G(X,Z+6.75,2.35,.55)*front; under=front*G(A-2.9,Z+1.15,1.4,.5); shave=front*S(-Z,5.0,7.0)*(1-lipz)*S(Z,-13,-10.5)
C=np.ones((len(P),4),'f'); C[:,:3]=(.60,.335,.235)
for f,c in ((blush,(.06,-.05,-.035)),(lipz,(-.09,-.125,-.075)),(under,(-.085,-.075,-.035)),(shave,(-.115,-.066,-.028)),(wr*30,(-.05,-.045,-.03))): C[:,:3]+=f[:,None]*np.array(c)
fre=np.zeros(len(P))
for _ in range(150):                                                                                                    # freckles from years of training outdoors
    fx,fz=rng.normal(0,3.1),rng.normal(-2.4,1.5); fre+=np.exp(-((X-fx)**2+(Z-fz)**2)/rng.uniform(.035,.075)**2)*rng.uniform(.3,1)
C[:,:3]*=1-np.clip(fre,0,1)[:,None]*front[:,None]*np.array([.16,.26,.3]); C=np.clip(C,.01,1); C[:,3]=1
a=body.data.color_attributes.new(name='Complexion',type='FLOAT_COLOR',domain='POINT'); a.data.foreach_set('color',C.ravel())
sc=scalp(X,Y,Z); C[:,:3]*=1-.55*np.clip(sc,0,1)[:,None]*np.array([.8,.9,1.]); a.data.foreach_set('color',C.ravel())
oil=.47-.15*front*(G(X,Z-4,3,2.2)+G(X,Z+2.5,.8,2.6)+.6*G(A-3.6,Z+1.9,1.2,1))-.16*lipz-.05*S(-Z,9,14)
por=.42+front*(.75*G(X,Z+3.4,1.25,1.5)+.55*G(A-2.6,Z+3.1,1.5,1.4)+.35*G(X,Z-3,2.4,1.4)+.3*G(X,Z+9,1.6,1))-.30*lipz
a=body.data.attributes.new('Pores','FLOAT','POINT'); a.data.foreach_set('value',por.astype('f'))
a=body.data.attributes.new('Oil','FLOAT','POINT'); a.data.foreach_set('value',oil.astype('f'))
b.context.view_layer.update(); tree=BVHTree.FromObject(body,b.context.evaluated_depsgraph_get())
def hit(x,z): q=tree.ray_cast((x,-30,z),(0,1,0))[0]; return q.y if q else 99
print('eye x',round(EX,2),'| top',P[:,2].max().round(1),'| front y at z',[(z,round(hit(0,z),2)) for z in (6,4,2,0,-2,-4,-6,-7,-9,-10)],flush=True)
# ---------------------------------------------------------------- eyes: white, sunken iris, clear cornea
RE,RI=1.5,.6
def eyeball(sg):
    n,m=96,72; vs=[];fs=[];cols=[]; ti=np.arcsin(RI/RE)
    for j in range(m+1):
        t=(j/40*ti*1.12) if j<=40 else ti*1.12+(j-40)/(m-40)*(pi-ti*1.12)
        for i in range(n):
            f=2*pi*i/n; r=RE*sin(t); y=-RE*cos(t); q=r/RI
            if q<1: y+=.17*(1-q**4)
            vs.append((r*cos(f),y,r*sin(f)))
            if q<.40: c=(.002,.002,.003)
            elif q<1:
                k=.62+.5*(.5+.5*sin(f*37+3*sin(f*5)))*(.5+.5*sin(f*71+q*4)); warm=S(q,.62,.42); c=np.array((.075,.17,.27))*(1-warm)+np.array((.20,.15,.07))*warm; c=c*k*1.25*(1-.86*S(q,.84,1)); c=tuple(c)
            else: red=S(r,.7,1.45); c=(.62-.08*red,.56-.2*red,.53-.2*red); e=S(q,1.12,1); c=tuple(np.array(c)*(1-.7*e))
            cols.append((*c,1))
            if j: a0=(j-1)*n+i;a1=(j-1)*n+(i+1)%n; fs.append((a0,a1,a1+n,a0+n))
    me=mat('Eye',(1,1,1),.3); N,L,p=nodes(me); k=N.new('ShaderNodeVertexColor'); k.layer_name='c'; L(k.outputs[0],p.inputs['Base Color']); p.inputs['Subsurface Weight'].default_value=.1; p.inputs['Subsurface Scale'].default_value=.1
    o=mesh('Eye',vs,fs,me); a=o.data.color_attributes.new(name='c',type='FLOAT_COLOR',domain='POINT'); a.data.foreach_set('color',np.array(cols,'f').ravel())
    vs2=[]
    for x,y,z in vs:
        r=(x*x+z*z)**.5; t=np.arctan2(r,1) ; bul=.15*S(r,.82,0) if y<0 else 0; d=np.array((x,-(max(RE*RE-r*r,0))**.5 if y<0 else y,z)); vs2.append(tuple(d*1.006+np.array((0,-bul,0))))
    c=b.data.materials.new('Cornea'); c.use_nodes=True; T=c.node_tree; T.nodes.clear(); g=T.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.03; tr=T.nodes.new('ShaderNodeBsdfTransparent'); fr=T.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value=1.38; mx=T.nodes.new('ShaderNodeMixShader'); ou=T.nodes.new('ShaderNodeOutputMaterial')
    T.links.new(fr.outputs[0],mx.inputs[0]);T.links.new(tr.outputs[0],mx.inputs[1]);T.links.new(g.outputs[0],mx.inputs[2]);T.links.new(mx.outputs[0],ou.inputs[0])
    o2=mesh('Cornea',vs2,fs,c)
    for q in (o,o2): q.location=(sg*EX,0,0); q.rotation_euler=(.02,0,-.16+sg*.015)      # he looks a little to our left, down the track
for sg in (-1,1): eyeball(sg)
# ---------------------------------------------------------------- hair
def hairmat(n,mel,red): 
    m=b.data.materials.new(n); m.use_nodes=True; T=m.node_tree; T.nodes.clear(); h=T.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='MELANIN'; ou=T.nodes.new('ShaderNodeOutputMaterial')
    for k,x in (('Melanin',mel),('Melanin Redness',red),('Roughness',.32),('Radial Roughness',.45),('Random Color',.25),('Random Roughness',.2)):
        if k in h.inputs: h.inputs[k].default_value=x
    T.links.new(h.outputs[0],ou.inputs[0]); return m
blond=[hairmat(f'Blond {i}',m,r) for i,(m,r) in enumerate(((.20,.12),(.30,.16),(.44,.2),(.62,.25)))]; browm=[hairmat(f'Brow {i}',m,.22) for i,m in enumerate((.34,.48,.64))]; lashm=hairmat('Lash',.95,.3)
def grow(roots,length,lift,flow,curl,n=8):
    out=[]
    for q,nn in roots:
        d=np.array(flow(q),float); d-=nn*d.dot(nn); d/=np.linalg.norm(d)+1e-6; Lh=length(q); lf=lift(q); w=rng.normal(0,.22,3); ph=R(0,6.28); pt=[]; pos=q.copy(); g=nn*lf+d*(1-lf)+w; g/=np.linalg.norm(g); th=R(.7,1.25)
        for j in range(n):
            u=j/(n-1); pt.append((*pos,th*(1-u**3*.85))); g=g+d*.16+np.array((0,0,-.05))+curl*np.array((sin(ph+u*7),cos(ph+u*6),sin(ph+u*5)))*.2; 
            c=tree.find_nearest(V(pos),1.2)
            if c[0] is not None:
                nr=np.array(c[1]); dist=(pos-np.array(c[0])).dot(nr)
                if dist<.10+.25*u: g=g+nr*max(0,-g.dot(nr))*1.1+nr*.12
            g/=np.linalg.norm(g); pos=pos+g*Lh/(n-1)
        out.append(pt)
    return out
fa=np.array([list(q.vertices) for q in body.data.polygons]); PN=nor(body); tri=np.concatenate([fa[:,[0,1,2]],fa[:,[0,2,3]]])
def sample(n,weight):
    c=P[tri].mean(1); w=weight(*c.T); ar=np.linalg.norm(np.cross(P[tri[:,1]]-P[tri[:,0]],P[tri[:,2]]-P[tri[:,0]]),axis=1)/2*w; k=rng.choice(len(tri),n,p=ar/ar.sum()); r1,r2=np.sqrt(rng.random(n)),rng.random(n); B=np.stack([1-r1,r1*(1-r2),r1*r2],1)
    pt=(P[tri[k]]*B[:,:,None]).sum(1); nn=(PN[tri[k]]*B[:,:,None]).sum(1); nn/=np.linalg.norm(nn,axis=1)[:,None]; return list(zip(pt,nn))
def lenh(q): top=float(S(q[2],5.5,9.5)); return (.8+2.5*top)*R(.55,1.15)
def flow(q):
    top=float(S(q[2],5.5,9.0)); fr=float(S(-q[1],-4,1)); n1=sin(q[0]*1.3+q[1]*.7)+.6*sin(q[0]*2.9-q[1]*1.7); return np.array((.8*top+.25*n1*top+.1*q[0]/8,-.30*top+.3*n1*top*.6+.6*(1-top),-.95*(1-top)+.12*top*fr))
roots=sample(62000,scalp); hair=grow(roots,lenh,lambda q:.10+.20*float(S(q[2],5.0,8.5)),flow,.6,8)
# hair falls in locks: every strand leans towards the nearest of 850 leading strands, more so at its tip
from mathutils.kdtree import KDTree
HA=np.array(hair,'f'); lead=rng.choice(len(HA),850,replace=False); kd=KDTree(len(lead))
for i,k in enumerate(lead): kd.insert(HA[k,0,:3],i)
kd.balance(); uu=np.linspace(0,1,HA.shape[1])[:,None]**1.4
for k in range(len(HA)):
    g=HA[lead[kd.find(HA[k,0,:3])[1]]]; top=float(S(HA[k,0,2],4.5,8)); HA[k,:,:3]+=(g[:,:3]+(HA[k,0,:3]-g[0,:3])*.30-HA[k,:,:3])*uu*(.25+.5*top)*rng.uniform(.6,1.1)
hair=HA
pick=rng.choice(4,len(hair),p=(.3,.34,.24,.12))
for i in range(4): strands('Hair',[h for h,k in zip(hair,pick) if k==i],.0068,blond[i])
br=[]
for sg in (-1,1):
    for _ in range(560):
        u=R(0,1); x=1.15+3.75*u; zc=1.62+.62*sin(min(u*1.25,1)*pi*.62)-.62*max(u-.72,0)*2.2; z=zc+random.gauss(0,.24*(1-.5*u)); y=hit(sg*x,z)
        if y>4: continue
        d=np.array((sg*(.35+.75*u),.05+.35*u,.75*(1-u)**1.4-.18*u+random.gauss(0,.12))); d/=np.linalg.norm(d); Lh=R(.45,.85)*(1-.3*u); q=np.array((sg*x,y+.01,z)); br.append([(*(q+d*Lh*k/4+np.array((0,-.09*sin(pi*k/4*.8)-.02,0))),1-.2*k) for k in range(5)])
pk=rng.integers(0,3,len(br))
for i in range(3): strands('Brows',[h for h,k in zip(br,pk) if k==i],.0048,browm[i])
def bz(x,y,z): a=np.abs(x); return (y<6.5)*S(-z,4.3,6.8)*S(z,-13.5,-11.2)*(1-np.exp(-(x/2.5)**4-((z+6.75)/.62)**4))*(1-.8*np.exp(-((a-3.6)/1.6)**2-((z+4.6)/1.6)**2))
st=grow(sample(9000,bz),lambda q:R(.05,.17),lambda q:.45,lambda q:(q[0]*.05,-.1,-1),0,3); strands('Stubble',st,.0052,browm[1])
fz=grow(sample(7000,lambda x,y,z:(y<9)*(z>-11)*(z<6)*1.),lambda q:R(.06,.16),lambda q:.35,lambda q:(q[0]*.2,.2,-1),.2,3); strands('Peach fuzz',fz,.0014,blond[0])
# lashes grow from the real lid edge: the first skin met going out from the eye centre
la=[]
for sg in (-1,1):
    c=np.array((sg*EX,0,0))
    for up,n,Lm in ((1,130,.62),(-1,70,.3)):
        for _ in range(n):
            u=R(-1,1); x=c[0]+u*1.38; last=None
            for z in np.linspace(0,up*1.3,80):
                y=hit(x,z)
                if y<-(max(RE*RE-(x-c[0])**2-z*z,0))**.5-.01: last=(y,z); break
            if last is None: continue
            y,z=last; Lh=Lm*R(.7,1.1)*(1-.25*abs(u)); out=np.array((sg*.12+.32*u,-.9,.25*up)); q=np.array((x,y+.03,z)); la.append([(*(q+out*Lh*t+np.array((0,0,up*.55*Lh*t*t))),1-.85*t) for t in np.linspace(0,1,6)])
strands('Lashes',la,.0085,lashm)
# sweat: small clear beads on forehead, temples, nose and neck, plus two that have started to run
sw=b.data.materials['Cornea']
def drop(q,nn,rr,run=0):
    b.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=1,location=q+nn*rr*.1); o=b.context.object; o.scale=(rr,rr*(1+run),rr*.7); o.rotation_mode='QUATERNION'; o.rotation_quaternion=V(nn).to_track_quat('Z','Y'); o.data.materials.append(sw); o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool))
for q,nn in sample(170,lambda x,y,z:(y<6.5)*(.9*G(x,z-4.2,4.2,1.3)+.45*G(np.abs(x)-5.4,z-1,1,2.2)+.3*G(x,z+3,.8,1.4)+.35*G(x,z+5.6,2,.35)+.10*S(-z,10,12)*(z>-18))): drop(q,nn,R(.014,.030),R(0,.35))
# ---------------------------------------------------------------- running vest cut from the body surface
def cloth(n,rgb,rough=.62):
    m=mat(n,rgb,rough); N,L,p=nodes(m); p.inputs['Sheen Weight'].default_value=.25; t=N.new('ShaderNodeTexCoord'); w=None
    vo=N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=7.5; vo.inputs['Randomness'].default_value=.12; L(t.outputs['Object'],vo.inputs['Vector']); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.45; no.inputs['Detail'].default_value=3; L(t.outputs['Object'],no.inputs['Vector'])
    k1=N.new('ShaderNodeBump'); k1.inputs['Strength'].default_value=.55; k1.inputs['Distance'].default_value=.03; L(vo.outputs['Distance'],k1.inputs['Height']); k2=N.new('ShaderNodeBump'); k2.inputs['Strength'].default_value=.6; k2.inputs['Distance'].default_value=.5; L(no.outputs[0],k2.inputs['Height']); L(k1.outputs[0],k2.inputs['Normal']); L(k2.outputs[0],p.inputs['Normal']); return m
navy=cloth('Vest',(.012,.035,.16)); gold=cloth('Trim',(.85,.48,.04))
def vest(q): x,y,z=q; a=abs(x); neck=9.5+3.0*float(S(-y,-7.5,1)); f1=((a/7.6)**2+((z+9.5)/neck)**2)**.5*7.6-7.6 if z<0 else -5; arm=13.4+max(0,(z+22))*.10; return min(f1,arm-a+max(0,-z-24)*.9)
bn=nor(body); F=np.array([vest(q) for q in P]); keep=(F[fa]>0).any(1)&(P[fa][:,:,2]<-8).all(1); vf=fa[keep]; used=np.unique(vf); m2={k:i for i,k in enumerate(used)}; pos=(P+bn*.28).copy()
nb={}
for f in vf:
    for i in range(4): nb.setdefault(f[i],set()).update((f[i-1],f[(i+1)%4]))
for k in used:
    if F[k]<0:
        c=[j for j in nb[k] if F[j]>0]
        if c: j=max(c,key=lambda j:F[j]); t=F[j]/(F[j]-F[k]); pos[k]=(P[j]+bn[j]*.28)*(1-t)+(P[k]+bn[k]*.28)*t
top=mesh('Vest',pos[used],[[m2[i] for i in f] for f in vf],navy)

import collections
cnt=collections.Counter(tuple(sorted(e)) for f in vf for e in zip(f,np.roll(f,-1))); adj=collections.defaultdict(list)
for (q,w),n in cnt.items():
    if n==1 and min(P[q,2],P[w,2])>-33: adj[q].append(w); adj[w].append(q)
seen=set()
for a0 in sorted(adj,key=lambda k:len(adj[k])):
    if a0 in seen: continue
    loop=[a0]; seen.add(a0)
    while True:
        c=[j for j in adj[loop[-1]] if j not in seen]
        if not c: break
        loop.append(c[0]); seen.add(c[0])
    if len(loop)<20: continue
    q=pos[loop]+bn[loop]*.10; closed=loop[0] in adj[loop[-1]]
    for _ in range(14): q=(np.roll(q,1,0)+2*q+np.roll(q,-1,0))/4 if closed else np.vstack([q[:1],(q[:-2]+2*q[1:-1]+q[2:])/4,q[-1:]])
    if closed: q=np.vstack([q,q[:1]])
    for off in (0,.34,.68): strands('Binding',[[(*(x+np.array((0,0,-off*.75 if abs(x[0])<9 else -off*.2))+np.array((-np.sign(x[0])*off*.75 if abs(x[0])>=9 else 0,-off*.12,0))),1) for x in q]],.24,gold); b.context.scene.collection.objects[-1].data.bevel_resolution=3
k=top.modifiers.new('t','SOLIDIFY'); k.thickness=.12; k.offset=1
# ---------------------------------------------------------------- the stadium behind him, far out of focus
sky=mat('Night',(.01,.026,.05),.8,0,.55); b.ops.mesh.primitive_plane_add(size=1,location=(0,420,0),rotation=(pi/2,0,0)); o=b.context.object; o.scale=(900,700,1); o.data.materials.append(sky)
def bulb(x,y,z,r,c,e):
    b.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=r,location=(x,y,z)); b.context.object.data.materials.append(mat('Light',c,.4,0,e))
for i in range(9): bulb(30+(i%3)*7,330,26+(i//3)*7,1.9,(1,.86,.66),22)
for i in range(6): bulb(138+(i%3)*7,330,18+(i//3)*7,1.7,(.72,.86,1),14)
for i in range(75): bulb(R(5,170),R(280,340),R(-95,-28),R(.5,1.7),random.choice([(1,.5,.16),(.95,.7,.3),(.2,.5,.9),(.9,.2,.15)]),R(2,9))
# ---------------------------------------------------------------- light: warm floodlight in front, cold one behind
def light(loc,en,c,size,aim=(0,0,-3)):
    d=b.data.lights.new('L','AREA'); d.energy=en; d.color=c; d.shape='DISK'; d.size=size; o=b.data.objects.new('L',d); s.collection.objects.link(o); o.location=loc; o.rotation_euler=(V(aim)-V(loc)).to_track_quat('-Z','Y').to_euler()
light((-44,-22,18),25000,(1,.66,.42),16); light((26,24,18),42000,(.45,.68,1),14); light((30,-30,20),3200,(.55,.74,1),34); light((-26,22,14),13000,(1,.62,.34),10); light((-6,-46,4),700,(1,.84,.7),6); light((0,-26,-26),900,(1,.45,.3),24)
s.world=b.data.worlds.new('w'); s.world.color=(.022,.034,.058)
b.ops.object.camera_add(location=(-24,-92,-1)); cam=b.context.object; s.camera=cam; aim=V((.6,2,-3.6)); cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=95
cam.data.dof.use_dof=True; cam.data.dof.focus_distance=(V((-2.6,-1.4,0))-cam.location).length; cam.data.dof.aperture_fstop=.075; cam.data.dof.aperture_blades=9
s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=SPP; c.max_bounces=6; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.use_adaptive_sampling=True; c.adaptive_threshold=.02
s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=W,H,100; s.view_settings.look='AgX - Medium High Contrast'; s.render.filepath=str(Path(OUT).resolve()); s.unit_settings.scale_length=.01
c.denoising_prefilter='ACCURATE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'
if CROP: s.render.use_border=s.render.use_crop_to_border=True; s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=CROP
if SAVE: b.ops.wm.save_as_mainfile(filepath=str(Path(OUT).resolve().with_suffix('.blend')))
b.ops.render.render(write_still=True)
