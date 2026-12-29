import sys,os; sys.path.insert(0,'/tmp/decathlon'); import film,numpy as np,bpy
film.Stadium.__init__.__defaults__=(0.,)+film.Stadium.__init__.__defaults__[1:]; C={}; _s=film.Athlete.show
def show(a,d,*k,**kk): r=_s(a,d,*k,**kk); C['a']=a; C['d']=d; return r
film.Athlete.show=show; f=film.SCENES['s08'][1]()
for x in (300,304,308,310,312,313,315,320):
    f((x-1)/24); P=np.array([v.co for v in C['a'].body.data.vertices]); c=film.com(C['d']); print('L',x,'com x %.2f z %.2f | body x %.2f..%.2f lowest z %.2f'%(c.x,c.z,P[:,0].min(),P[:,0].max(),P[:,2].min()))
for o in bpy.data.objects:
    if o.type=='MESH' and any(k in o.name.lower() for k in ('mat','foam','pit','pad')): V=np.array([o.matrix_world@v.co for v in o.data.vertices]); print('L',o.name,V.min(0).round(2),V.max(0).round(2))
