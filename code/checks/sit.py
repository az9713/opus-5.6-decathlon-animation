import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'.'); import film,bpy
f=film.SCENES['s08'][1](); film.quality(960,402,16); sc=bpy.context.scene; r=sc.render; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.3,.72,0,.68; r.resolution_percentage=150
for x in (40,): f((x-1)/24); r.filepath=sys.argv[1]; bpy.ops.render.render(write_still=True)
