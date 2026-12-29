import bpy,sys,os; sys.dont_write_bytecode=True; sys.argv=['x']; sys.path.insert(0,'.'); import numpy as np,act,film,time; from act import shoulder
L=[]; ALL=[]; o=act.Act.__init__
def ini(s,*a,**k): o(s,*a,**k); ALL.append(s)
act.Act.__init__=ini
class At:
    def __init__(a,name,**k): a.name=a.nm=name; a.head=None
    def show(a,d,**k):
        if a.name=='Hero': L.append(d)
class St(film.Stadium):
    def __init__(z,**k): super().__init__(crowd=0)
    def cheer(z,*k): pass
film.Athlete=At; film.Stadium=St; f=film.SCENES['s08'][1](); v2=[a for a in ALL if a.T[0]==1.32 and len(a.T)>6][0]; print(v2.T[:5],[k['sL'] for k in v2.K[:5]])
from bpy_extras.object_utils import world_to_camera_view as wc
from mathutils import Vector as V
def dist(p,q,r): b=q-p; t=np.clip(-(p@b)/(b@b+1e-9),0,1); return np.linalg.norm(p+b*t)-r
sc=bpy.context.scene
def scr(v): c=wc(sc,sc.camera,v); return np.array((c.x*960,c.y*402))
def test(ks,full=False):
    for j,(l,r) in enumerate(zip(ks[:3],ks[3:])): v2.K[j+1]={**v2.K[j+1],'sL':tuple(l),'sR':tuple(r)}
    w=[9,9]; at=[0,0]; pv=[None,None]; tu=0; mb=0; ov=[]; ex=0
    for i in range(258,298):
        L.clear(); f((i-1)/24); d=L[-1]; bpy.context.view_layer.update(); b0,b1=scr(V((50.45,film.FY-2.2,5.015))),scr(V((50.45,film.FY+2.2,5.015)))
        for k in (0,1):
            S=shoulder(d,k); W=d['wrist'][k]; E=act.bend2(S,W,d['elbow'][k],act.UPARM,act.FOREARM); h=W+(W-E).normalized()*.19; P=[np.array((v.x-50.45,v.z-5.015)) for v in (S,E,W,h)]
            e=min(dist(P[0],P[1],.05),dist(P[1],P[2],.045),dist(P[2],P[3],.03))
            if e<w[k]: w[k],at[k]=e,i
            uc=np.array(d['Rc']).T@np.array((E-S).normalized()); sd_=uc[1]*(1-2*k); ex=max(ex,np.degrees(np.arctan2(-uc[0],max(-uc[2],0)+.6*max(0,sd_))) if uc[0]<0 else 0)
            u=np.array((W-E).normalized())
            if pv[k] is not None: tu=max(tu,np.degrees(np.arccos(np.clip(u@pv[k],-1,1))))
            pv[k]=u; mb=max(mb,180-np.degrees((S-E).angle(W-E)))
            q=[scr(v) for v in (S,E,W,h)]; n=np.array((b0[1]-b1[1],b1[0]-b0[0])); n=n/np.linalg.norm(n); sd=[(z-b0)@n for z in q]
            if min(sd)<4<max(sd): ov.append((i,'LR'[k]))
    return w[0]*100,w[1]*100,at,tu,mb,ov,ex
rng=np.random.default_rng(int(os.environ.get('SEED',0))); k0=np.array([v2.K[j]['sL'] for j in (1,2,3)]+[v2.K[j]['sR'] for j in (1,2,3)],float); r=test(k0); print('NOW ext %.0f'%r[6],'L %.0f R %.0f cm at %s turn %.0f'%r[:4],'overlaps on screen',len(r[5]),r[5])
def score(r): return min(r[0],15)+min(r[1],15)-len(r[5])*.5-max(0,r[3]-55)*.3-max(0,r[4]-135)*.5-max(0,r[6]-30)*.4
best=[(score(r),k0,r)]; t0=time.time(); lo=np.array([[-30,20,8]]*6); hi=np.array([[150,115,70]]*3+[[150,115,70]]*3); c=0
while time.time()-t0<80:
    k=best[rng.integers(0,min(5,len(best)))][1]+rng.normal(0,1,(6,3))*(22,22,12)*rng.choice((.3,1,1.6)); 
    if rng.random()<.5: k[rng.integers(0,6)]=rng.uniform(lo[0],hi[0])
    k=np.clip(k,lo,hi); r=test(k); best.append((score(r),k,r)); best.sort(key=lambda z:-z[0]); best=best[:20]; c+=1
print(c,'tries')
for b in best[:2]: print('ext %.0f'%b[2][6],'L %.0f R %.0f cm at %s turn %.0f bend %.0f'%b[2][:5],'overlaps',len(b[2][5]),b[2][5],b[1].round().astype(int).tolist())
