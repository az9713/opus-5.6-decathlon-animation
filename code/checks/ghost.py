import sys; sys.dont_write_bytecode=True; A=sys.argv[1:]; sys.path.insert(0,'.'); sys.argv=['x']
import film,bpy,os,time
class D:
    def show(a,*k,**q): pass
film.rival=lambda i,**k:D()
O='/tmp/decathlon_work/ghost'; os.makedirs(O,exist_ok=True)
f=film.SCENES['s10'][1](); film.quality(960,402,9); sc=bpy.context.scene; sc.cycles.max_bounces=2; sc.cycles.adaptive_threshold=.06; pass
for m in bpy.data.materials:
    if m.name.startswith(('floodlight','strip','far')): m.cycles.emission_sampling='NONE'
fr=[int(x) for x in A[0].split(',')] if ',' in A[0] else range(*[int(x) for x in A[0].split(':')])
for i in fr:
    p=f'{O}/g_{i:04d}.jpg'
    if os.path.exists(p) and len(A)<2: continue
    t=time.time(); film.human_now('s10',i-1); f((i-1)/24); sc.cycles.seed=i; sc.render.filepath=p; bpy.ops.render.render(write_still=True); print('G',i,round(time.time()-t,1),flush=True)
