"""Runs scenes without rendering and reports jerks, feet under the ground and sliding feet. python check_motion.py s00 s01 ..."""
import sys; ARG=sys.argv[1:]; sys.argv=['x']
import film, bpy, numpy as np; from rig import Rig
N=['hip','neck','fx','fz','hipL','kneeL','ankL','toeL','hipR','kneeR','ankR','toeR','shL','elL','wrL','shR','elR','wrR']
class A:
    all=[]
    def __init__(a,name,**k): a.name=name; a.rig=Rig(name); a.k=k; a.log=None; A.all.append(a)
    def show(a,d,look=(0,0),mood=None,key=None): a.rig.set(d); a.d=d; bpy.context.view_layer.update(); a.log=np.array([list(p) for p in a.rig.joints()])
class S(film.Stadium):
    def __init__(a,**k): super().__init__(crowd=0)
    def cheer(a,*k): pass
film.Athlete=A; film.Stadium=S; cam=[]
SHOTS=dict(s00=(4,7),s01=(3,5,9),s02=(2,5,9),s03=(3,6),s04=(3,4.2,9),s05=(4,8),s06=(5,8),s07=(2,4,9,11),s08=(4,7,13),s09=(2,5,8),s10=(4,11,15,19),s11=())
for n in ARG:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    A.all=[]; sec,mk=film.SCENES[n]; f=mk(); H={}; bad=[]; cp=[]
    for i in range(sec*24):
        for a in A.all: a.log=None
        try: f(i/24)
        except Exception as e: print(n,'CRASH at',round(i/24,2),type(e).__name__,e); break
        cp.append(np.array(film.sc.camera.location))
        for a in A.all: H.setdefault(a.name,[]).append(a.log)
    cuts=[c*24 for c in SHOTS[n]]
    for name,L in H.items():
        for i,q in enumerate(L):
            if q is None or abs(q[0][1])>30 or q[0][0]<-55: continue
            lo=min((q[k][2],N[k]) for k in (5,6,7,9,10,11,14,17,0));  
            if lo[0]<(-.03): bad.append((i/24,name,'under ground',lo[1],round(lo[0],2)))
            if i>1 and not any(i-2<c<=i for c in cuts) and L[i-1] is not None and L[i-2] is not None:
                p=[x.copy() for x in (L[i-2],L[i-1],q)]; dd=np.linalg.norm(p[2]-2*p[1]+p[0],axis=1); dd[2:4]*=.25; k=int(dd.argmax())
                if dd[k]>.40: bad.append((i/24,name,'jerk',N[k],round(float(dd[k]),2)))
    last=None; out=[]
    for b in sorted(bad,key=lambda b:(b[1],b[2],b[0])):
        if last and b[1:3]==last[1:3] and b[0]-last[0]<.2: out[-1][-1]=max(out[-1][-1],b[4],key=abs); out[-1][1]=round(b[0],2)
        else: out.append([round(b[0],2),round(b[0],2),*b[1:]])
        last=b
    print(n,'frames',len(cp),'problems',len(out)); [print('   ',*o) for o in out[:26]]
