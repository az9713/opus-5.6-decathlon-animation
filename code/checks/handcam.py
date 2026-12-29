"close-ups of one hand: handcam.py OUTPREFIX scene:frame:side:dx,dy,dz[:lens] ..."
import sys,os; sys.path.insert(0,os.environ.get('DEC','/tmp/decathlon')); import film,bpy; from mathutils import Vector as V
film.Stadium.__init__.__defaults__=(0.,)+film.Stadium.__init__.__defaults__[1:]; out=sys.argv[1]; cap={}
_s=film.Athlete.show
def show(a,d,*k,**kk):
    if cap.setdefault('a',a) is a: cap['d']=d
    return _s(a,d,*k,**kk)
film.Athlete.show=show; cur=None
for z in sys.argv[2:]:
    n,fr,sd,off,*l=z.split(':')
    if n!=cur: cap.clear(); f=film.SCENES[n][1](); cur=n; film.quality(400,300,10); sc=bpy.context.scene; sc.cycles.max_bounces=2
    f((float(fr)-1)/24); d=cap['d']; i='LR'.index(sd); w=V(d['wrist'][i]); g=d.get('grip',{}).get(i); e=film.act.bend2(film.shoulder(d,i),d['wrist'][i],d['elbow'][i],film.act.UPARM,film.act.FOREARM); t=w+(V(g[0]).normalized() if g else (w-e).normalized())*.08
    c=sc.camera; c.location=t+V(eval(off)); c.rotation_mode='QUATERNION'; c.rotation_quaternion=(t-c.location).to_track_quat('-Z','Y'); c.data.lens=float(l[0]) if l else 60; c.data.dof.use_dof=False
    sc.render.filepath=f'{out}_{n}_{float(fr):05.1f}{sd}.jpg'; bpy.ops.render.render(write_still=True)
