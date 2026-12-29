import sys; sys.path.insert(0,'.'); sys.argv=['x']
import film,bpy,numpy as np; from mathutils import Vector as V
from act import *
H=film.hero(); d=film.Act([(0,{})],at=(0,0)).pose(0); H.show(d); sc=bpy.context.scene
import math
film.quality(700,420,16); c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); sc.camera=o; c.lens=60
l=bpy.data.lights.new('l','AREA'); l.energy=60; l.size=1; lo=bpy.data.objects.new('l',l); sc.collection.objects.link(lo); lo.location=(1.5,-1,1.6); lo.rotation_euler=(V((0,0,0))-lo.location).to_track_quat('-Z','Y').to_euler()
w=sc.world or bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.3,.32,.35,1)
for i,p in enumerate(((.9,-.55,.35),(.2,-1.0,.25))):
    o.location=p; o.rotation_euler=(V((.08,0,.05))-o.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'/tmp/decathlon_work/look/foot{i}.png'; bpy.ops.render.render(write_still=True)
