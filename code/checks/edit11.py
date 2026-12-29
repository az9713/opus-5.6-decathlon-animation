N='/tmp/decathlon_work/'
s=open(N+'work/mocap.py').read()
s+='''
class Hurdle:
    "mean of 17 recorded clearances, by phase: -1 the trailing foot leaves, 0 hips highest, 1 the lead foot lands"
    def __init__(s): Clip('jav'); s.C={k[4:]:v for k,v in _Z.items() if k.startswith('hur.')}; s.P=s.C['PH']
    def at(s,p):
        u=max(0,min(len(s.P)-1.001,(p-s.P[0])/(s.P[1]-s.P[0]))); j=int(u); w=u-j; o={}
        for k,v in s.C.items():
            if k=='PH': continue
            m=v[j]*(1-w)+v[j+1]*w
            if k[0]=='R': U,_,V=np.linalg.svd(m); o[k]=Matrix((U@V).tolist())
            else: o[k]=Vector(m).normalized()
        return o
'''
open(N+'work/mocap.py','w').write(s)
s=open(N+'work/film.py').read()
a="e=turn(s.AIR.pose(dx),(0,0,0),0,(x,s.y,0)); m=mix(d,e,w);"; assert s.count(a)==1
s=s.replace(a,"e=turn(s.AIR.pose(dx),(0,0,0),0,(x,s.y,0)); o=s.real_air(e,dx); m=mix(d,e,w);")
a="an=hp+(d['ankle'][i]-hq).lerp(V3(A(dx)),wl); r=an-hp"; assert s.count(a)==1
s=s.replace(a,"th,sh_=o['th'+'LR'[i]],o['sh'+'LR'[i]]; an=hp+(d['ankle'][i]-hq).lerp(th*THIGH+sh_*SHIN,wl); r=an-hp")
a="            if i: kn=kn.lerp(hp+V3(s.RK(dx))*1.25,sm(dx,-1.5,-1.0)*(1-sm(dx,1.3,2.4)))\n"; assert s.count(a)==1
s=s.replace(a,"            kr=th*THIGH-r*(r.dot(th*THIGH)/r.length_squared); kr=kr+fw.normalized()*max(0,.05-kr.length); kn=kn.lerp(hp+r/2+kr.normalized()*.8,wl)\n")
a="out=V3((.25,-1,.15)) if i else V3((-sh.z,0,sh.x))+sh*.12"; assert s.count(a)==1
s=s.replace(a,"out=o['to'+'LR'[i]]")
a="    def near(s,x): return min((x-h for h in s.HX),key=abs)\n"; assert s.count(a)==1
s=s.replace(a,a+'''    REAL=None
    def real_air(s,e,dx):
        "trunk, head, arms and legs of a real clearance (3D recordings); the way of the hips stays ours"
        import mocap
        if Hurdler.REAL is None: Hurdler.REAL=mocap.Hurdle()
        o=s.REAL.at(float(np.interp(dx,(-3.2,-1.75,-.14,1.47,2.9),(-1.9,-1,0,1,1.9)))); e['Rp'],e['Rc'],e['Rh']=o['Rp'],o['Rc'],o['Rh']; e['meas']=[1,1]
        for i,k in enumerate('LR'): sh=shoulder(e,i); el=sh+o['ua'+k]*act.UPARM; wr=el+o['fa'+k]*act.FOREARM; e['wrist'][i]=wr; m=(sh+wr)/2; e['elbow'][i]=m+(el-m).normalized()*.6
        return o
''')
open(N+'work/film.py','w').write(s)
