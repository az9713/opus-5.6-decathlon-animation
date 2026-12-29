"strip of film frames without crowd: strip.py scene f1,f2,.. out [camx,camy,camz,tx,ty,tz,lens]"
import sys,os; sys.path.insert(0,os.environ.get('DEC','/tmp/decathlon')); import film,bpy; from mathutils import Vector as V
film.Stadium.__init__.__defaults__=(0.,)+film.Stadium.__init__.__defaults__[1:]
n,fr,out=sys.argv[1:4]; sec,mk=film.SCENES[n]; f=mk(); film.quality(576,241,6); sc=bpy.context.scene; sc.cycles.max_bounces=2
for i in fr.split(','):
    f((float(i)-1)/24)
    if len(sys.argv)>4:
        v=eval(sys.argv[4]); c=sc.camera; p=V(v[:3]); c.location=p; c.rotation_mode='QUATERNION'; c.rotation_quaternion=(V(v[3:6])-p).to_track_quat('-Z','Y'); c.data.lens=v[6]; c.data.dof.use_dof=False
    sc.render.filepath=f'{out}_{float(i):06.1f}.jpg'; bpy.ops.render.render(write_still=True)
