"""THE LAST CHANCE - 100 m test, made only with code (Blender Cycles, no AI video).
Render in Blender:            python sprint.py OUT_DIR 1-240
Save the sequence for C++:    python sprint.py --export sequence.txt"""
import bpy, math, random, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rig import Rig, Runner, set_position, fk_arm, rot, sm, mixf
from mathutils import Vector, Matrix, Quaternion
FPS=24; A,B,C=3.0,7.0,10.0             # shot ends in seconds: before, during, after
rad=math.radians; random.seed(4)
sc=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
def mat(n,c,rough=.6,emit=0,sub=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough
    if emit: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=emit
    if sub: b.inputs['Subsurface Weight'].default_value=sub; b.inputs['Subsurface Radius'].default_value=(.03,.012,.006)
    return m
def mesh(n,v,f,ms,idx=None,smooth=True):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(p) for p in v],[],f)
    for m in ms: me.materials.append(m)
    for i,p in enumerate(me.polygons):
        p.use_smooth=smooth
        if idx: p.material_index=idx[i]
    o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
def lathe(n,prof,m,sx=1,sy=1,seg=20):
    """profile [(z, radius)] turned around z, squashed by sx, sy"""
    v=[];f=[]
    for z,r in prof: v+=[(r*sx*math.cos(2*math.pi*k/seg),r*sy*math.sin(2*math.pi*k/seg),z) for k in range(seg)]
    for j in range(len(prof)-1): f+=[(j*seg+k,j*seg+(k+1)%seg,(j+1)*seg+(k+1)%seg,(j+1)*seg+k) for k in range(seg)]
    f+=[tuple(reversed(range(seg))),tuple(range((len(prof)-1)*seg,len(prof)*seg))]
    return mesh(n,v,f,[m])
def limb(n,L,r0,r1,m,bulge=0):
    p=[(-r0*math.cos(a),max(.002,r0*math.sin(a))) for a in [k*math.pi/12 for k in range(7)]]
    p+=[(L*u,r0+(r1-r0)*u+bulge*math.sin(math.pi*min(1,u*1.35))) for u in (.15,.3,.45,.6,.75,.9)]
    p+=[(L+r1*math.sin(a),max(.002,r1*math.cos(a))) for a in [k*math.pi/12 for k in range(7)]]
    return lathe(n,p,m)
def ball(n,r,m,s=(1,1,1)):
    p=[(-r*math.cos(k*math.pi/14)*s[2],max(.0005,r*math.sin(k*math.pi/14))) for k in range(15)]
    return lathe(n,p,m,s[0],s[1],24)
SKIN=mat('skin',(.62,.36,.23),.5,0,.15); HAIR=mat('hair',(.86,.68,.33),.45); NAVY=mat('navy',(.012,.03,.13),.5)
WHITE=mat('white',(.85,.85,.85),.4); DARK=mat('dark',(.015,.012,.01),.25); TAPE=mat('tape',(.75,.68,.55),.8); LIP=mat('lip',(.35,.13,.1),.5)
T_LEN,TH,SH,UA,FA=.52,.45,.45,.31,.27
class Man:
    def __init__(s,n,skin,hair,kit,hero=False):
        s.p={}; a=s.p
        a['torso']=lathe(n+'t',[(-.03,.10),(.02,.145),(.12,.137),(.25,.152),(.38,.178),(.46,.17),(.52,.105),(.555,.06)],kit,.72,1.08)
        a['pelvis']=lathe(n+'p',[(-.13,.09),(-.08,.145),(0,.16),(.07,.145),(.10,.12)],kit,.8,1.05)
        a['neck']=limb(n+'n',.1,.057,.053,skin)
        for q in 'LR':
            a['th'+q]=limb(n+'th'+q,TH,.088,.056,skin,.012); a['so'+q]=limb(n+'so'+q,TH*.42,.106,.097,kit)
            a['sh'+q]=limb(n+'sh'+q,SH,.054,.036,skin,.02); a['ua'+q]=limb(n+'ua'+q,UA,.056,.041,skin,.009)
            a['fa'+q]=limb(n+'fa'+q,FA,.042,.028,skin,.006); a['ha'+q]=ball(n+'ha'+q,.05,skin,(.7,.95,1.25))
            a['fo'+q]=limb(n+'fo'+q,.19,.04,.032,WHITE)
        if hero: a['tape']=lathe(n+'tape',[(-.075,.062),(-.07,.067),(.06,.071),(.065,.066)],TAPE)
        s.head=bpy.data.objects.new(n+'head',None); sc.collection.objects.link(s.head)
        def h(o,loc,rot=(0,0,0)): o.parent=s.head; o.location=loc; o.rotation_euler=rot
        h(ball(n+'sk',.108,skin,(.95,.80,1.18)),(0,0,0)); h(ball(n+'jaw',.07,skin,(1.0,.92,.85)),(.030,0,-.070))
        h(ball(n+'hr',.114,hair,(.98,.86,1.05)),(-.020,0,.038))
        h(ball(n+'no',.017,skin,(1.1,.8,1.5)),(.106,0,-.018))
        for y in (-1,1):
            h(ball(n+'ear',.025,skin,(.8,.4,1.2)),(-.005,y*.088,-.012))
            h(ball(n+'ew',.0145,WHITE,(.6,1.25,.72)),(.092,y*.035,.012)); h(ball(n+'ei',.0082,DARK,(.6,1,1)),(.0995,y*.034,.012))
            b=limb(n+'br',.036,.0055,.004,DARK); h(b,(.099,y*.016,.030),(rad(-y*(74 if hero else 88)),0,0))
        s.mouth=ball(n+'m',.017,LIP,(.5,1.25,.38)); h(s.mouth,(.0985,0,-.062))
        if hero:
            for i in range(13):
                y=-.075+i*.0125; b=limb(n+'fr',.055+.012*math.sin(i*2.1),.012,.003,hair); h(b,(.066,y,.098),(rad(math.sin(i*1.7)*10),rad(140+7*math.sin(i*2.9)),0))
        # hang every body part on the skeleton
        s.rig=R=Rig(n+'_rig'); p=s.rig.P0; bpy.context.view_layer.update(); J=R.pb
        def along(a,b): return Matrix.Translation(a)@(b-a).to_track_quat('Z','Y').to_matrix().to_4x4()
        T=Matrix.Translation; R.attach(a['torso'],'chest',T(p+Vector((0,0,.04)))); R.attach(a['pelvis'],'pelvis',T(p)); R.attach(a['neck'],'head',T(p+Vector((0,0,.53)))); R.attach(s.head,'head',T(p+Vector((.022,0,.738))))
        for q in 'LR':
            h,k,an,ba=J['thigh.'+q].head.copy(),J['shin.'+q].head.copy(),J['shin.'+q].tail.copy(),J['foot.'+q].tail.copy(); sh,el,w=J['upperarm.'+q].head.copy(),J['forearm.'+q].head.copy(),J['forearm.'+q].tail.copy()
            R.attach(a['th'+q],'thigh.'+q,along(h,k)); R.attach(a['so'+q],'thigh.'+q,along(h,k)); R.attach(a['sh'+q],'shin.'+q,along(k,an)); R.attach(a['fo'+q],'foot.'+q,along(an+Vector((-.05,0,-.035)),an+Vector((.15,0,-.040))))
            R.attach(a['ua'+q],'upperarm.'+q,along(sh,el)); R.attach(a['fa'+q],'forearm.'+q,along(el,w)); R.attach(a['ha'+q],'forearm.'+q,along(w+(w-el).normalized()*.05,w+(w-el)))
            if q=='L' and 'tape' in a: R.attach(a['tape'],'shin.L',along(k,an))
hero=Man('hero',SKIN,HAIR,NAVY,True)
cols=[(.45,.02,.02),(.75,.45,.02),(.02,.25,.08),(.5,.5,.5),(.3,.05,.35),(.02,.3,.4),(.7,.2,.02)]
tones=[(.12,.055,.03),(.55,.32,.2),(.25,.12,.07),(.4,.22,.13),(.08,.04,.025),(.6,.38,.26),(.3,.16,.09)]
rivals=[(Man(f'r{i}',mat(f's{i}',tones[i],.5),DARK,mat(f'k{i}',cols[i],.5)),y,random.uniform(0,6.28),random.uniform(-.7,.5)) for i,y in enumerate((-3.66,-2.44,-1.22,1.22,2.44,3.66,4.88))]
# ---------------------------------------------------------------- stadium
def quad(n,x0,x1,y0,y1,z,m): return mesh(n,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],[m],None,False)
quad('grass',-200,250,-150,150,-.03,mat('grass',(.02,.075,.02),.9)); quad('track',-60,190,-6.1,6.8,0,mat('track',(.30,.05,.028),.85))
LINE=mat('line',(.8,.8,.8),.6)
for i in range(10): y=-4.27+i*1.22; quad('ln',-55,185,y-.025,y+.025,.004,LINE)
quad('start',-.05-0.55+1.0,.0+.45,-4.27,6.7,.005,LINE); quad('fin',99.95,100.05,-4.27,6.7,.005,LINE)
v=[];f=[];ix=[]; cm=[mat(f'c{i}',c,.8) for i,c in enumerate([(.5,.06,.05),(.6,.55,.5),(.05,.1,.35),(.55,.4,.05),(.08,.08,.09),(.05,.28,.12),(.4,.24,.16)])]
def bx(c,s,m):
    n=len(v); v.extend([(c[0]+a*s[0],c[1]+b*s[1],c[2]+d*s[2]) for a in(-.5,.5) for b in(-.5,.5) for d in(-.5,.5)])
    f.extend([(n,n+1,n+3,n+2),(n+4,n+6,n+7,n+5),(n,n+4,n+5,n+1),(n+2,n+3,n+7,n+6),(n,n+2,n+6,n+4),(n+1,n+5,n+7,n+3)]); ix.extend([m]*6)
def seats(fn,n,rows):
    for r in range(rows):
        for k in range(n):
            if random.random()<.1: continue
            x,y,z=fn(k+random.uniform(-.2,.2),r); m=random.randrange(6); bx((x,y,z+.35),(.42,.4,.62),m); bx((x,y,z+.8),(.22,.22,.26),6)
seats(lambda k,r:(-45+k*.75,13+r*.85,1.3+r*.55),310,26); seats(lambda k,r:(150+r*.85,-45+k*.75,1.3+r*.55),84,26)
crowd=mesh('crowd',v,f,cm,ix,False)
CON=mat('con',(.10,.10,.115),.9)
mesh('bank',[(-60,12.3,0),(200,12.3,0),(200,36,16),(-60,36,16),(-60,12.3,1.1),(200,12.3,1.1)],[(0,1,5,4),(4,5,2,3)],[CON],None,False)
mesh('bank2',[(149.3,-60,0),(149.3,40,0),(173,40,16),(173,-60,16),(149.3,-60,1.1),(149.3,40,1.1)],[(0,1,5,4),(4,5,2,3)],[CON],None,False)
quad('board',-60,200,12.2,12.21,0,CON); mesh('led',[(-60,12.2,.1),(200,12.2,.1),(200,12.2,1.0),(-60,12.2,1.0)],[(0,1,2,3)],[mat('led',(.03,.10,.32),.4,1.2)],None,False)
mesh('roof',[(-60,24,24),(200,24,24),(200,42,21),(-60,42,21)],[(0,1,2,3)],[CON],None,False)
LAMP=mat('lamp',(1,.96,.88),.4,45)
for x in range(-50,200,14):
    mesh('lamp',[(x,23.9,23.4),(x+7,23.9,23.4),(x+7,23.9,24.6),(x,23.9,24.6)],[(0,1,2,3)],[LAMP],None,False)
for y in range(-40,40,16): mesh('lamp2',[(172,y,23),(172,y+8,23),(172,y+8,24.6),(172,y,24.6)],[(0,1,2,3)],[LAMP],None,False)
def area(loc,to,p,size,c=(1,.95,.87)):
    l=bpy.data.lights.new('a','AREA'); l.energy=p; l.size=size; l.color=c; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); return o
key=area((0,0,0),(1,0,0),2600,3); rim=area((0,0,0),(1,0,0),4200,4,(.72,.84,1)); 
for x in (0,40,80,120): area((x,-8,30),(x,20,6),30000,14)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.006,.011,.03,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.0
conf=[]
for i in range(260):
    o=quad('cf',-.03,.03,-.045,.045,0,cm[i%6] if i%6!=4 else HAIR); conf.append((o,random.uniform(101,113),random.uniform(-5,6),random.uniform(1,9),random.uniform(0,6),random.uniform(.6,1.2)))
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cam.rotation_mode='QUATERNION'; cd.dof.use_dof=True
# ---------------------------------------------------------------- timing
LINE_X=.62; V=9.5; F=2.25; HOT=lambda t:1
men=[(hero,0,.10,0)]+rivals
def slow(m): return (lambda t:m*(9.5-6.4*sm(t,.35,2.9)), lambda t:2.25-.80*sm(t,.4,2.9), lambda t:1-.85*sm(t,.35,2.6))
race=[Runner(52+(off if i else 0),ph/6.28 if i else .1,(lambda t,i=i:V-(0 if not i else .17*sm(t,.4,2))),(lambda t,i=i:F*(1+.012*(i%3-1)*(i>0))),HOT,B-A,y) for i,(m,y,ph,off) in enumerate(men)]
home=[Runner(97.6+(off-2.0 if i else 0),ph/6.28 if i else .1,*slow(1 if not i else .97-.01*(i%3)),C-B,y) for i,(m,y,ph,off) in enumerate(men)]
def frame(fr,key=None):
    t=(fr-1)/FPS; D=[]
    if t<A:                                  # before: the set position
        u=t/A; br=math.sin(t*4.4); d=set_position(LINE_X,0,74-33*sm(t,1.0,2.0),br); d['blink']=max(sm(t,.28,.36)-sm(t,.40,.52),sm(t,2.0,2.06)-sm(t,2.10,2.2)); D=[d]
        D+=[set_position(LINE_X,y,66+8*math.sin(i*2+2),.5*math.sin(t*4+i)) for i,(m,y,ph,off) in enumerate(rivals)]
    elif t<B: D=[r.pose(t-A) for r in race]   # during
    else:                                    # after: slows, arms rise
        q=t-B; D=[r.pose(q) for r in home]; d=D[0]; w=sm(q,.55,1.25); d['blink']=.75*w; d['open']=mixf(d['open'],1,w); d['Rc']=rot(7-13*w,0) if w else d['Rc']; d['Rh']=rot(3-17*w,0)
        if w:
            for i in (0,1):
                a=[d['wrist'][i].copy(),d['elbow'][i].copy()]; fk_arm(d,i,161+4*math.sin(q*9+i),15,24,-.3); up=[d['wrist'][i].copy(),d['elbow'][i].copy()]
                k=sm(q,.55,1.25); sidey=Vector((.22,(.30 if i==0 else -.30),0))*math.sin(math.pi*k); d['wrist'][i]=a[0].lerp(up[0],k)+sidey; d['elbow'][i]=a[1].lerp(up[1],k)+sidey
    for (m,*_),d in zip(men,D): m.rig.set(d,key)
    bpy.context.view_layer.update(); hero_h=hero.rig.hc.copy()
    for (m,*_),d in zip(men,D): m.mouth.scale=(1,1-.25*d['open'],1+2.6*d['open'])
    if t<A: c=Vector((2.45-.95*u,-.62+.10*u,.52)); tg=hero_h+Vector((0,-.02,.03-.045*u)); lens=43; fs=2.8
    elif t<B: s=t-A; x=race[0].at(race[0].X,s); q=sm(s,0,4); c=Vector((x+2.0+2.3*q,-7.0+2.6*q,1.02+.012*math.sin(s*17))); tg=Vector((x+.28-.1*q,0,1.13+.10*q+.008*math.sin(s*23))); lens=33+5*q; fs=2.8
    else: q=t-B; x=home[0].at(home[0].X,q); k=sm(q,0,3); c=Vector((x+5.2-1.7*k,-1.65+.2*k,.72)); tg=Vector((x,.12,hero_h.z-.16+.02*k)); lens=28; fs=3.0
    cam.location=c; cam.rotation_quaternion=(tg-c).to_track_quat('-Z','Y'); cd.lens=lens; cd.dof.focus_distance=(hero_h-c).length; cd.dof.aperture_fstop=fs
    if key:
        cam.keyframe_insert('location',frame=key); cam.keyframe_insert('rotation_quaternion',frame=key); cd.keyframe_insert('lens',frame=key); cd.dof.keyframe_insert('focus_distance',frame=key)
    key_l=key; key_=hero_h
    for l,o in ((globals()['key'],Vector((3.2,-3.6,2.6))),(rim,Vector((-3.4,3.8,3.6)))): l.location=key_+o; l.rotation_euler=(key_-l.location).to_track_quat('-Z','Y').to_euler()
    for o,cx,cy,cz,p,sp in conf:
        o.hide_render=t<B; o.location=(cx+.3*math.sin(t*2+p),cy,max(.02,cz-sp*(t-B)*.9)); o.rotation_euler=(t*5+p,t*4+p*2,p)
    return D
r=sc.render; r.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=int(os.environ.get('SPP',20)); sc.cycles.use_denoising=True; sc.cycles.max_bounces=3; sc.cycles.use_adaptive_sampling=True
r.resolution_x,r.resolution_y=int(os.environ.get('W',960)),int(os.environ.get('H',540)); r.image_settings.file_format='JPEG'; r.image_settings.quality=94; r.use_persistent_data=True
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
def export(path):
    'one line per frame: camera, then every joint of every athlete. The C++ renderer reads this. Also saves the animated .blend'
    n=round(C*FPS); sc.frame_end=n; slide=0; miss=0; last={}
    with open(path,'w') as f:
        f.write(f'{n} {len(men)} {FPS:g}\n')
        for fr in range(1,n+1):
            D=frame(fr,fr); t=(fr-1)/FPS; w=cam.rotation_quaternion@Vector((0,0,-1)); shot=0 if t<A else 1 if t<B else 2
            f.write(' '.join(f'{x:.5f}' for x in (shot,*cam.location,*w,cd.lens/36*2.39,cd.dof.focus_distance,cd.dof.aperture_fstop)))
            for j,((m,*_),d) in enumerate(zip(men,D)):
                Q=m.rig.joints(); f.write(' '+' '.join(f'{x:.5f}' for v in Q for x in v)+f" {d['open']:.4f} {d['blink']:.4f}")
                for i in (0,1):
                    miss=max(miss,(Q[6+4*i]-d['ankle'][i]).length); ball=Q[7+4*i]; pl=d['plant'][i]
                    if pl is not None:
                        k=(j,i,shot,pl); slide=max(slide,abs(ball.x-last.setdefault(k,ball.x)))
            f.write('\n')
    print(f'EXPORTED {n} frames | largest foot slide while planted {slide*1000:.1f} mm | largest gap between foot control and solved leg {miss*1000:.1f} mm')
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('sprint_rig.blend'))
if __name__=='__main__' and sys.argv[1]=='--export': export(sys.argv[2])
elif __name__=='__main__':
    out=sys.argv[1]; fr=[]
    for a in sys.argv[2:]: fr+=range(int(a.split('-')[0]),int(a.split('-')[-1])+1)
    import time
    for f in fr:
        p=f'{out}/{f:04d}.jpg'
        if os.path.exists(p): continue
        q=time.time(); frame(f); r.filepath=p; bpy.ops.render.render(write_still=True); print('FRAME',f,round(time.time()-q,1),flush=True)
