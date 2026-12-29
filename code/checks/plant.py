"""elbow bends and reach in the pole plant for one setting"""
import sys,os; sys.dont_write_bytecode=True; sys.argv=['x']; sys.path.insert(0,'.'); sys.path.insert(0,'/tmp/decathlon_work/nine'); import film,bpy,numpy as np,act; from act import shoulder
L=[]
class A:
    def __init__(a,name,**k): a.name=a.nm=name; a.head=None
    def show(a,d,**k):
        if a.name=='Hero': L.append(d)
class S(film.Stadium):
    def __init__(a,**k): super().__init__(crowd=0)
    def cheer(a,*k): pass
film.Athlete=A; film.Stadium=S; sec,mk=film.SCENES['s08']; f=mk(); o=[]
for i in range(188,206):
    L.clear(); f((i-1)/24); d=L[-1]; b=lambda k:180-np.degrees(np.arccos(np.clip((.3**2+.265**2-min(.565,(d['wrist'][k]-shoulder(d,k)).length)**2)/(2*.3*.265),-1,1))); o.append((b(0),b(1)))
o=np.array(o); print('PLT',os.environ['PLT'],'PLX',os.environ['PLX'],'left',o[:,0].round().astype(int).tolist(),'right',o[:,1].round().astype(int).tolist(),flush=True)
