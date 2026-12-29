"""look.py OUT.jpg s07:84 s04:153:Hero:side ...  : recorded poses on the real athlete, grey studio, camera direction of the film (or side/front/back)"""
import sys; sys.dont_write_bytecode=True; ARG=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'.')
import film,bpy,pickle,math,os,numpy as np,time; from mathutils import Matrix,Vector as V; from PIL import Image,ImageDraw
X='/tmp/decathlon_work/'; t0=time.time()
class St:
    def __init__(s,**k): pass
import inspect
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
A={}; R={}
def ath(n,nm):
    if nm not in A: A[nm]=film.hero() if nm=='Hero' else film.younger() if nm=='Younger' else film.rival(int(nm[5:]))
    return A[nm]
def back(v,k=None):
    if isinstance(v,np.ndarray): return Matrix(v.tolist()) if v.ndim==2 else V(v.tolist())
    if isinstance(v,dict): return {a:back(b) for a,b in v.items()}
    if isinstance(v,list): return [back(b) for b in v]
    return v
sc=bpy.context.scene; W,H=400,500; film.quality(W,H,12); 
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.11,.13,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.4
me=bpy.data.meshes.new('g'); me.from_pydata([(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],[],[(0,1,2,3)]); g=bpy.data.objects.new('g',me); sc.collection.objects.link(g); m=bpy.data.materials.new('g'); m.diffuse_color=(.1,.1,.1,1); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.10,.105,.12,1); me.materials.append(m)
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.lens=85; cd.sensor_fit='HORIZONTAL'; cd.dof.use_dof=False
L=[]
for e,c in ((420,1),(150,1)): ld=bpy.data.lights.new('k','AREA'); ld.energy=e; ld.size=2.2; o=bpy.data.objects.new('k',ld); sc.collection.objects.link(o); L.append(o)
T=[]
for a in ARG:
    p=a.split(':'); n,i=p[0],int(p[1]); nm=p[2] if len(p)>2 and p[2] else 'Hero'; vw=p[3] if len(p)>3 else ''; z=float(p[4]) if len(p)>4 else 1.
    if n not in R: R[n]=pickle.load(open(__import__('os').environ.get('REC',X+'rec')+f'/{n}.pkl','rb'))
    q=R[n]['L'][nm][i-1]; d=back(q['d']); d['fyaw']=tuple(d.get('fyaw',(0,0))); C=R[n]['cam'][i-1][0]
    for k,o in A.items():
        for pt in o.parts: pt[0].hide_render=k!=nm
        for h in o.head.children: h.hide_render=k!=nm
    film.human_now(n,i-1); ath(n,nm).show(d,q['look'],q['mood']); J=q['J']; pts=np.array([*J[0:1],*J[4:18],J[1]+J[3]*.3]); c=(pts.max(0)+pts.min(0))/2; r=max(.55,np.linalg.norm(pts-c,axis=1).max()+.12)/z
    if z>1: c=(J[1]+J[12]+J[15])/3+np.array((0,0,.12)) if z<9 else c
    v=C[:3,3]-c; v[2]=np.clip(v[2],-.2*np.linalg.norm(v[:2]),.5*np.linalg.norm(v[:2])); f=np.array(d['Rc'])[:,0]*(1,1,0); f/=np.linalg.norm(f)+1e-9; s_=np.array((-f[1],f[0],0)); v={'':v,'front':f,'back':-f,'side':s_,'other':-s_}[vw]; v=v/np.linalg.norm(v); D=r*2*cd.lens/36*.92*(1 if H>=W else W/H)
    e=V((c+v*D).tolist()); e.z=max(e.z,.12); cam.location=e; cam.rotation_euler=(V(c.tolist())-e).to_track_quat('-Z','Y').to_euler(); rt=np.cross((0,0,1),v)
    for o,(a_,b_,h_) in zip(L,((.9,1.6,1.8),(-1.6,.8,1.2))): o.location=V((c+rt*a_*1.6+v*b_*1.6+np.array((0,0,h_*1.4))).tolist()); o.rotation_euler=(V(c.tolist())-o.location).to_track_quat('-Z','Y').to_euler()
    f_=X+f'look/tmp_{os.getpid()}.png'; sc.render.filepath=f_; sc.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True); im=Image.open(f_).convert('RGB'); ImageDraw.Draw(im).text((6,6),a,fill=(255,230,80)); T.append(im)
n=len(T); cw=min(6,n); o=Image.new('RGB',(W*cw,H*((n+cw-1)//cw)))
for i,im in enumerate(T): o.paste(im,(i%cw*W,i//cw*H))
o.save(ARG and X+'look/'+OUT if False else X+'look/'+os.environ['OUT'],quality=92); print('done',round(time.time()-t0),'s')
