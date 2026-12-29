import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'.'); import film,bpy
n=sys.argv[1]; f=film.SCENES[n][1](); film.quality(960,402,5); r=bpy.context.scene.render
for x in map(int,sys.argv[3].split(',')): f((x-1)/24); r.filepath=f'{sys.argv[2]}_{x:04d}.jpg'; bpy.ops.render.render(write_still=True)
