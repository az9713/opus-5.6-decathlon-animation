"""Record every pose of every athlete in a scene (no rendering): rec.py s00 ..."""
import sys; sys.dont_write_bytecode=True; ARG=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'.')
import film,bpy,pickle,numpy as np; from rig import Rig
import os; X=os.environ.get('REC','/tmp/decathlon_work/rec')+'/'
def plain(v):
    if isinstance(v,dict): return {k:plain(x) for k,x in v.items()}
    if hasattr(v,'to_euler') or type(v).__name__=='Matrix': return np.array([list(r) for r in v])
    if type(v).__name__=='Vector': return np.array(v)
    if isinstance(v,(list,tuple)): return [plain(x) for x in v]
    return v
RG=tuple(map(int,os.environ.get('RG','0,99999').split(',')))
class A:
    all=[]
    def __init__(a,name,**k): a.name=a.nm=name; a.head=None; a.k={q:x for q,x in k.items() if isinstance(x,(int,float,str,tuple,dict,bool,type(None)))}; a.rig=Rig(name); a.log=None; A.all.append(a)
    def show(a,d,look=(0,0),mood=None,key=None): a.rig.set(d); bpy.context.view_layer.update(); a.log=dict(d=plain(d),J=np.array([list(p) for p in a.rig.joints()]),mood=mood,look=look)
class S(film.Stadium):
    def __init__(a,**k): super().__init__(crowd=0)
    def cheer(a,*k): pass
    def shoot(a,*k,**q): super().shoot(*k,**q)
film.Athlete=A; film.Stadium=S
for n in ARG:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    A.all=[]; sec,mk=film.SCENES[n]; f=mk(); L={}; C=[]
    for i in range(sec*24):
        for a in A.all: a.log=None
        if not RG[0]<=i<=RG[1]:
            C.append(C[-1] if C else None); [L.setdefault(a.name,[]).append(None) for a in A.all]; continue
        f(i/24); c=bpy.context.scene.camera; C.append((np.array([list(r) for r in c.matrix_world]),c.data.lens))
        for a in A.all: L.setdefault(a.name,[]).append(a.log)
    pickle.dump(dict(L=L,cam=C,kw={a.name:a.k for a in A.all}),open(X+n+'.pkl','wb')); print(n,{k:sum(q is not None for q in v) for k,v in L.items()},flush=True)
