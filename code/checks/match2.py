"""match2.py s01 ... : new body from the angle of each real photo (list below) -> m2/<scene>/<name>.jpg"""
import sys,os,math; sys.dont_write_bytecode=True; A=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'.'); import film,bpy; from mathutils import Vector as V, Quaternion as Q
C=dict(s01='1_set:66:0,-5,0.1:2.7 2_first_push:84.4:0,6,0:3.4 4_drive_front:94:3.2,-3.8,0.35:2.4 5_top_speed:123.8:2,-6,0.3:3.4',
s02='1_takeoff:136.5:0,-5,.2:3.6 3_hang:160:.5,8,-.3:5 4_reach:177:5,-1.2,2.4:3.6 7_sand:195:5,-1,1.6:3.4',
s03='1_neck:113.3:.2,-3,.5:2.1:-14 2_glide:104:0,-6,.6:3.6 3_power:113:1.5,-5,1.6:3.4 5_release:118:-3.2,-4,.8:4.2',
s04='1_kerr_curve:89:5,-3,.2:3.2 3_barshim_toeoff:130:-4,-4,.0:3.4 7_barshim_243:163:3,-5,.0:3.4 9_barshim_ny:163:-3,5,.3:3.4',
s05='1_side:40:0,-6,.2:3.2 3_front:40:7,-1,.3:3.0 4_finish:180:6,-1.5,.2:3.2 6_spent:275:3,-5,.8:3.2',
s06='1_attack:40:0,6,0:3.6 4_olympic_side:41:0,-6,0:4 6_front:39.8:8,0.5,0:3.6 8_front:44.6:5,0.6,0.2:1.9',
s07='1_windup:131:-5,.5,-.5:2.8 4_power:159.5:0,-6,.7:3.6 6_power:171.5:4,-2.5,-.3:2.2 7_release:175:5,.5,.2:3.6',
s08='1_plant:201.5:0.6,6,.3:4.4 3_takeoff:207:-3,7,.8:4 5_inverted:256:-3,-4,-.8:2.8 7_bar:288:4,.3,-.4:2.0 8_fall:279:2,5,-.2:3.2',
s09='2_impulse:89:0,-6,.2:3.4 5_block:98:0,-5,-.1:2.5 7_release:102.5:-3,-5,1.6:3.8 8_follow:107:-5,-1.5,.3:3.8',
s10='1_side:8:0.3,-6,0.3:3.6 2_side:9.8:0.3,-6,0.3:3.6 4_finish:300:7,-0.6,0.1:3.2 5_side:17:-0.3,6,0.3:3.0')
class St(film.Stadium):
    def __init__(s,**k): k['crowd']=0; super().__init__(**k)
S_NOW=['']; film.Stadium=St; last={}; Sh=film.Athlete.show
def show(a,d,*k,**w):
    if a.nm!='Hero' and S_NOW[0] in ('s01','s06'): [setattr(o_,'hide_render',True) for o_ in bpy.data.objects if o_.name.startswith(a.nm) or (a.head and o_.parent==a.head)]; return
    Sh(a,d,*k,**w)
    if a.nm=='Hero': last['d']=d
film.Athlete.show=show; O='/tmp/decathlon_work/m2/'
for S in A:
    S_NOW[0]=S
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    os.makedirs(O+S,exist_ok=True); sec,mk=film.SCENES[S]; f=mk(); film.quality(640,360,8); sc=bpy.context.scene; sc.cycles.max_bounces=2
    for a in C[S].split():
        nm,fr,o,w,*r=a.split(':'); film.human_now(S,round(float(fr))-1); f((float(fr)-1)/24); d=last['d']; m=film.com(d) if hasattr(film,'com') else d['P']; c=sc.camera; o=V([float(x) for x in o.split(',')]); p=m+o; p.z=max(p.z,.12); c.location=p; c.rotation_mode='QUATERNION'; q=(m-p).to_track_quat('-Z','Y'); c.rotation_quaternion=q@Q((0,0,1),math.radians(float(r[0]))) if r else q
        c.data.lens=c.data.sensor_width*o.length/float(w); c.data.dof.use_dof=False; sc.render.filepath=f'{O}{S}/{nm}.jpg'; bpy.ops.render.render(write_still=True); print('OK',S,nm,flush=True)
