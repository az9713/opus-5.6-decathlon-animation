"""SCENE=s05 python match.py ...  (WHO=Rival0 to follow another athlete)
our athlete seen from the angle of a photo.  match.py OUTDIR 'name:frame:dx,dy,dz:width[:roll]' ...
camera stands at hips+(dx,dy,dz) metres and looks at the middle of the body; width = metres visible across the picture; frame may be a fraction"""
import sys,os,math; sys.path.insert(0,'/tmp/decathlon'); import film,bpy; from mathutils import Vector as V, Quaternion as Q
film.Stadium.__init__.__defaults__=(0.,)+film.Stadium.__init__.__defaults__[1:]; last={}; Sh=film.Athlete.show
IN=film.Athlete.__init__
def ini(a,name,*k,**w): a.nm=name; IN(a,name,*k,**w)
film.Athlete.__init__=ini
def show(a,d,*k,**w):
    Sh(a,d if a.nm==os.environ.get('WHO','Hero') else film.turn(d,(0,0,0),0,(0,-90,0)),*k,**w)
    if a.nm==os.environ.get('WHO','Hero'): last['d']=d
film.Athlete.show=show; out=sys.argv[1]; os.makedirs(out,exist_ok=True); sec,mk=film.SCENES[os.environ['SCENE']]; f=mk(); film.quality(640,360,8); sc=bpy.context.scene; sc.cycles.max_bounces=2
for a in sys.argv[2:]:
    nm,fr,o,w,*r=a.split(':'); f((float(fr)-1)/24); d=last['d']; m=film.com(d) if hasattr(film,'com') else d['P']; c=sc.camera; o=V([float(x) for x in o.split(',')]); p=m+o; c.location=p; c.rotation_mode='QUATERNION'; q=(m-p).to_track_quat('-Z','Y'); c.rotation_quaternion=q@Q((0,0,1),math.radians(float(r[0]))) if r else q
    c.data.lens=c.data.sensor_width*o.length/float(w); c.data.dof.use_dof=False; sc.render.filepath=f'{out}/{nm}.jpg'; bpy.ops.render.render(write_still=True); print('OK',nm,flush=True)
