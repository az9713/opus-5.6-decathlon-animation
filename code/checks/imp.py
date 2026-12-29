"""imp.py sNN name: path of the thrown object at 1/96 s, release values, gravity; feet inside the ring; feet that slide while they stand"""
import sys,os; sys.dont_write_bytecode=True; S,ob=sys.argv[1:3]; sys.argv=['x']; sys.path.insert(0,'.'); import film,bpy,numpy as np
L=[]
class A:
    def __init__(a,name,**k): a.name=a.nm=name; a.head=None
    def show(a,d,**k):
        if a.name=='Hero': L.append(d)
class St(film.Stadium):
    def __init__(a,**k): super().__init__(crowd=0)
    def cheer(a,*k): pass
film.Athlete=A; film.Stadium=St; sec,mk=film.SCENES[S]; f=mk(); O=[]
n=[o.name for o in bpy.data.objects if o.name.split('.')[0]==ob][0]; o=bpy.data.objects[n]
for i in range(int(sec*96)):
    L.clear(); f(i/96); d=L[-1] if L else None; bpy.context.view_layer.update(); p=np.array(o.matrix_world.translation); ax=np.array(o.matrix_world.to_3x3())[:,0]
    O.append((i/96,p,ax/np.linalg.norm(ax),np.array(d['ankle']) if d else None,np.array(d['wrist']) if d else None,d['plant'] if d else None))
import pickle; pickle.dump(O,open(f'/tmp/decathlon_work/mp/imp_{S}.pkl','wb')); print('W',S,n,len(O))
