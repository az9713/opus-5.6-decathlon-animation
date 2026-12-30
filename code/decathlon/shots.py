# run by scene.py: every shot = athletes + equipment + camera path + clock.  t = seconds of film, tc = seconds of the clip (real time unless a factor is given)
LANE=lambda k:-(R0+LW*(k-.5)); LINE100=STR-100
def path(c,t,key='root',s=.12):
    "smoothed world path of an athlete, for the camera"
    q=np.linspace(-2*s,2*s,9); w=np.exp(-.5*(q/s)**2); w/=w.sum(); t=np.atleast_1d(np.asarray(t,float)); return sum(wi*c.at(t+qi,key) for qi,wi in zip(q,w))
vec=lambda *a:np.array(a,float)
def follow(c,off,look=(0,0,0),s=.12): return (lambda t:path(c,t,s=s)*[1,1,0]+vec(*off)),(lambda t:path(c,t,s=s)*[1,1,.6]+vec(0,0,.42)+vec(*look))
def finish_set(name,cast,tf,gaps,lanes,x=STR):
    out=[]
    for who,l in lanes.items():
        d=np.load(f'{HERE}/assets/clips/{name}_{who}.npz'); r=lerp(d['root'],np.array([tf]))[0]; out.append(Clip(f'{name}_{who}',(x-gaps[who]-r[0],LANE(l),0),tmap=cast))
    return out
def runway(c,x0,x1,w,m=None): strip('runway',x0,x1,-w/2,w/2,.006,m or RED,c.E); boxes('rl',[(((x0+x1)/2,s*w/2,.009),(x1-x0,.05,.002)) for s in(-1,1)],WHITE,c.E)
def circle(c,r,sector=17.46,far=60,yaw=0):
    a=np.linspace(0,2*np.pi,80,endpoint=False); mesh('pad',np.c_[r*np.cos(a),r*np.sin(a),0*a+.016],[tuple(range(80))],GREY,c.E); V=[];F=[]
    for i,b in enumerate(a): V+=[((r)*np.cos(b),(r)*np.sin(b),.02),((r+.05)*np.cos(b),(r+.05)*np.sin(b),.02)]; j=2*i; k=(j+2)%160; F.append((j,j+1,k+1,k))
    mesh('rim',V,F,WHITE,c.E)
    for s in(-1,1): z=math.radians(s*sector-yaw); d=vec(math.cos(z),math.sin(z),0); n_=vec(-d[1],d[0],0)*.025; mesh('sector',[d*(r+.06)-n_+[0,0,.015],d*far-n_+[0,0,.015],d*far+n_+[0,0,.015],d*(r+.06)+n_+[0,0,.015]],[(0,1,2,3)],WHITE,c.E)
FR=lambda a,b:np.arange(-1,(b-a)*2+3)/2.
def S_title(): return dict(dur=4.6,clips=[],pos=lambda t:vec(-128,-96,52)+np.outer(smooth(t,-1,6),vec(34,14,-9)),tgt=lambda t:np.tile(vec(4,6,2),(len(t),1)),lens=26,f=0,near=4)
def S_start():
    gun=1.5; cl=[Clip('start_'+w,(LINE100-float(np.load(f'{HERE}/assets/clips/start_{w}.npz')['line']),LANE(l),0),tmap=lambda t,r=r:np.maximum(0,t-gun)+.16-r if False else np.maximum(0,t-gun-r)+.18) for w,l,r in(('hero',4,.0),('red',5,.012),('green',3,.02),('gold',2,.03),('teal',6,.008))]
    for c in cl:
        L,R=c.d['blockL'],c.d['blockR']; x=min(L[0],R[0]); pads=[]
        for p in(L,R): a=math.radians(52); Rm_=np.array([[math.cos(a),0,-math.sin(a)],[0,1,0],[math.sin(a),0,math.cos(a)]]); pads.append(((p[0]-.075,p[1],p[2]-.045),(.20,.10,.03),Rm_.T@np.diag([1,1,1])))
        boxes('pads',pads,mat('pad',(.55,.04,.03),.6),c.E,.004); boxes('rail',[(((x+max(L[0],R[0]))/2-.03,0,.02),(abs(L[0]-R[0])+.42,.07,.025))]+[((p[0]-.10,p[1]*.55,.05),(.03,abs(p[1])*1.1,.03)) for p in(L,R)],STEEL,c.E,.003)
    h=cl[0]; k=lambda t:smooth(t,gun+.1,4.6)[:,None]
    return dict(dur=3.1,clips=cl,pos=lambda t:vec(LINE100+3.9,LANE(4)+3.1,.62)+k(t)*vec(4.6,1.6,.55),tgt=lambda t:path(h,t,s=.2)*[1,1,.45]+vec(.15,-.55*0,.28),lens=lambda t:42-6*smooth(t,gun,4),f=4)
GAP=dict(hero=0,red=.55,teal=1.2,green=1.75,gold=2.7)
def S_sprint(): cl=finish_set('sprint',lambda t:t+.35,4.75,GAP,dict(hero=4,red=5,green=3,gold=2,teal=6)); h=cl[0]; p,q=follow(h,(3.4,7.4,1.15),(.2,-.6,0)); return dict(dur=2.6,clips=cl,pos=p,tgt=q,lens=40,f=4)
def S_finish100(): cl=finish_set('sprint',lambda t:t+3.0,4.75,GAP,dict(hero=4,red=5,green=3,gold=2,teal=6)); h=cl[0]; return dict(dur=2.2,clips=cl,pos=lambda t:np.tile(vec(STR+21,LANE(4)+1.9,1.45),(len(t),1)),tgt=lambda t:path(h,t)*[1,0,0]+vec(0,LANE(4)-.35,1.0),lens=lambda t:135-45*smooth(t,.3,2.2),f=4)
def lj(tmap):
    c=Clip('longjump',(8-19.64,-30,0),tmap=tmap); b=float(c.d['board']); runway(c,-30,b+1.9,1.22); boxes('board',[((b-.10,0,.010),(.20,1.22,.004))],WHITE,c.E); boxes('plast',[((b+.05,0,.011),(.10,1.22,.006))],mat('plast',(.05,.35,.08),.5),c.E); return c
def S_lj(): c=lj(lambda t:t+.35); return dict(dur=4.1,clips=[c],pos=lambda t:vec(12.2,-21.8,1.35)+np.outer(smooth(t,0,4),vec(1.0,-.6,0)),tgt=lambda t:path(c,t,s=.16)*[1,1,.55]+vec(.5*0,0,.45),lens=lambda t:44-6*smooth(t,1.2,2.4),f=5,sand=c)
def S_lj_slow(): c=lj(lambda t:2.02+.3*t); return dict(dur=4.7,clips=[c],pos=lambda t:np.tile(vec(18.6,-26.6,.75),(len(t),1)),tgt=lambda t:path(c,t,s=.3)*[1,1,.8]+vec(0,0,.12),lens=lambda t:40+10*smooth(t,2.5,4.5),f=2.8,sand=c,slow=.3)
def shotput(tmap): c=Clip('shot',(-52,-10,0),yaw=13.,tmap=tmap,grip=dict(R=[(0,.42),(float(1.48),.42),(1.53,.12)])); circle(c,1.0675,far=30,yaw=13); a=np.linspace(-.6,.6,14); boxes('toe',[((1.13*math.cos(x-math.radians(13)),1.13*math.sin(x-math.radians(13)),.05),(.11,.12,.10),np.array([[math.cos(x-.227),-math.sin(x-.227),0],[math.sin(x-.227),math.cos(x-.227),0],[0,0,1]])) for x in a],WHITE,c.E); c.imp='shot'; return c
def S_shot(): c=shotput(lambda t:t+.0); return dict(dur=2.45,clips=[c],pos=lambda t:vec(-49.9,-15.2,1.3)+np.outer(smooth(t,0,3),vec(.5,.2,0)),tgt=lambda t:path(c,t,s=.25)*[1,1,.4]+vec(.3,0,.58),lens=35,f=4)
def S_shot_fly(): c=shotput(lambda t:t+1.38); ip=lambda t:c.world(c.prop_at(np.clip(c.tmap(t),0,9))[0]); L_=c.world(c.d['land_at']); return dict(dur=2.6,clips=[c],pos=lambda t:np.tile(L_+vec(-1.2,-4.6,.62),(len(t),1)),tgt=lambda t:ip(t)*[1,1,1]+vec(0,0,.12),lens=lambda t:62-22*smooth(t,.2,1.4),f=5.6)
def hj(tmap):
    c=Clip('highjump',(60,-1.,0),tmap=tmap); h=float(c.d['bar']); c.bar_h=h; bar(c,h,0.,1.99); standards(c,h,0.,1.99,2.6); c.mats=[(.12,3.6,-2.2,3.3,float(c.d['top']),(.05,.13,.42),'hjmat')]; return c
def S_hj(): c=hj(lambda t:t+.45); return dict(dur=3.9,clips=[c],pos=lambda t:vec(55.6,5.9,2.35)+np.outer(smooth(t,0,3),vec(.8,-.3,0)),tgt=lambda t:path(c,t,s=.2)*[1,1,.6]+vec(0,0,.45),lens=lambda t:38-6*smooth(t,.5,1.8),f=5)
def S_hj_slow(): c=hj(lambda t:1.80+.28*t); return dict(dur=5.2,clips=[c],pos=lambda t:np.tile(vec(56.9,5.4,1.8),(len(t),1)),tgt=lambda t:path(c,t,s=.3)*[1,1,.75]+vec(0,0,.38),lens=lambda t:46-4*smooth(t,1,3),f=4,slow=.28)
def S_m400(): cl=finish_set('m400',lambda t:t+.8,3.0,dict(hero=0,red=1.0,green=1.9,gold=2.6),dict(hero=5,red=6,green=4,gold=3),x=0.); h=cl[0]; p,q=follow(h,(6.6,4.2,1.25),(-.6,-.5,0)); return dict(dur=3.4,clips=cl,pos=p,tgt=q,lens=lambda t:48-6*smooth(t,0,3),f=4)
def hurdles_(t0):
    cl=[]; 
    for w,l,dl in(('hero',4,0),('red',5,.10),('green',3,.17),('teal',6,.06)):
        d=np.load(f'{HERE}/assets/clips/hurdles_{w}.npz'); x0=STR-110+13.72+9.14*3; cl.append(Clip('hurdles_'+w,(x0-float(d['hx'][0]),LANE(l),0),tmap=lambda t,dl=dl:t+t0-dl))
    for l in range(2,8): [hurdle(STR-110+13.72+9.14*k,LANE(l)) for k in range(10)]
    return cl
def S_hurdles(): cl=hurdles_(.42); h=cl[0]; return dict(dur=2.9,clips=cl,pos=lambda t:np.tile(vec(STR-110+13.72+9.14*6+5.2,LANE(4)+1.2,1.95),(len(t),1)),tgt=lambda t:path(h,t)*[1,0,0]+vec(0,LANE(4)-.4,1.05),lens=lambda t:95-50*smooth(t,.2,2.9),f=4)
def S_hurdles_slow(): cl=hurdles_(0); h=cl[0]; [setattr(c,'tmap',(lambda t,dl=dl:1.62-dl+.35*t)) for c,dl in zip(cl,(0,.10,.17,.06))]; p,q=follow(h,(1.9,4.6,1.15),(.1,-.2,.12),s=.4); return dict(dur=3.6,clips=cl,pos=p,tgt=q,lens=38,f=4,slow=.35)
def cage(c):
    P=[(-3.6+0*0,-2.6),(-3.6,2.6),(-1.2,3.9),(1.6,4.1),(4.0,3.6),(-1.2,-3.9),(1.6,-4.1),(4.0,-3.6)]; boxes('posts',[((x,y,2.6),(.09,.09,5.2)) for x,y in P],STEEL,c.E); m=bpy.data.materials.new('net'); m.use_nodes=True; t=m.node_tree; N,L=t.nodes,t.links; b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.05,.05,.05,1); u=N.new('ShaderNodeUVMap'); s=N.new('ShaderNodeSeparateXYZ'); L.new(u.outputs[0],s.inputs[0]); mx=N.new('ShaderNodeMath'); mx.operation='MAXIMUM'
    for i in(0,1): f=N.new('ShaderNodeMath'); f.operation='FRACT'; L.new(s.outputs[i],f.inputs[0]); g=N.new('ShaderNodeMath'); g.operation='LESS_THAN'; g.inputs[1].default_value=.09; L.new(f.outputs[0],g.inputs[0]); L.new(g.outputs[0],mx.inputs[i])
    L.new(mx.outputs[0],b.inputs['Alpha']); m.surface_render_method='DITHERED'
    for a,b_ in((4,3),(3,2),(2,1),(1,0),(0,5),(5,6),(6,7)):
        p,q=np.array(P[a]),np.array(P[b_]); l=np.linalg.norm(q-p)/.06; mesh('net',[(*p,.05),(*q,.05),(*q,5.1),(*p,5.1)],[(0,1,2,3)],m,c.E,uv=[(0,0),(l,0),(l,84),(0,84)])
def disc(tmap): c=Clip('discus',(-54,8,0),yaw=18.,tmap=tmap,grip=dict(R=[(0,.35),(2.12,.30),(2.17,.10)])); circle(c,1.25,far=70,yaw=18); cage(c); c.imp='discus'; return c
def S_discus(): c=disc(lambda t:t+.35); return dict(dur=2.35,clips=[c],pos=lambda t:vec(-48.3,10.2,1.5)+np.outer(smooth(t,0,3),vec(-.6,-.3,0)),tgt=lambda t:path(c,t,s=.25)*[1,1,.4]+vec(0,0,.66),lens=lambda t:36-7*smooth(t,.9,2.0),f=3.5)
def S_discus_fly(): c=disc(lambda t:t+2.2); ip=lambda t:c.world(c.prop_at(c.tmap(t))[0]); return dict(dur=2.9,clips=[c],pos=lambda t:np.tile(vec(-8.4,15.5,1.6),(len(t),1)),tgt=lambda t:ip(t)+vec(0,0,.0),lens=lambda t:70+15*smooth(t,.5,2.4),f=5.6)
def pv(tmap):
    e=float(np.load(HERE+'/assets/clips/polevault.npz')['release'])/60       # the hands open at the release
    c=Clip('polevault',(10,20,0),tmap=tmap,grip=dict(R=[(0,.72),(e,.72),(e+.08,.2)],L=[(0,.72),(e-.93,.72),(e-.83,.2)])); h=float(c.d['bar']); x=float(c.d['barx']); bar(c,h,x,2.24); standards(c,h,x,2.24,5.6); runway(c,-42,-1.0,1.22); top=float(c.d['top']); c.mats=[(.62,6.6,-3.,3.,top,(.42,.05,.05),'pvmat')]; boxes('front',[((-.35,s*1.75,top/2),(1.9,2.1,top)) for s in(-1,1)],cloth_mat('front',(.42,.05,.05)),c.E,.12)
    V=[(-1.0,-.3,.008),(-1.0,.3,.008),(.0,.08,-.2),(.0,-.08,-.2),(.08,.21,.008),(.08,-.21,.008)]; mesh('box',V,[(0,3,2,1),(3,5,4,2)],WHITE,c.E); return c
def S_pv(): c=pv(lambda t:t+.30); return dict(dur=5.0,clips=[c],pos=lambda t:vec(3.6,31.8,1.7)+np.outer(smooth(t,0,4),vec(1.4,-.4,.3)),tgt=lambda t:path(c,t,s=.25)*[1,1,.92]+vec(.5,0,.15),lens=lambda t:42-8*smooth(t,.6,1.6)+8*smooth(t,3.4,4.6),f=6)
def S_pv_slow(): c=pv(lambda t:2.72+.32*t); return dict(dur=5.6,clips=[c],pos=lambda t:np.tile(vec(4.4,27.2,3.1),(len(t),1)),tgt=lambda t:path(c,t,s=.35)*[1,1,1]+vec(.1,0,-.1),lens=lambda t:40+4*smooth(t,1,4),f=4,slow=.32)
ARC=5.65                                                # scratch line: 0.17 m in front of the last foot
def jav(tmap): c=Clip('javelin',(-40-4.6,2,0),yaw=-8.,tmap=tmap,grip=dict(R=[(0,.66),(1.89,.66),(1.94,.1)])); strip('jrun',-34,ARC,-2,2,.006,RED,c.E); boxes('jl',[(((ARC-34)/2,s*2,.009),(ARC+34,.05,.002)) for s in(-1,1)],WHITE,c.E); a=np.linspace(-.25,.25,16); boxes('arc',[((ARC-8*(1-math.cos(q)),8*math.sin(q),.010),(.07,.30,.003)) for q in a],WHITE,c.E); c.imp='javelin'; return c
def S_jav(): c=jav(lambda t:t+.05); p,q=follow(c,(2.6,7.0,1.3),(.35,0,.22),s=.25); return dict(dur=2.9,clips=[c],pos=lambda t:p(np.minimum(t,2.1)),tgt=q,lens=36,f=4)
def S_jav_fly(): c=jav(lambda t:t+1.95); ip=lambda t:c.world(c.prop_at(c.tmap(np.minimum(t,int(c.d['rel'])/60+float(c.d['T'])-2.05)))[0]); return dict(dur=2.9,clips=[c],pos=lambda t:np.tile(vec(-4.6,9.6,1.25),(len(t),1)),tgt=lambda t:ip(t)+vec(0,0,.15),lens=lambda t:46+10*smooth(t,1.,2.),f=5.6)
def m1500(tmap,x,tf,gaps): return finish_set('m1500',tmap,tf,gaps,dict(hero=1.35,red=1.0,green=1.9,gold=1.55,teal=1.05),x=x)
def S_m1500(): cl=m1500(lambda t:t+.5,0.,2.5,dict(hero=0,red=1.3,teal=3.0,green=1.9,gold=4.2)); h=cl[0]; p,q=follow(h,(6.4,2.7,1.3),(-1.0,.0,0)); return dict(dur=3.8,clips=cl,pos=p,tgt=q,lens=lambda t:46+4*smooth(t,0,4),f=3.5)
def S_m1500_fin(): cl=m1500(lambda t:1.4+.6*t,STR,3.4,dict(hero=0,red=2.4,teal=4.6,green=3.4,gold=6.2)); h=cl[0]; return dict(dur=4.0,clips=cl,pos=lambda t:np.tile(vec(STR+10.5,LANE(1.3)+1.1,1.45),(len(t),1)),tgt=lambda t:path(h,t)*[1,0,0]+vec(0,LANE(1.35),1.08),lens=lambda t:105-35*smooth(t,.5,4),f=2.8,slow=.6)
def S_end(): return dict(dur=5.6,clips=[],pos=lambda t:vec(40,10,2.2)+np.outer(smooth(t,-1.5,7.5),vec(14,10,34)),tgt=lambda t:np.tile(vec(-30,-12,5),(len(t),1)),lens=24,f=0,near=1)
ORDER='title start sprint finish100 lj lj_slow shot shot_fly hj hj_slow m400 hurdles hurdles_slow discus discus_fly pv pv_slow jav jav_fly m1500 m1500_fin end'.split()

def main():
    a=sys.argv[sys.argv.index('--')+1:]; name=a[0]; out=a[1]; rng=a[2] if len(a)>2 else 'all'; W=int(a[3]) if len(a)>3 else 1280; import time; T0=time.time()
    HOLES[:]=HOLES[:1] if name.startswith('lj') else HOLES[1:] if name.startswith('pv') else []
    rows=stadium(); sh=globals()['S_'+name](); n=int(round(sh['dur']*FPS)); fr=np.arange(-2,2*n+3)/2.; up=[]
    for c in sh['clips']:
        c.build(fr)
        if getattr(c,'imp',None): up.append(implement(c,c.imp,fr))
        if 'pole' in c.d.files: pole_object(c,fr)
        for m in getattr(c,'mats',[]): up.append(mat_object(c,*m))
    if 'sand' in sh: up.append(sand(sh['sand'],fr))
    # camera
    cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); COL.objects.link(cam); sc.camera=cam; cd.sensor_width=36; cd.clip_end=4000 if sh.get('near') else 900; cd.clip_start=sh.get('near',.1); t=fr/FPS; P=np.asarray(sh['pos'](t)); Q=np.asarray(sh['tgt'](t)); P=P+np.c_[.006*np.sin(1.3*t),.006*np.sin(1.7*t+1),.005*np.sin(2.1*t+2)]; z=-unit(Q-P); x=unit(np.cross([0,0,1.],z)); M=np.stack([x,np.cross(z,x),z],-1); key_object(cam,P,mat2quat(M),fr); ln=np.asarray(sh['lens'](t) if callable(sh['lens']) else np.full(len(t),float(sh['lens']))); fcurves(cd,'lens',ln,fr)
    if sh['f']: cd.dof.use_dof=True; cd.dof.aperture_fstop=sh['f']; fcurves(cd,'dof.focus_distance',np.linalg.norm(Q-P,axis=1),fr)
    asp=804/1920; ix=np.linspace(0,len(t)-1,14).astype(int)
    def keep(S):
        k=np.zeros(len(S),bool); C=S+[0,0,.8]
        for i in ix: q=(C-P[i])@M[i]; d=np.maximum(-q[:,2],1e-3); h=18/ln[i]; k|=(q[:,2]<0)&(np.abs(q[:,0])<d*h*1.08+1.5)&(np.abs(q[:,1])<d*h*asp*1.12+1.5)
        return k
    cr=crowd(rows,keep)
    # light: low sun from the north-west, clear sky
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; N=w.node_tree.nodes; sk=N.new('ShaderNodeTexSky'); el,az=math.radians(33),math.radians(62); sk.sky_type='MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in [e.identifier for e in sk.bl_rna.properties['sky_type'].enum_items] else 'NISHITA'; sk.sun_elevation=el; sk.sun_disc=False
    d=vec(math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)); sk.sun_rotation=math.pi/2-az; w.node_tree.links.new(sk.outputs[0],N['Background'].inputs[0]); N['Background'].inputs[1].default_value=.085
    l=bpy.data.lights.new('sun','SUN'); l.energy=3.6; l.angle=math.radians(.6); l.color=(1,.90,.76); o=bpy.data.objects.new('sun',l); COL.objects.link(o); o.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler()
    r=sc.render; r.engine='BLENDER_EEVEE'; r.resolution_x=W; r.resolution_y=int(round(W*asp/2)*2); r.fps=FPS; e=sc.eevee; e.taa_render_samples=32; r.use_motion_blur=True; r.motion_blur_shutter=.5; e.motion_blur_steps=2 if hasattr(e,'motion_blur_steps') else 1; r.use_persistent_data=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.42; e.use_raytracing=False; r.image_settings.file_format='JPEG'; r.image_settings.quality=95
    if '--ray' in a: e.use_raytracing=True
    fs=range(n) if rng=='all' else range(0,n,int(rng[6:])) if rng.startswith('every:') else [int(v) for v in rng.split(',')] if ',' in rng or rng.isdigit() else range(int(rng.split('-')[0]),min(n,int(rng.split('-')[1])+1)); os.makedirs(out,exist_ok=True); print('setup %.0f s, %d frames'%(time.time()-T0,n),flush=True)
    for f in fs:
        p=f'{out}/{name}_{f:04d}.jpg'
        if os.path.exists(p) and rng=='all': continue
        t1=time.time(); cr(f/FPS); [u(f/FPS) for u in up]; sc.frame_set(f); r.filepath=p; bpy.ops.render.render(write_still=True); print('frame',f,'%.1f s'%(time.time()-t1),flush=True)
main()
