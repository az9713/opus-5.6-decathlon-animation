import sys; sys.dont_write_bytecode=True; sys.argv=['x']; sys.path.insert(0,'.'); import film,numpy as np,rig,act
L=[]
class A:
    def __init__(a,name,**k): a.name=a.nm=name; a.head=None
    def show(a,d,**k):
        if a.name=='Hero': L.append(d)
class St(film.Stadium):
    def __init__(a,**k): super().__init__(crowd=0)
    def cheer(a,*k): pass
film.Athlete=A; film.Stadium=St; sec,mk=film.SCENES['s06']; f=mk()
for a,b in ((3.5,6.6),(24.5,27.6)):
    for k in np.arange(a,b,.25): L.clear(); f(float((k-1)/24)); d=L[-1]; i=0 if a<10 else 1; print('%.2f'%k,'plant',d['plant'][i] and round(d['plant'][i],2),'pitch %.0f'%d['pitch'][i],'ankle x-hip %.2f z %.3f'%(d['ankle'][i].x-d['P'].x,d['ankle'][i].z),'foot',[round(z,2) for z in (d.get('foot') or [None,None])[i][0]]+[round(d['foot'][i][2],2)] if (d.get('foot') or [None,None])[i] else None)
