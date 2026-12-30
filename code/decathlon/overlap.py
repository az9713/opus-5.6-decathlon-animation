"""Skin-through-skin test: does a forearm, hand, shin or foot go into another part of the same body?
blender -b -P overlap.py -- [clip ...]      Exit code 1 if any overlap is deeper than 12 mm. 120 instants per second are tested: a fast hand can go through a thigh between two stored samples (60 per second).
Depth = distance of a skin vertex behind the nearest face of the other part. Faces at the border between two parts are left out.
Control: in each clip the left hand is first moved into the middle of the trunk; the test must find it."""
import bpy,sys,os,glob,numpy as np
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); LIMIT=.012; CLIPS=os.environ.get('CLIPS',HERE+'/assets/clips')
src=open(HERE+'/scene.py',encoding='utf8').read(); g={'__file__':HERE+'/scene.py','__name__':'x'}
exec(src[:src.index('# ---------------------------------------------------------------- materials')],g); exec(src[src.index('SK=json.load'):src.index('def key_object')].replace("{HERE}/assets/clips",CLIPS),g); g['FPS']=120
GRIP=dict(shot=dict(R=[(0,.42),(1.48,.42),(1.53,.12)]),discus=dict(R=[(0,.35),(2.12,.30),(2.17,.10)]),javelin=dict(R=[(0,.66),(1.89,.66),(1.94,.1)]),polevault=dict(R=[(0,.72),(3.2,.72),(3.28,.2)],L=[(0,.72),(2.27,.72),(2.37,.2)]))      # same finger closure as in shots.py
def part(n):
    q=n[-1] if n.endswith(('.L','.R')) else ''
    for k,s in dict(lowerarm='arm',wrist='arm',finger='arm',metacarpal='arm',upperarm='uarm',upperleg='thigh',lowerleg='shin',foot='foot',toe='foot').items():
        if n.startswith(k): return s+q
    return 'head' if n.startswith(('neck','head','jaw','eye','orb','levator','oculi','oris','risorius','temporalis','tongue','special')) else 'trunk'
TGT=['head','trunk','thighL','thighR','shinL','shinR','armL','armR']
PAIRS=[(s,t) for s in('armL','armR') for t in TGT if t!=s]+[('shinL','shinR'),('footL','shinR'),('footR','shinL')]
def skin(name):
    bpy.ops.wm.read_homefile(use_empty=True); g['sc']=bpy.context.scene; g['COL']=bpy.context.scene.collection
    n=2*len(np.load(f'{CLIPS}/{name}.npz')['root'])-1; c=g['Clip'](name,(0,0,0),grip=GRIP.get(name)).build(np.arange(n)); body=[o for o in bpy.data.objects if o.name.endswith('_body')][0]
    for o in bpy.data.objects:
        if o.type=='MESH' and o!=body: o.hide_viewport=True
    nm=[v.name for v in body.vertex_groups]; pb={b.name for b in c.rig.data.bones}; bone=[max([(e.weight,nm[e.group]) for e in v.groups if nm[e.group] in pb] or [(0,'root')])[1] for v in body.data.vertices]
    return body,np.array(bone),np.array([part(b) for b in bone]),[tuple(p.vertices) for p in body.data.polygons],n
def verts(body,f):
    bpy.context.scene.frame_set(int(f)); me=body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); return V.reshape(-1,3).astype(float)
def test(name,show=True):
    body,bone,lab,F,n=skin(name); FL=[lab[list(f)] for f in F]; faces={}; edge={}
    for t in TGT:
        faces[t]=[f for f,l in zip(F,FL) if (l==t).all()]; out={i for f,l in zip(F,FL) if (l==t).any() and not (l==t).all() for i in f}; edge[t]=[any(i in out for i in f) for f in faces[t]]
    ix={s:np.flatnonzero(lab==s) for s,_ in PAIRS}; best={}; cnt={}
    def depth(V,s,t,T,box):
        P=V[ix[s]]; m=(0,0,0)
        for j in np.flatnonzero(((P>box[0])&(P<box[1])).all(1)):
            q,nn,i,_=T.find_nearest(P[j].tolist(),.25)
            if q is None or edge[t][i]: continue
            v=P[j]-np.array(q)
            if v@np.array(nn)<0: m=max(m,(float(np.linalg.norm(v)),int(ix[s][j]),faces[t][i][0]))
        return m
    ok=False
    for f in range(n):
        V=verts(body,f); assert len(V)==len(lab); L=V.tolist(); T={t:BVHTree.FromPolygons(L,faces[t]) for t in TGT}; B={t:(V[lab==t].min(0),V[lab==t].max(0)) for t in TGT}
        if f==0: W=V.copy(); W[ix['armL']]+=V[lab=='trunk'].mean(0)-V[ix['armL']].mean(0); ok=depth(W,'armL','trunk',T['trunk'],B['trunk'])[0]>.05
        for p in PAIRS:
            d=depth(V,*p,T[p[1]],B[p[1]]); cnt[p]=cnt.get(p,0)+(d[0]>LIMIT)
            if d[0]>best.get(p,((0,),0))[0][0]: best[p]=(d,f)
    r=sorted(((d[0],p,f,bone[d[1]],bone[d[2]],cnt[p]) for p,(d,f) in best.items() if d[0]>.004),reverse=True); worst=r[0][0] if r else 0.
    print('OVERLAP %-13s %s  worst %.0f mm; '%(name,'pass' if ok and worst<=LIMIT else 'FAIL' if ok else 'FAIL control not found',1000*worst)+'; '.join('%s>%s %.0f mm at sample %.1f of %d (%s in %s, %d instants)'%(*p,1000*d,f/2,(n+1)//2,a,b,k) for d,p,f,a,b,k in r if d>(LIMIT if worst>LIMIT else .004)),flush=True); return ok and worst<=LIMIT
if __name__=='__main__':
    A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; sys.exit(not all([test(n) for n in A or sorted(os.path.basename(f)[:-4] for f in glob.glob(CLIPS+'/*.npz'))]))
