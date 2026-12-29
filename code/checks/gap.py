"true gap between his skin and the bar: gap.py f1 f2"
import sys,os; sys.path.insert(0,os.environ.get('DEC','/tmp/decathlon')); import film,numpy as np,bpy
film.Stadium.__init__.__defaults__=(0.,)+film.Stadium.__init__.__defaults__[1:]; f=film.SCENES['s08'][1](); hs=[]; _i=film.Athlete.show
def show(a,d,*k,**kk): film._A=a; return _i(a,d,*k,**kk)
film.Athlete.show=show; best=(9,)
for x in range(int(sys.argv[1]),int(sys.argv[2])+1):
    f((x-1)/24); a=film._A; P=np.concatenate([np.array([v.co for v in o.data.vertices]) for o,_,_ in a.parts]); dx=P[:,0]-50.45; dz=P[:,2]-5.0; r=np.hypot(dx,dz); j=r.argmin(); on=np.abs(dx)<.02; print('G',x,'nearest skin %.0f cm (dx %+.0f dz %+.0f)'%(100*r[j],100*dx[j],100*dz[j]),'lowest skin straight above the bar %s cm'%(round(float(100*dz[on].min())) if on.any() else '-'))
