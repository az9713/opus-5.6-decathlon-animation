# which turn of the chest brings the lower hand onto the pole
src=open('/tmp/decathlon_work/nine/w_measure.py').read().split("print('fr")[0]; exec(src)
import math; from mathutils import Matrix; V=f.vault; g_=dict(zip(V.__code__.co_freevars,V.__closure__)); J=g_['jump'].cell_contents
for q in [-.42,-.36,-.3,-.24,-.18,-.12,-.03,0,.03,.08,.12,.2,.4,.45,.5,.55,.6,.65,.7,.75,.8]:
    R=[]
    for a in range(-40,41,10):
        for r in (-16,-8,0,8,16):
            for p in (-10,0,10):
                def jj(q_): d=dict(J(q_)); d['Rc']=d['Rc']@Matrix.Rotation(math.radians(a),3,'Z')@Matrix.Rotation(math.radians(r),3,'X')@Matrix.Rotation(math.radians(p),3,'Y'); return d
                g_['jump'].cell_contents=jj; V.err=V.err0=0; V(q); R.append((round(100*(V.err+V.err0),1),a,r,p))
    g_['jump'].cell_contents=J; V.err=V.err0=0; V(q); R.sort(key=lambda z:(max(0,z[0]-.5)*6+abs(z[1])*.3+abs(z[2])*.4+abs(z[3])*.4)); print('T %.2f now %.1f %.1f best'%(q,V.err*100,V.err0*100),R[:3])
