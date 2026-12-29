"""Realistic athletes for Blender: skin, eyes, hair and kit from the approved portrait, on the body of human.py, moved by the skeleton of rig.py.
Made partly from portrait/athlete.py. Heads are built in centimetres around the eyes (face towards -Y) and then carried by the head bone."""
import bpy as b, random, collections, numpy as np
from math import sin,cos,pi
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import human
from human import Human,SEG,SI,SHAPES,wsum
from rig import Rig
s=b.context.scene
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
def scalp(x,y,z):
    a=np.abs(x); line=np.interp(y,[-1.5,1,3,4.3,5.2,5.9,6.5,9.5,10.5,13,17],[5.75,5.7,4.9,3.0,.5,-.3,1.8,1.6,-1.8,-4.6,-5.6])
    edge=S(z-line+.35*np.sin(a*5.1+y*3)*.5+.2*np.sin(a*11.3),-.5,1.3); ear=1-S(a,7.6,8.0)*(z<2.2); return edge*ear*(z>-6.5)

def cloth(n,rgb,rough=.62,trim=None,lim=.01,sole=False):
    m=mat(n,rgb,rough); N,L,p=nodes(m); p.inputs['Sheen Weight'].default_value=.25; t=N.new('ShaderNodeAttribute'); t.attribute_name='Rest'
    vo=N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=7.5; vo.inputs['Randomness'].default_value=.12; L(t.outputs['Vector'],vo.inputs['Vector']); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.45; no.inputs['Detail'].default_value=3; L(t.outputs['Vector'],no.inputs['Vector'])
    k1=N.new('ShaderNodeBump'); k1.inputs['Strength'].default_value=.55; k1.inputs['Distance'].default_value=0.0003; L(vo.outputs['Distance'],k1.inputs['Height']); k2=N.new('ShaderNodeBump'); k2.inputs['Strength'].default_value=.6; k2.inputs['Distance'].default_value=0.005; L(no.outputs[0],k2.inputs['Height']); L(k1.outputs[0],k2.inputs['Normal']); L(k2.outputs[0],p.inputs['Normal'])
    if trim is not None:
        e=N.new('ShaderNodeAttribute'); e.attribute_name='Edge'; c=N.new('ShaderNodeMath'); c.operation='LESS_THAN'; c.inputs[1].default_value=lim; L(e.outputs['Fac'],c.inputs[0]); x=N.new('ShaderNodeMixRGB'); x.inputs[1].default_value=(*rgb,1); x.inputs[2].default_value=(*trim,1); L(c.outputs[0],x.inputs[0]); L(x.outputs[0],p.inputs['Base Color'])
    return m
def refine(name,VV,W,F,sub):
    "Blender smooths the mesh and carries the skeleton weights along"
    me=b.data.meshes.new(name); me.from_pydata(VV.tolist(),[],F); o=b.data.objects.new(name,me); s.collection.objects.link(o)
    for i in range(W.shape[1]): me.attributes.new(f'w{i}','FLOAT','POINT').data.foreach_set('value',W[:,i].astype('f'))
    m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=sub; b.context.view_layer.objects.active=o; b.ops.object.modifier_apply(modifier='s'); me=o.data; n=len(me.vertices); w=np.empty((n,W.shape[1]),'f')
    for i in range(W.shape[1]): t=np.empty(n,'f'); me.attributes[f'w{i}'].data.foreach_get('value',t); w[:,i]=t
    for i in range(W.shape[1]): me.attributes.remove(me.attributes[f'w{i}'])
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); return o,co(o).astype(float),w/np.maximum(w.sum(1,keepdims=True),1e-6)
def rest_attr(o,R): o.data.attributes.new('Rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',(R*100).astype('f').ravel())
def S0(t,x,y): u=np.clip((t-x)/(y-x),0,1); return u*u*(3-2*u)
def cut_cloth(V0,W0,F,f,off,smooth=0):
    "cloth cut from the body surface where f>0, with a clean edge"
    F=np.array(F); val=np.array([f(p) for p in V0]); keep=(val[F]>0).any(1); vf=F[keep]; used=np.unique(vf); m={k:i for i,k in enumerate(used)}; nb=collections.defaultdict(set)
    N=np.zeros_like(V0); fn=np.cross(V0[F[:,2]]-V0[F[:,0]],V0[F[:,3]]-V0[F[:,1]])
    for i in range(4): np.add.at(N,F[:,i],fn)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    for q in vf:
        for i in range(4): nb[q[i]].update((q[i-1],q[(i+1)%4]))
    P=V0+N*off; Q=P.copy(); W=W0.copy()
    for k in used:
        if val[k]<0:
            c=[j for j in nb[k] if val[j]>0]
            if c: j=max(c,key=lambda j:val[j]); t=val[j]/(val[j]-val[k]); Q[k]=P[j]*(1-t)+P[k]*t; W[k]=W0[j]*(1-t)+W0[k]*t
    Q=Q[used]; idx=[[m[i] for i in q] for q in vf]
    ec=collections.Counter(tuple(sorted((q[i],q[i-1]))) for q in idx for i in range(4)); inner=np.ones(len(Q),bool); inner[[i for e,c in ec.items() if c==1 for i in e]]=False
    bn=collections.defaultdict(list)
    for (i,j),c in ec.items():
        if c==1: bn[i].append(j); bn[j].append(i)
    bi=[i for i in bn if len(bn[i])==2]; bj=np.array([bn[i] for i in bi]).reshape(-1,2)
    W=W[used]
    for _ in range(16): Q[bi]=.5*Q[bi]+.25*(Q[bj[:,0]]+Q[bj[:,1]]); W[bi]=.5*W[bi]+.25*(W[bj[:,0]]+W[bj[:,1]])      # an even hem that also moves evenly
    for _ in range(smooth): A=np.zeros_like(Q); n=np.zeros(len(Q)); fi=np.array(idx); [(np.add.at(A,fi[:,i],Q[fi[:,(i+1)%4]]),np.add.at(n,fi[:,i],1)) for i in range(4)]; A=A/n[:,None]; Q[inner]=.5*Q[inner]+.5*A[inner]
    for _ in range(6*(smooth<50)): A=np.zeros_like(W); n=np.zeros(len(W)); fi=np.array(idx); [(np.add.at(A,fi[:,i],W[fi[:,(i+1)%4]]),np.add.at(n,fi[:,i],1)) for i in range(4)]; W=.5*W+.5*A/n[:,None]   # cloth bridges small folds of the skin
    return Q,W,idx,val[used]
def _lr(d): return {k.replace('*',q):w for k,w in d.items() for q in ('left','right')}
MOODS={'open':{'mouth-open':.85},
 'shout':{'mouth-open':1.0,**_lr({'mouth-corner-puller':.35})} ,
 'joy':_lr({'mouth-corner-puller':.85,'eye-*-slit':.25}),
 'pain':{**_lr({'eye-*-slit':.85,'mouth-corner-puller':.35,'eyebrows-*-down':.5}),'mouth-retraction':.5,'mouth-open':.25},
 'sad':{**_lr({'eyebrows-*-inner-up':.7,'eye-*-slit':.35}),'mouth-depression':.55},
 'blink':_lr({'eye-*-closure':1.0})}
class Athlete:
    def __init__(a,name,kit=(.012,.035,.16),trim=(.85,.48,.04),tone=None,melanin=((.20,.12),(.30,.16),(.44,.2),(.62,.25)),detail=2,dense=1.,fuzz=True,face=None,expr=None,shoe=(.85,.85,.85),bib=None,hairlen=1.,tape=True,moods=True,muscle=.75,iris=((.075,.17,.27),(.20,.15,.07)),wave=.6,beard=0.,brow=(.34,.48,.64)):
        a.nm=name; random.seed(100); rng=np.random.default_rng(100); R=random.uniform; made=[]
        ex={'eyebrows-left-inner-up':.42,'eyebrows-right-inner-up':.42,'eyebrows-left-down':.12,'eyebrows-right-down':.12,'mouth-compression':.10,'mouth-depression':.10,'nose-left-dilatation':.2,'nose-right-dilatation':.2} if expr is None else expr
        a.H=H=Human(expr=ex,muscle=muscle) if face is None else Human(face=face,expr=ex,muscle=muscle); a.rig=Rig(name+'_rig'); a.parts=[]; a.k=k=H.k/10; ey=(H.eye['L']+H.eye['R'])/2; EX=abs(H.eye['L'][1])/k
        def keep(fn):
            def g(*x): o=fn(*x); made.append(o); return o
            return g
        body,VV,W=refine(name+' body',H.V,H.W,H.F,detail); a.body=body; a.V,a.W=VV,W; rest_attr(body,VV); a.parts.append((body,VV,W))
        me=body.data; HF=[list(q.vertices) for q in me.polygons]; toh=lambda p:np.stack([(p[:,1]-ey[1])/k,-(p[:,0]-ey[0])/k,(p[:,2]-ey[2])/k],1)      # to the portrait's centimetres
        a.toh=toh; hc=toh(VV); me.vertices.foreach_set('co',hc.astype('f').ravel()); me.update(); body.name=name+' body'
        skin=mat('Skin',(.5,.25,.17),.46); N,L,p=nodes(skin)
        p.inputs['Subsurface Weight'].default_value=.36; p.inputs['Subsurface Scale'].default_value=0.0013; p.inputs['Subsurface Radius'].default_value=(1,.32,.16)
        ra=N.new('ShaderNodeAttribute'); ra.attribute_name='Rest'; tc=ra.outputs['Vector']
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
        b0=N.new('ShaderNodeBump'); b0.inputs['Strength'].default_value=.7; b0.inputs['Distance'].default_value=0.0007; L(lump.outputs[0],b0.inputs['Height'])
        b1=N.new('ShaderNodeBump'); b1.inputs['Strength'].default_value=1; b1.inputs['Distance'].default_value=0.00021; L(height,b1.inputs['Height']); L(b0.outputs[0],b1.inputs['Normal']); L(b1.outputs[0],p.inputs['Normal'])
        wet=N.new('ShaderNodeAttribute'); wet.attribute_name='Oil'; L(math('ADD',wet.outputs['Fac'],math('MULTIPLY',math('SUBTRACT',shine.outputs[0],.5),.75)),p.inputs['Roughness'])
        P=co(body); X,Y,Z=P.T.copy(); mf=H.mouth0/H.mouth; Z=np.where(Z<0,Z*mf,Z); A=np.abs(X); front=S(-Y,-4,0)*S(Z,-13,-11)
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
        ca=body.data.color_attributes.new(name='Complexion',type='FLOAT_COLOR',domain='POINT'); ca.data.foreach_set('color',C.ravel())
        sc=scalp(X,Y,Z); C[:,:3]*=1-.55*np.clip(sc,0,1)[:,None]*np.array([.8,.9,1.]); ca.data.foreach_set('color',C.ravel())
        oil=.47-.15*front*(G(X,Z-4,3,2.2)+G(X,Z+2.5,.8,2.6)+.6*G(A-3.6,Z+1.9,1.2,1))-.16*lipz-.05*S(-Z,9,14)
        por=.42+front*(.75*G(X,Z+3.4,1.25,1.5)+.55*G(A-2.6,Z+3.1,1.5,1.4)+.35*G(X,Z-3,2.4,1.4)+.3*G(X,Z+9,1.6,1))-.30*lipz
        ca=body.data.attributes.new('Pores','FLOAT','POINT'); ca.data.foreach_set('value',por.astype('f'))
        ca=body.data.attributes.new('Oil','FLOAT','POINT'); ca.data.foreach_set('value',oil.astype('f'))

        if tone is not None: C[:,:3]*=np.array(tone); body.data.color_attributes['Complexion'].data.foreach_set('color',C.astype('f').ravel())
        me.materials.append(skin); P=np.where((P[:,2]>-14)[:,None],P,hc); a.V=VV=np.stack([-P[:,1]*k+ey[0],P[:,0]*k+ey[1],P[:,2]*k+ey[2]],1); a.parts[0]=(body,VV,W); W0b=W
        body.data.vertices.foreach_set('co',P.astype('f').ravel()); body.data.update(); b.context.view_layer.update(); hd=np.array(HF); hd=hd[(P[hd][:,:,2]>-20).all(1)]; HF=hd; tree=BVHTree.FromPolygons([tuple(p) for p in P],hd.tolist())
        def hit(x,z): q=tree.ray_cast((x,-30,z),(0,1,0))[0]; return q.y if q else 99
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
                        k=.62+.5*(.5+.5*sin(f*37+3*sin(f*5)))*(.5+.5*sin(f*71+q*4)); warm=S(q,.62,.42); c=np.array(iris[0])*(1-warm)+np.array(iris[1])*warm; c=c*k*1.25*(1-.86*S(q,.84,1)); c=tuple(c)
                    else: red=S(r,.7,1.45); c=(.62-.08*red,.56-.2*red,.53-.2*red); e=S(q,1.12,1); c=tuple(np.array(c)*(1-.7*e))
                    cols.append((*c,1))
                    if j: a0=(j-1)*n+i;a1=(j-1)*n+(i+1)%n; fs.append((a0,a1,a1+n,a0+n))
            me=mat('Eye',(1,1,1),.3); N,L,p=nodes(me); k=N.new('ShaderNodeVertexColor'); k.layer_name='c'; L(k.outputs[0],p.inputs['Base Color']); p.inputs['Subsurface Weight'].default_value=.1; p.inputs['Subsurface Scale'].default_value=0.001
            o=mesh('Eye',vs,fs,me); ca=o.data.color_attributes.new(name='c',type='FLOAT_COLOR',domain='POINT'); ca.data.foreach_set('color',np.array(cols,'f').ravel())
            vs2=[]
            for x,y,z in vs:
                r=(x*x+z*z)**.5; t=np.arctan2(r,1) ; bul=.15*S(r,.82,0) if y<0 else 0; d=np.array((x,-(max(RE*RE-r*r,0))**.5 if y<0 else y,z)); vs2.append(tuple(d*1.006+np.array((0,-bul,0))))
            c=b.data.materials.new('Cornea'); c.use_nodes=True; T=c.node_tree; T.nodes.clear(); g=T.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.03; tr=T.nodes.new('ShaderNodeBsdfTransparent'); fr=T.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value=1.38; mx=T.nodes.new('ShaderNodeMixShader'); ou=T.nodes.new('ShaderNodeOutputMaterial')
            T.links.new(fr.outputs[0],mx.inputs[0]);T.links.new(tr.outputs[0],mx.inputs[1]);T.links.new(g.outputs[0],mx.inputs[2]);T.links.new(mx.outputs[0],ou.inputs[0])
            o2=mesh('Cornea',vs2,fs,c)
            for q in (o,o2): q.location=(sg*EX,0,0); q['eye']=sg; made.append(q)
        for sg in (-1,1): eyeball(sg)
        def hairmat(n,mel,red): 
            m=b.data.materials.new(n); m.use_nodes=True; T=m.node_tree; T.nodes.clear(); h=T.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='MELANIN'; ou=T.nodes.new('ShaderNodeOutputMaterial')
            for k,x in (('Melanin',mel),('Melanin Redness',red),('Roughness',.32),('Radial Roughness',.45),('Random Color',.25),('Random Roughness',.2)):
                if k in h.inputs: h.inputs[k].default_value=x
            T.links.new(h.outputs[0],ou.inputs[0]); return m
        blond=[hairmat(f'Blond {i}',m,r) for i,(m,r) in enumerate(melanin)]; browm=[hairmat(f'Brow {i}',m,.22) for i,m in enumerate(brow)]; lashm=hairmat('Lash',.95,.3)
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
        fa=np.array(HF); PN=nor(body); tri=np.concatenate([fa[:,[0,1,2]],fa[:,[0,2,3]]])
        def sample(n,weight):
            c=P[tri].mean(1); w=weight(*c.T); ar=np.linalg.norm(np.cross(P[tri[:,1]]-P[tri[:,0]],P[tri[:,2]]-P[tri[:,0]]),axis=1)/2*w; k=rng.choice(len(tri),n,p=ar/ar.sum()); r1,r2=np.sqrt(rng.random(n)),rng.random(n); B=np.stack([1-r1,r1*(1-r2),r1*r2],1)
            pt=(P[tri[k]]*B[:,:,None]).sum(1); nn=(PN[tri[k]]*B[:,:,None]).sum(1); nn/=np.linalg.norm(nn,axis=1)[:,None]; return list(zip(pt,nn))
        def lenh(q): top=float(S(q[2],5.5,9.5)); return hairlen*(.8+2.5*top)*R(.55,1.15)
        def flow(q):
            top=float(S(q[2],5.5,9.0)); fr=float(S(-q[1],-4,1)); n1=sin(q[0]*1.3+q[1]*.7)+.6*sin(q[0]*2.9-q[1]*1.7); return np.array((.8*top+.25*n1*top+.1*q[0]/8,-.30*top+.3*n1*top*.6+.6*(1-top),-.95*(1-top)+.12*top*fr))
        roots=sample(int(62000*dense),scalp); hair=grow(roots,lenh,lambda q:.10+.20*float(S(q[2],5.0,8.5)),flow,wave,8)
        # hair falls in locks: every strand leans towards the nearest of 850 leading strands, more so at its tip
        from mathutils.kdtree import KDTree
        HA=np.array(hair,'f'); lead=rng.choice(len(HA),850,replace=False); kd=KDTree(len(lead))
        for i,k in enumerate(lead): kd.insert(HA[k,0,:3],i)
        kd.balance(); uu=np.linspace(0,1,HA.shape[1])[:,None]**1.4
        for k in range(len(HA)):
            g=HA[lead[kd.find(HA[k,0,:3])[1]]]; top=float(S(HA[k,0,2],4.5,8)); HA[k,:,:3]+=(g[:,:3]+(HA[k,0,:3]-g[0,:3])*.30-HA[k,:,:3])*uu*(.25+.5*top)*rng.uniform(.6,1.1)
        hair=HA
        pick=rng.choice(4,len(hair),p=(.3,.34,.24,.12))
        for i in range(4): keep(strands)('Hair',[h for h,k in zip(hair,pick) if k==i],.0068/dense**.5,blond[i])
        br=[]
        for sg in (-1,1):
            for _ in range(560):
                u=R(0,1); x=1.15+3.75*u; zc=1.62+.62*sin(min(u*1.25,1)*pi*.62)-.62*max(u-.72,0)*2.2; z=zc+random.gauss(0,.24*(1-.5*u)); y=hit(sg*x,z)
                if y>4: continue
                d=np.array((sg*(.35+.75*u),.05+.35*u,.75*(1-u)**1.4-.18*u+random.gauss(0,.12))); d/=np.linalg.norm(d); Lh=R(.45,.85)*(1-.3*u); q=np.array((sg*x,y+.01,z)); br.append([(*(q+d*Lh*k/4+np.array((0,-.09*sin(pi*k/4*.8)-.02,0))),1-.2*k) for k in range(5)])
        pk=rng.integers(0,3,len(br))
        for i in range(3): keep(strands)('Brows',[h for h,k in zip(br,pk) if k==i],.0048,browm[i])
        def bz(x,y,z): a=np.abs(x); z=z*mf; return (y<6.5)*S(-z,4.3,6.8)*S(z,-13.5,-11.2)*(1-np.exp(-(x/2.5)**4-((z+6.75)/.62)**4))*(1-.8*np.exp(-((a-3.6)/1.6)**2-((z+4.6)/1.6)**2))
        st=grow(sample(9000 if not beard else 15000,bz),lambda q:R(.05,.17)+beard*R(.6,1.2),lambda q:.45,lambda q:(q[0]*.05,-.1,-1),.5*(beard>0),3 if not beard else 5); keep(strands)('Stubble',st,.0052 if not beard else .011,browm[1])
        fz=grow(sample(7000,lambda x,y,z:(y<9)*(z>-11)*(z<6)*1.),lambda q:R(.06,.16),lambda q:.35,lambda q:(q[0]*.2,.2,-1),.2,3); fuzz and keep(strands)('Peach fuzz',fz,.0014,blond[0])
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
        keep(strands)('Lashes',la,.0085,lashm)

        k=a.k; H=a.H
        a.head=b.data.objects.new(name+' head',None); s.collection.objects.link(a.head); a.eyes=[]
        a.H2R=Matrix(((0,-k,0,ey[0]),(k,0,0,ey[1]),(0,0,k,ey[2]),(0,0,0,1)))
        for o in made: o.parent=a.head; (a.eyes.append(o) if 'eye' in o.keys() else None)
        # ---- kit
        J=H.R; hip=J['pelvis'][0]; sh=J['chest'][0]; sy=abs(J['upperarm.L'][0][1]); nz=J['neck'][0][2]; S1=lambda t,x,y:max(0,min(1,(t-x)/(y-x))); arm=wsum(H.W,'upperarm.L','upperarm.R','forearm.L','forearm.R','hand.L','hand.R')
        def vest(p): x,y,z=p; low=nz-.085 if x>sh[0]+.01 else nz-.02; n=(((y)/.078)**2+((z-nz-.03)/(.03+nz-low))**2)**.5-1; return min(n*.075,(sy*.80-abs(y))+max(0,sh[2]-.10-z)*.45,z-(hip[2]-.02),nz+.03-z,.3-4*max(0,nr(p)-.55))
        def shorts(p): x,y,z=p; return min(hip[2]+.10-z,z-(hip[2]-.27),.3-4*max(0,nr(p)-.3))
        def shoe_f(p): return .085-p[2]+(H.V[:,2].min())
        fo,FV,FW=refine('fine',H.V,H.W,H.F,1); FF=[list(q.vertices) for q in fo.data.polygons]; b.data.objects.remove(fo); near=KDTree(len(H.V)); [near.insert(p,i) for i,p in enumerate(H.V)]; near.balance(); nr=lambda p:(lambda L:sum(arm[i]/(d+.004) for _,i,d in L)/sum(1/(d+.004) for _,i,d in L))(near.find_n(p,8)); zmin=H.V[:,2].min()
        kitm=cloth(name+' kit',kit,trim=trim,lim=.012); shoem=cloth(name+' shoe',shoe,.45,trim=(.03,.03,.035),lim=0)
        for n,f,off,sm,mt,th in (('shorts',shorts,.0055,2,kitm,.0015),('vest',vest,.0085,3,kitm,.0015),('shoes',shoe_f,.015,100,shoem,.004)):
            Q,Wc,idx,val=cut_cloth(FV,FW,FF,f,off,sm)
            if n=='shoes':
                caps=[]
                for sd in (-1,1):                                       # one rounded toe box over all five toes: every point of the toes is moved out to its shell
                    m_=np.where(Q[:,1]*sd>0)[0]; q_=Q[m_].copy(); xm=q_[:,0].max()+.004; x0=xm-.135; sl=lambda x,hw=.012:q_[np.abs(q_[:,0]-x)<hw]
                    s0,s1=sl(x0),sl(x0+.045); lo0,hi0,lo1,hi1=s0[:,1].min(),s0[:,1].max(),s1[:,1].min(),s1[:,1].max(); h0=s0[:,2].max()-zmin; t=np.clip((q_[:,0]-x0)/(xm-x0),0,1); g_=np.clip(t/.34,0,1); g_=g_*g_*(3-2*g_)
                    lo,hi=lo0+(lo1-lo0)*g_,hi0+(hi1-hi0)*g_; tipy=(.62*lo1+.38*hi1) if sd>0 else (.38*lo1+.62*hi1)
                    def shell(t,lo,hi): r_=(1-np.clip((t-.30)/.70,0,1)**2.4)**(1/2.1); ht=(h0+(.046-h0)*np.clip(t/.62,0,1)**.8)*(1-.55*np.clip((t-.55)/.45,0,1)**2.2); return tipy+((lo+hi)/2-tipy)*r_,(hi-lo)/2*r_+.0015,ht,zmin+.35*ht
                    yc,wy,ht,zc=shell(t,lo,hi)
                    # the cap itself: a clean grid just outside
                    tt=np.concatenate([np.linspace(.20,.8,12),1-.2*np.cos(np.linspace(0,np.pi/2,10))[1:]]); fa=np.linspace(0,2*np.pi,48,endpoint=False); base=len(Q)+sum(len(c_[0]) for c_ in caps); cv=[]
                    for tk in tt:
                        g1=np.clip(tk/.34,0,1); g1=g1*g1*(3-2*g1); Y0,W1,H1,Z0=[float(v_) for v_ in shell(np.array(tk),lo0+(lo1-lo0)*g1,hi0+(hi1-hi0)*g1)]; e_=(.0016+.0*tk)*float(S0(np.array(tk),.2,.34))-.004*float(1-S0(np.array(tk),.2,.34)); ca,sa=np.cos(fa),np.sin(fa); pw=lambda v_:np.sign(v_)*np.abs(v_)**(2/2.5)
                        cv.append(np.stack([np.full(48,x0+tk*(xm+.002-x0)),Y0+pw(ca)*(W1+e_),Z0+np.where(sa>0,pw(sa)*(zmin+H1-Z0+e_),pw(sa)*(Z0-zmin+.012+.0008))],1))
                    cv=np.concatenate(cv); nt=len(tt); cf=[[base+i*48+j,base+(i+1)*48+j,base+(i+1)*48+(j+1)%48,base+i*48+(j+1)%48] for i in range(nt-1) for j in range(48)]; e0=base+(nt-1)*48; cf+=[[e0+j,e0+47-j,e0+46-j,e0+j+1] for j in range(23)]
                    caps.append((cv,cf if sd<0 else cf,sd))
                    dy=(q_[:,1]-yc)/wy; dz=(q_[:,2]-zc)/np.where(q_[:,2]>zc,zmin+ht-zc,zc-zmin+.012); rr=1.05*(np.abs(dy)**2.5+np.abs(dz)**2.5)**(1/2.5)+1e-6; k_=1/rr
                    w_=S0(t,0,.30); Q[m_,1]=q_[:,1]*(1-w_)+(yc+dy*k_*wy)*w_; Q[m_,2]=q_[:,2]*(1-w_)+(zc+dz*k_*np.where(q_[:,2]>zc,zmin+ht-zc,zc-zmin+.012))*w_
                for cv,cf,sd in caps: q0=np.zeros((len(cv),len(SEG))); q0[:,SI['foot.L' if sd>0 else 'foot.R']]=1; Q=np.concatenate([Q,cv]); Wc=np.concatenate([Wc,q0]); idx=list(idx)+cf
                fw=Q[:,0].max()-.05; Q[:,2]=np.maximum(Q[:,2],zmin-.012); lowq=Q[:,2]<zmin+.012; Q[lowq,2]=zmin-.012
            o,Vc,Wc=refine(name+' '+n,Q,Wc,idx,1 if n!='shoes' else 1); rest_attr(o,Vc); o.data.materials.append(mt); a.parts.append((o,Vc,Wc)); d=o.modifiers.new('t','SOLIDIFY'); d.thickness=th; d.offset=1
            ff={'vest':vest,'shorts':shorts,'shoes':lambda p:p[2]-(zmin+.006)}[n]; e=np.array([ff(p) for p in Vc],'f'); o.data.attributes.new('Edge','FLOAT','POINT').data.foreach_set('value',e)
        if tape:                                                            # the bandaged left knee
            K=J['shin.L'][0]; Q,Wc,idx,_=cut_cloth(FV,FW,FF,lambda p:.075-abs(p[2]-K[2]) if p[1]>0 else -1,.004,1); o,Vc,Wc=refine(name+' tape',Q,Wc,idx,1); rest_attr(o,Vc); o.data.materials.append(cloth(name+' tape',(.62,.52,.40),.8)); a.parts.append((o,Vc,Wc)); d=o.modifiers.new('t','SOLIDIFY'); d.thickness=.002; d.offset=1
        # the bare foot inside the shoe is never seen: remove it
        import bmesh
        bm=bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table(); hide=[bm.verts[i] for i in np.where(a.V[:,2]<zmin+.076)[0]]; keepi=np.where(a.V[:,2]>=zmin+.076)[0]; bmesh.ops.delete(bm,geom=hide,context='VERTS'); bm.to_mesh(body.data); bm.free(); a.V,a.W=a.V[keepi],W0b[keepi]; a.parts[0]=(body,a.V,a.W)
        # feelings: the same face with other muscles pulled, stored as the difference from the neutral face
        tw=np.zeros((len(H.TV),len(SEG))); tw[:,SI['head']]=1; to=b.data.objects.new(name+' teeth',b.data.meshes.new('teeth')); to.data.from_pydata(H.TV.tolist(),[],H.TF); to.data.polygons.foreach_set('use_smooth',np.ones(len(H.TF),bool)); s.collection.objects.link(to); to.data.materials.append(mat(name+' teeth',(.72,.66,.55),.25)); a.teeth=to; a.parts.append((to,H.TV,tw)); a.tmood={}
        a.mood={}; n0=refine('t',H.V,H.W,H.F,detail); b.data.objects.remove(n0[0]); fw=(H.W[:,SI['head']]>.5)
        for nm,e in (MOODS.items() if moods else ()):
            v2=Human(expr={**ex,**e}) if face is None else Human(face=face,expr={**ex,**e}); D=(v2.V-H.V)*fw[:,None]; o2,V2,_=refine('t',H.V+D,H.W,H.F,detail); b.data.objects.remove(o2); a.mood[nm]=(V2-n0[1])[keepi]; a.tmood[nm]=v2.TV-H.TV
        a.hands={}; names=[x for x in SHAPES if x!='relax']; left=n0[1][keepi][:,1]>0
        for nm in names:
            o2,V2,_=refine('t',H.V+H.shape(nm),H.W,H.F,detail); b.data.objects.remove(o2); D=(V2-n0[1])[keepi]; on=np.abs(D).max(1)>1e-5
            for i,side in enumerate((left,~left)): ix=np.where(on&side)[0]; a.hands[nm,i]=(ix,D[ix])
        a.look=(0,0)
    def handshape(a,d,mood):
        "which shape each hand has: said by the scene (d['hands']), otherwise open when the arm is high, a fist when he shouts, relaxed when nothing happens"
        for i in (0,1):
            h=(d.get('hands') or (None,None))[i]
            if h is None:
                up=max(0,min(1,(a.rig_up(d,i)-.12)/.30)); f=(mood or {}).get('shout',0)*(1-up); h={'open':up,'fist':f}
            for nm,w in h.items():
                if nm!='relax' and w>.002: yield nm,i,w
    def rig_up(a,d,i): from act import shoulder; return d['wrist'][i].z-shoulder(d,i).z
    def show(a,d,look=(0,0),mood=None,key=None):
        "d = pose for the skeleton; look = eyes (left, up) in radians"
        a.rig.set(d,key); b.context.view_layer.update(); a.H.grip={'LR'[i]:q for i,q in d.get('grip',{}).items()}; a.H.held={'LR'[i]:q for i,q in d.get('held',{}).items()}; a.H.elbow=human.elbows(a.nm); M=a.H.solve(a.rig.joints(),d['Rp'],d['Rc']); a.head.matrix_world=Matrix(M.tolist())@a.H2R
        Vb=a.V+sum(a.mood[k]*w for k,w in mood.items() if w and k in a.mood) if mood else a.V.copy()
        for nm,i,w in a.handshape(d,mood): ix,D=a.hands[nm,i]; Vb[ix]+=w*D
        for o,VV,W in a.parts: o.data.vertices.foreach_set('co',a.H.skin(Vb if o is a.body else VV+sum(a.tmood[k]*w for k,w in mood.items() if w and k in a.tmood) if o is a.teeth and mood else VV,W).astype('f').ravel()); o.data.update()
        for e in a.eyes: e.rotation_euler=(-look[1],0,look[0]+e['eye']*.015)
