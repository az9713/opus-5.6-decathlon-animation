"contact.py scene:frame:side:object|floor ... : how the hand touches what it holds"
import sys,os; sys.path.insert(0,os.environ.get('DEC','/tmp/decathlon')); import film,numpy as np,bpy
film.Stadium.__init__.__defaults__=(0.,)+film.Stadium.__init__.__defaults__[1:]; C={}
_s=film.Athlete.show
def show(a,d,*k,**kk):
    r=_s(a,d,*k,**kk)
    if a.rig is C['hero'].rig if 'hero' in C else False: C['d']=d
    return r
film.Athlete.show=show; _h=film.hero
def hero(*a,**k): C['hero']=_h(*a,**k); return C['hero']
film.hero=hero

OV={}; _p=film.palm
def palm(d,i,p,fi,fa,w=1,gap=.03,out=.9,down=.3,reach=.09):
    if gap==.031 and OV: out,down=OV['o'],OV['w']; p=film.V3(p)+film.V3(OV['dp'])
    r=_p(d,i,p,fi,fa,w,gap,out,down,reach); d['_f']=film.V3(fi); return r
film.palm=palm; f=film.SCENES['s09'][1](); hs=__import__('human').SI['hand.R']
for dp in ((0,0,0),(.06,-.02,.04),(.10,-.05,.0)):
    for o,w in ((1.3,.6),(.7,1.8),(.3,2.5),(0,3),(-.3,3)):
        OV.update(o=o,w=w,dp=dp); f(1.2); bpy.context.view_layer.update(); a=C['hero']; d=C['d']; W=[w_ for ob,_,w_ in a.parts if ob is a.body][0]; P=np.array([v.co for v in a.body.data.vertices])[W[:,hs]>.6]
        ob=bpy.data.objects['jav']; M=np.array(ob.matrix_world); V=np.array([v.co for v in ob.data.vertices])@M[:3,:3].T+M[:3,3]; c=V.mean(0); u=np.linalg.svd(V-c,full_matrices=False)[2][0]; t=(P-c)@u; q=P-c-np.outer(t,u); r=np.linalg.norm(q,axis=1); on=r<.023; b=np.linalg.svd(np.array([u]))[2][1:]; cov=20*len(set((np.degrees(np.arctan2(q[on]@b[1],q[on]@b[0]))//20).astype(int)))
        el=film.act.bend2(film.shoulder(d,1),d['wrist'][1],d['elbow'][1],film.act.UPARM,film.act.FOREARM); fa=(d['wrist'][1]-el).normalized(); hz=d['_f'].normalized(); print('S',dp,o,w,'round %d nearest %.1f wrist bend %d elbow rel shoulder %s'%(cov,100*r.min(),np.degrees(np.arccos(fa.dot(hz))),[round(x,2) for x in el-film.shoulder(d,1)]))
