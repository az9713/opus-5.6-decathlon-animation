import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'.'); import film,bpy
f=film.SCENES['s02'][1](); film.quality(960,402,9); r=bpy.context.scene.render
for x in (178,188,197): f((x-1)/24); r.filepath=sys.argv[1]+f'{x}.jpg'; bpy.ops.render.render(write_still=True)
