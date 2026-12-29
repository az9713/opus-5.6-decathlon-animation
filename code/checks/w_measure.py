import sys,os; sys.dont_write_bytecode=True; sys.path.insert(0,os.environ.get('DEC','/tmp/decathlon')); import film,bpy,numpy as np; from rig import Rig
N=['hip','neck','fx','fz','hipL','kneeL','ankL','toeL','hipR','kneeR','ankR','toeR','shL','elL','wrL','shR','elR','wrR']
class A:
    def __init__(a,name,**k): a.rig=Rig(name); a.nm=name
    def show(a,d,look=(0,0),mood=None,key=None):
        a.rig.set(d)
        if a.nm!=os.environ.get('WHO','Hero'): return
        A.d=d; bpy.context.view_layer.update(); A.q={n:np.array(p) for n,p in zip(N,a.rig.joints())}
class S(film.Stadium):
    def __init__(a,**k): super().__init__(crowd=0)
    def cheer(a,*k): pass
film.Athlete=A; film.Stadium=S; sec,mk=film.SCENES[os.environ['SCENE']]; f=mk(); D=np.degrees
def an(a,b,c): u=a-b; v=c-b; return D(np.arccos(np.dot(u,v)/np.linalg.norm(u)/np.linalg.norm(v)))
def el(a,b): v=b-a; return D(np.arcsin(v[2]/np.linalg.norm(v)))
def az(v): return D(np.arctan2(v[1],v[0]))
print('fr hipx hipy hipz | trunk tilt,az | shoulderline L->R az, el | hipline az | thighL el thighR el | kneeL kneeR | shinL el shinR el| elL elR | armL el armR el | spread knees cm feet cm| toeLz toeRz')
for x in sys.argv[1:]:
    f((float(x)-1)/24); q=A.q; h=(q['hipL']+q['hipR'])/2; s=(q['shL']+q['shR'])/2; t=s-h; sl=q['shR']-q['shL']; hl=q['hipR']-q['hipL']
    print(x,*[round(v,2) for v in h],'|',*[int(round(v)) for v in (90-el(h,s),az(t))],'|',*[int(round(v)) for v in (az(sl),el(q['shL'],q['shR']),az(hl))],'|',*[int(round(v)) for v in (el(q['hipL'],q['kneeL']),el(q['hipR'],q['kneeR']),an(q['hipL'],q['kneeL'],q['ankL']),an(q['hipR'],q['kneeR'],q['ankR']),el(q['kneeL'],q['ankL']),el(q['kneeR'],q['ankR']),an(q['shL'],q['elL'],q['wrL']),an(q['shR'],q['elR'],q['wrR']),el(q['shL'],q['elL']),el(q['shR'],q['elR']),100*np.linalg.norm(q['kneeL']-q['kneeR']),100*np.linalg.norm(q['ankL']-q['ankR']))],'|',round(q['toeL'][2],2),round(q['toeR'][2],2), 'hipext L,R',int(an(s,q['hipL'],q['kneeL'])),int(an(s,q['hipR'],q['kneeR'])))
