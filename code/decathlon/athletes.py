"""Build the athletes (MakeHuman CC0 bodies through the MPFB add-on) -> assets/athletes.blend + assets/skeleton.json
blender -b -P athletes.py"""
import bpy, json, os, sys, math, bmesh, glob
import numpy as np
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__)); MH=HERE+'/assets/mh/'
bpy.ops.wm.read_homefile(use_empty=True)
import addon_utils; addon_utils.enable('bl_ext.blender_org.mpfb')
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService

C,A,Y=dict(caucasian=1.,african=0.,asian=0.),dict(caucasian=0.,african=1.,asian=0.),dict(caucasian=.1,african=0.,asian=.9)
CAST={ # name: race, skin, hair, brow, eyes, kit colour, trim colour, shoe, muscle, weight, height, age
 'hero' :(C,'young_caucasian_male','short02','eyebrow001','blue',(.012,.045,.21),(.95,.42,.02),'shoes05',.86,.47,.62,.55),
 'red'  :(A,'young_african_male',None,None,'brown',(.42,.012,.012),(.85,.85,.85),'shoes05',.88,.46,.64,.55),
 'green':(C,'young_caucasian_male2','short01','eyebrow006','brown',(.008,.13,.045),(.9,.9,.9),'shoes06',.90,.52,.66,.58),
 'gold' :(Y,'young_asian_male','short04','eyebrow010','brown',(.62,.32,.01),(.02,.02,.02),'shoes05',.82,.47,.60,.53),
 'teal' :(A,'young_african_male','afro01',None,'brown',(.01,.23,.28),(.95,.95,.95),'shoes06',.85,.45,.58,.55)}

def simple(name,rgb,rough,sheen=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Roughness'].default_value=rough
    if sheen: b.inputs['Sheen Weight'].default_value=sheen
    return m

def tex_mat(name,png,rough=.5,sss=0,alpha=False,tint=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']
    i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(png,check_existing=True); src=i.outputs[0]
    if tint:
        x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; t.links.new(src,x.inputs[6]); x.inputs[7].default_value=(*tint,1); src=x.outputs[2]
    t.links.new(src,b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(1,.35,.2); b.inputs['Subsurface Scale'].default_value=.008
    if alpha: t.links.new(i.outputs[1],b.inputs['Alpha']); m.surface_render_method='DITHERED'
    if sss:   # skin pores / sweat break-up
        n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=900; bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.08; bu.inputs['Distance'].default_value=.001
        t.links.new(n.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],b.inputs['Normal'])
    return m

def garment(body,name,g,off,rgb,trim,rough=.6,bib=None,zb=0,yc=0):
    "copy of the body skin, lifted by off; g(p)>0 is cloth. The cut line is a smooth function in the shader, so the edge does not follow the mesh"
    o=body.copy(); o.data=body.data.copy(); o.name=name; bpy.context.scene.collection.objects.link(o)
    for m in [m for m in o.modifiers if m.type!='ARMATURE']: o.modifiers.remove(m)
    arm={v.index for v in body.vertex_groups if any(k in v.name for k in ('upperarm','lowerarm','wrist','finger','metacarpal'))}
    ok=[sum(x.weight for x in v.groups if x.group in arm)<.45 for v in o.data.vertices]
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); val=[g(v.co) if ok[v.index] else -.05 for v in bm.verts]; keep=bm.verts.layers.float.new('cut'); uv=bm.verts.layers.float_vector.new('bib')
    for v in bm.verts:
        v[keep]=val[v.index]; fr=v.co.y<yc; v[uv]=((v.co.x if fr else -v.co.x)/.21+.5,(v.co.z-zb)/.165+.5,1)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if all(val[v.index]<-.035 for v in f.verts)],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    for _ in range(3): bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.4,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.normal_update()
    for v in bm.verts: v.co+=v.normal*off
    bm.to_mesh(o.data); bm.free()
    m=simple(name,rgb,rough,.3); t=m.node_tree; N,L=t.nodes,t.links; b=N['Principled BSDF']; at=N.new('ShaderNodeAttribute'); at.attribute_name='cut'
    def math_(op,a,b_): x=N.new('ShaderNodeMath'); x.operation=op; L.new(a,x.inputs[0]); x.inputs[1].default_value=b_; return x.outputs[0]
    def mixc(f,a,b_):
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(f,x.inputs[0])
        for s_,v in ((6,a),(7,b_)): (L.new(v,x.inputs[s_]) if hasattr(v,'links') else setattr(x.inputs[s_],'default_value',(*v,1)))
        return x.outputs[2]
    L.new(math_('GREATER_THAN',at.outputs['Fac'],0),b.inputs['Alpha']); m.surface_render_method='DITHERED'; col=mixc(math_('GREATER_THAN',at.outputs['Fac'],.012),trim,rgb)
    if bib:
        u=N.new('ShaderNodeAttribute'); u.attribute_name='bib'; i=N.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(bib); i.extension='CLIP'; L.new(u.outputs['Vector'],i.inputs[0]); col=mixc(i.outputs['Alpha'],col,i.outputs['Color'])
    L.new(col,b.inputs['Base Color'])
    w=N.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=14; bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.25; bu.inputs['Distance'].default_value=.01; L.new(w.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal'])
    o.data.materials.clear(); o.data.materials.append(m)
    for f in o.data.polygons: f.material_index=0; f.use_smooth=True
    s=o.modifiers.new('sub','SUBSURF'); s.levels=0; s.render_levels=1
    return o

skel={}
for ci,(name,(race,skin,hair,brow,eyes,kit,trimc,shoe,mus,wei,hei,age)) in enumerate(CAST.items()):
    before=set(bpy.data.objects)
    d=TargetService.get_default_macro_info_dict(); d.update(gender=1.,age=age,muscle=mus,weight=wei,height=hei,proportions=.85,race=race)
    body=HumanService.create_human(macro_detail_dict=d); body.name=name+'_body'
    rig=HumanService.add_builtin_rig(body,'default'); rig.name=name
    def add(kind,item,typ,sub=0,f=None):
        p=f'{MH}{kind}/{item}/{f or item}.mhclo'; o=HumanService.add_mhclo_asset(p,body,asset_type=typ,subdiv_levels=sub); o.name=f'{name}_{typ.lower()}'; return o
    ey=add('eyes','high-poly','Eyes'); ey.data.materials.clear(); ey.data.materials.append(tex_mat(name+'_eye',f'{MH}eyes/materials/{eyes}_eye.png',.08,alpha=True))
    if hair: h=add('hair',hair,'Hair'); h.data.materials.clear(); h.data.materials.append(tex_mat(name+'_hair',glob.glob(f'{MH}hair/{hair}/*diffuse*.png')[0],.55,alpha=True,tint={'teal':(.25,.2,.18),'hero':(.75,.6,.45)}.get(name)))
    if brow: h=add('eyebrows',brow,'Eyebrows'); h.data.materials.clear(); h.data.materials.append(tex_mat(name+'_brow',f'{MH}eyebrows/{brow}/{brow}.png',.7,alpha=True))
    h=add('eyelashes','eyelashes01','Eyelashes')
    sh=add('clothes',shoe,'Clothes',1)
    # bake shape keys, drop helper geometry
    bpy.context.view_layer.objects.active=body
    for o in bpy.context.selected_objects: o.select_set(False)
    body.select_set(True)
    if body.data.shape_keys: bpy.ops.object.shape_key_remove(all=True,apply_mix=True)
    g=body.vertex_groups['body'].index if 'body' in body.vertex_groups else None
    bm=bmesh.new(); bm.from_mesh(body.data); dl=bm.verts.layers.deform.active
    if g is not None: bmesh.ops.delete(bm,geom=[v for v in bm.verts if g not in v[dl]],context='VERTS')
    bm.to_mesh(body.data); bm.free()
    for m in [m for m in body.modifiers if m.type=='MASK']: body.modifiers.remove(m)
    J={b.name:(list(b.head_local),list(b.tail_local)) for b in rig.data.bones}
    zc=J['clavicle.L'][0][2]; zh=J['upperleg01.L'][0][2]; zk=J['lowerleg01.L'][0][2]; za=J['foot.L'][0][2]; sx=abs(J['upperarm01.L'][0][0]); neck=J['neck01'][0]
    yc=neck[1]
    st=lambda x,a,b:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
    def singlet(p):
        zs=zc-.085+.065*st(p.y,yc-.03,yc+.05); nk=math.hypot(p.x,max(0,zs-p.z))-.082                  # neck: deep in front, high at the back
        ah=math.hypot(abs(p.x)-(sx+.05),max(0,zc-.085-p.z))-.105                                        # arm hole
        return min(p.z-(zh-.02),zc+.11-p.z,nk,ah,.05)
    def shorts(p): return min(zh+.10-p.z,p.z-(zk+.17),.05)
    garment(body,name+'_singlet',singlet,.004,kit,trimc,bib=f'{HERE}/assets/tex/bib_{name}.png',zb=zc-.262,yc=yc); garment(body,name+'_shortsm',shorts,.007,tuple(c*.55 for c in kit),trimc,.55)
    if name=='hero': garment(body,name+'_brace',lambda p:min(p.x*9,p.z-(zk-.075),zk+.085-p.z),.004,(.62,.5,.36),(.4,.32,.24),.85)
    # skin under shoes is hidden
    bm=bmesh.new(); bm.from_mesh(body.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<za-.005],context='VERTS'); bm.to_mesh(body.data); bm.free()
    p=f'{MH}skins/{skin}/'; png=[f for f in os.listdir(p) if f.endswith('.png')][0]
    body.data.materials.clear(); body.data.materials.append(tex_mat(name+'_skin',p+png,.5 if race is A else .45,.12)); 
    for f in body.data.polygons: f.material_index=0; f.use_smooth=True
    s=body.modifiers.new('sub','SUBSURF'); s.levels=0; s.render_levels=1
    new=[o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type=='MESH':
            a=[m for m in o.modifiers if m.type=='ARMATURE']
            for m in a: m.use_deform_preserve_volume=True
            for f in o.data.polygons: f.use_smooth=True
    col=bpy.data.collections.new('ath_'+name); bpy.context.scene.collection.children.link(col)
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    for b in rig.pose.bones: b.rotation_mode='QUATERNION'
    skel[name]=dict(bones=J,parent={b.name:b.parent.name if b.parent else None for b in rig.data.bones},height=max(v.co.z for v in body.data.vertices))
    print('BUILT',name,'height %.3f'%skel[name]['height'],[o.name for o in new],flush=True)
json.dump(skel,open(HERE+'/assets/skeleton.json','w'))
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=HERE+'/assets/athletes.blend')
# the same skin and weights for skin.py, which works without Blender
Z={}
for name in CAST:
    rig=bpy.data.objects[name]; me=bpy.data.objects[name+'_body']; bn=[x.name for x in rig.data.bones]; gi={g.index:bn.index(g.name) for g in me.vertex_groups if g.name in bn}; me=me.data
    I,J,W=zip(*[(v.index,gi[g.group],g.weight) for v in me.vertices for g in v.groups if g.group in gi])
    Z.update({name+'_'+k:v for k,v in dict(V=np.array([v.co for v in me.vertices],np.float32),T=np.array([(p.vertices[0],p.vertices[i],p.vertices[i+1]) for p in me.polygons for i in range(1,len(p.vertices)-1)]),I=I,J=J,W=np.float32(W),bones=bn,head=np.array([x.head_local for x in rig.data.bones]),par=np.array([bn.index(x.parent.name) if x.parent else -1 for x in rig.data.bones])).items()})
np.savez_compressed(HERE+'/assets/skin.npz',**Z)
# look at them
sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE'; sc.view_settings.view_transform='AgX'; sc.render.resolution_x,sc.render.resolution_y=1600,1000
for i,n in enumerate(CAST): bpy.data.objects[n].location.x=(i-2)*1.15
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.3,.35,.45,1)
for loc,e in (((3,-5,5),500),((-5,-3,3),200),((0,5,4),400)):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=2; o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=(Vector((0,0,1))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
def shot(f,loc,tgt,lens): cam.location=loc; cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens; sc.render.filepath=f; bpy.ops.render.render(write_still=True)
out=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else HERE
shot(out+'/cast.png',(0,-7,1.1),(0,0,.95),42); shot(out+'/back.png',(-1,4,1.5),(-1.6,0,1.2),35)
