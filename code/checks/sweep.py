"""sweep.py s01:part/of ... : the real film scene (no crowd), film camera position, zoomed on the hero, every 6th picture (4,10,16 ...)"""
import sys,os,math,pickle,time; sys.dont_write_bytecode=True; A=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'.'); import film,bpy,numpy as np; from mathutils import Vector as V
X='/tmp/decathlon_work/'; O=X+'sweep/'
class St(film.Stadium):
    def __init__(s,**k): k['crowd']=0; super().__init__(**k)
film.Stadium=St
for a in A:
    S,q=a.split(':'); k,n=map(int,q.split('/'))
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    sec,mk=film.SCENES[S]; f=mk(); film.quality(400,400,7); sc=bpy.context.scene; sc.cycles.max_bounces=2; sc.cycles.adaptive_threshold=.08; R=pickle.load(open(X+f'rec/{S}.pkl','rb')); who='Hero' if 'Hero' in R['L'] else 'Younger'
    F=[i for i in range(4,sec*24+1,6)][k::n]
    for i in F:
        p=f'{O}{S}_{i:04d}.jpg'; q=R['L'][who][i-1]
        if os.path.exists(p) or q is None: continue
        t=time.time(); film.human_now(S,i-1); f((i-1)/24); c=sc.camera; bpy.context.view_layer.update(); J=np.array([*q['J'][0:1],*q['J'][4:18],q['J'][1]+q['J'][3]*.3]); m=(J.max(0)+J.min(0))/2; r=np.linalg.norm(J-m,axis=1).max()+.16; e=np.array(c.matrix_world.translation); D=np.linalg.norm(m-e); ang=2*math.atan(r/D)
        film_ang=2*math.atan(c.data.sensor_width/2/c.data.lens*402/960)      # height angle of the film picture
        c.data.dof.use_dof=False
        if ang<film_ang*1.35: c.rotation_mode='QUATERNION'; c.rotation_quaternion=(V(m.tolist())-c.matrix_world.translation).to_track_quat('-Z','Y'); c.data.lens=c.data.sensor_width/2/math.tan(ang/2)
        else: c.data.lens=c.data.sensor_width/2/math.tan(film_ang*1.35/2)            # close shot: as in the film, a little wider
        sc.render.filepath=p; bpy.ops.render.render(write_still=True); print('W',S,i,round(time.time()-t,1),flush=True)
