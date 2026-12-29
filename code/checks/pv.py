src=open('/tmp/decathlon_work/nine/measure.py').read().split("print('fr")[0]; exec(src)
HH=A('Hero')
for q in [-1.4,-1.,-.7,-.5,-.35,-.2,-.1,-.05,0,.05,.1,.15,.2,.3,.4,.5,.6,.7,.8,.9,1.,1.1,1.2,1.3,1.4,1.48,1.55,1.7]:
    f.vault.err0=0; d,ps=f.vault(q); 
    s=film.shoulder(d,1); c=film.com(d); P=np.array(ps[:-1]); L=np.linalg.norm(np.diff(P,axis=0),axis=1).sum(); ch=np.linalg.norm(P[-1]-P[0])
    near=lambda a,b:min(np.linalg.norm(np.cross(b-a,p-a))/np.linalg.norm(b-a) if 0<np.dot(p-a,b-a)<np.dot(b-a,b-a) else 9 for p in P)
    film.Stadium; a_=A('x%d'%int(q*100)) if False else HH; a_.show(d); J=A.q; nr=' '.join('%s %.2f'%(n,near(J[u],J[v])) for n,u,v in (('trunk','hip','neck'),('thL','hipL','kneeL'),('thR','hipR','kneeR'),('shL','kneeL','ankL'),('shR','kneeR','ankR')))
    print(nr,end=' | ')
    print('q %5.2f com %.2f %.2f | hand x %.2f z %.2f sh-hand %.2f errR %.3f errL %.3f | arc %.2f chord %.2f tip %.2f %.2f | path v %s'%(q,c.x-50,c.z,ps[-2].x-50,ps[-2].z,(ps[-2]-s).length,f.vault.err,f.vault.err0,L,ch,ps[0].x-50,ps[0].z,np.round(np.array(f.path(q+.01)-f.path(q-.01))/.02,1)))
