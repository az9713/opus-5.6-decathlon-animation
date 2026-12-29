"contact.py scene:frame:side:object|floor ... : how the hand touches what it holds"
import sys,os; sys.path.insert(0,os.environ.get('DEC','/tmp/decathlon')); import film,numpy as np,bpy
film.Stadium.__init__.__defaults__=(0.,)+film.Stadium.__init__.__defaults__[1:]; C={}
_s=film.Athlete.show
def show(a,d,*k,**kk):
    r=_s(a,d,*k,**kk)
    if a.rig is C['hero'].rig if 'hero' in C else False: C['d']=d
    return r
film.Athlete.show=show; _h=film.hero
def hero(*a,**k): C['hero']=_h(*a,**k); return C['hero']
film.hero=hero; cur=None
for z in sys.argv[1:]:
    n,fr,sd,ob=z.split(':')
    if n!=cur: f=film.SCENES[n][1](); cur=n
    f((float(fr)-1)/24); bpy.context.view_layer.update(); a=C['hero']; W=a.body_W if hasattr(a,'body_W') else [w for o,_,w in a.parts if o is a.body][0]; on=W[:,film.act and __import__('human').SI['hand.'+sd]]>.6; P=np.array([v.co for v in a.body.data.vertices])[on]
    if ob=='floor': print('C',z,'lowest %.1f cm, points under 5 mm: %d'%(100*P[:,2].min(),(P[:,2]<.005).sum())); continue
    o=bpy.data.objects[ob]; M=np.array(o.matrix_world); V=np.array([v.co for v in o.data.vertices]); V=V@M[:3,:3].T+M[:3,3]; c=V.mean(0); u=np.linalg.svd(V-c,full_matrices=False)[2][0 if ob!='discus' else 2]
    if ob=='shot' : print('C',z,'skin to centre min %.1f cm; ball radius %.1f; points within 4 mm of the surface %d'%(100*np.linalg.norm(P-c,axis=1).min(),100*np.linalg.norm(V-c,axis=1).max(),(np.abs(np.linalg.norm(P-c,axis=1)-np.linalg.norm(V-c,axis=1).max())<.004).sum())); continue
    if ob=='discus':
        h=(P-c)@u; r=np.linalg.norm(P-c-np.outer(h,u),axis=1); q=r<.11; print('C',z,'hand points over the disc: heights %.1f..%.1f cm from middle plane, nearest |h| %.1f, count %d'%(100*h[q].min(),100*h[q].max(),100*np.abs(h[q]).min(),q.sum()) if q.any() else 'none'); continue
    t=(P-c)@u; r=np.linalg.norm(P-c-np.outer(t,u),axis=1); tv=(V-c)@u; m=np.median(t[r<np.quantile(r,.2)]); k=np.abs(tv-m)<.25; R=np.linalg.norm(V[k]-c-np.outer(tv[k],u),axis=1).max() if k.any() else 0
    rel=(P-c-np.outer(t,u)); nr=r<R+.006; b=np.linalg.svd(np.array([u]))[2][1:]; ang=np.degrees(np.arctan2(rel[nr]@b[1],rel[nr]@b[0])); cov=len(set((ang//20).astype(int)))*20
    print('C',z,'radius %.1f cm, nearest skin %.1f cm from axis, touching points %d, skin round %d deg of the shaft'%(100*R,100*r.min(),nr.sum(),cov))
