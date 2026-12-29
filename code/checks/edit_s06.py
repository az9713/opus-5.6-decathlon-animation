p='/tmp/decathlon/rig.py'; s=open(p).read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("            s.pb['foot.'+q].matrix=Matrix.Translation(d['ankle'][i])@Matrix.Rotation(d.get('fyaw',(0,0))[i],4,'Z')@Matrix.Rotation(rad(d['pitch'][i]),4,'Y')@s.rest['foot.'+q].to_3x3().to_4x4()",
"""            Q=Matrix.Rotation(d.get('fyaw',(0,0))[i],3,'Z')@Matrix.Rotation(rad(d['pitch'][i]),3,'Y'); fo=(d.get('foot') or (None,None))[i]
            if fo:                                             # free foot in the air: where the toes point, where the instep looks, weight
                u=Vector(fo[1]).normalized(); f=Vector(fo[0]); f=(f-u*f.dot(u)).normalized(); Q=Q.to_quaternion().slerp(Matrix((f,u.cross(f),u)).transposed().to_quaternion(),fo[2]).to_matrix()
            s.pb['foot.'+q].matrix=Matrix.Translation(d['ankle'][i])@Q.to_4x4()@s.rest['foot.'+q].to_3x3().to_4x4()""")
open(p,'w').write(s)
p='/tmp/decathlon/film.py'; s=open(p).read()
a=s.index("    AIR=Act([(-1.9,dict(P=(0,0,1.0),air=1"); b=s.index("@scene(12)\ndef s06():")
s=s[:a]+'''    AIR=Act([(-2.3,dict(P=(0,0,.97),pel=(8,0),chest=(14,0),head=(2,0),sR=(60,60,12),sL=(-30,80,14))),(-1.9,dict(P=(0,0,.975),pel=(12,0),chest=(22,0),head=(2,0),sR=(90,50,8),sL=(-24,80,16))),(-1.6,dict(P=(0,0,1.0),pel=(17,0),chest=(32,0),sR=(112,34,4))),(-1.35,dict(P=(0,0,1.04),pel=(23,0),chest=(42,0),head=(6,0),sR=(126,20,3),sL=(-16,82,18))),
     (-1.0,dict(P=(0,0,1.10),pel=(30,0),chest=(53,0),sR=(134,10,2),sL=(-8,84,18))),(-.72,dict(P=(0,0,1.14),pel=(33,0),chest=(58,0),head=(8,0),sR=(132,10,3))),(-.25,dict(P=(0,0,1.18),pel=(33,0),chest=(58,0),sR=(120,16,8),sL=(0,86,18))),(.35,dict(P=(0,0,1.18),pel=(29,0),chest=(51,0),sR=(70,46,26),sL=(34,84,14))),(.90,dict(P=(0,0,1.12),pel=(21,0),chest=(38,0),head=(5,0),sR=(16,78,26),sL=(66,76,10))),(1.45,dict(P=(0,0,1.0),pel=(15,0),chest=(27,0),head=(3,0),sR=(-24,86,16),sL=(74,78,10))),(2.5,dict(pel=(9,0),chest=(14,0)))])
    # legs seen from the hip joint, by distance of the hips from the bar. Lead leg: up nearly straight, over the bar, straight down. Trail leg: stays low behind, then the knee comes round the side with the shin flat
    LA=track([(-2.4,(-.10,.0,-.62)),(-1.9,(.24,0,-.60)),(-1.6,(.46,0,-.40)),(-1.35,(.69,0,-.14)),(-1.0,(.845,0,.09)),(-.72,(.86,0,.10)),(-.25,(.855,0,-.07)),(.10,(.79,0,-.35)),(.50,(.58,0,-.64)),(.95,(.30,0,-.82)),(1.4,(.08,0,-.87))])
    RA=track([(-1.6,(-.56,0,-.66)),(-1.35,(-.69,-.03,-.50)),(-1.0,(-.72,-.10,-.31)),(-.72,(-.64,-.19,-.17)),(-.40,(-.52,-.28,-.05)),(-.05,(-.41,-.33,.05)),(.35,(-.25,-.34,.09)),(.62,(-.02,-.30,.06)),(.95,(.24,-.17,-.10)),(1.4,(.38,-.07,-.34)),(2.5,(.40,0,-.5))])
    RK=track([(-1.6,(-.17,-.02,-.41)),(-1.35,(-.27,-.10,-.35)),(-1.0,(-.28,-.24,-.26)),(-.72,(-.22,-.34,-.18)),(-.40,(-.11,-.42,-.08)),(-.05,(.02,-.45,.02)),(.35,(.20,-.39,.09)),(.62,(.33,-.28,.11)),(.95,(.42,-.13,.10)),(1.4,(.44,-.05,.05)),(2.5,(.36,0,-.2))])
    def near(s,x): return min((x-h for h in s.HX),key=abs)
    def shape(s,t):
        d=Runner.pose(s,t); x=d['P'].x; dx=s.near(x); w=sm(dx,-2.3,-1.35)*(1-sm(dx,1.3,2.5))
        if w<=0: return d
        e=turn(s.AIR.pose(dx),(0,0,0),0,(x,s.y,0)); m=mix(d,e,w); m['plant']=d['plant']; m['foot']=[None,None]
        for i,A,wl in ((0,s.LA,sm(dx,-2.4,-1.6)*(1-sm(dx,.75,1.38))),(1,s.RA,sm(dx,-1.6,-.95)*(1-sm(dx,1.4,2.5)))):
            hp=m['P']+m['Rp']@V3((0,.09*(1-2*i),-.04)); hq=d['P']+d['Rp']@V3((0,.09*(1-2*i),-.04)); p=d['pitch'][i]; pl=d['plant'][i]
            if pl is not None:
                a=d['ankle'][i].copy()
                while (a-hp).length>.89 and p<72: p+=1; a=V3((pl,a.y,.017+.018*sm(p,15,55)))+foot_off(p)      # up on the toes
                m['ankle'][i]=a; m['pitch'][i]=p; m['knee'][i]=d['knee'][i].copy(); continue
            an=hp+(d['ankle'][i]-hq).lerp(V3(A(dx)),wl); r=an-hp
            if r.length>.893: an=hp+r*(.893/r.length)
            fw=V3((-r.z,0,r.x)); kn=hp+r/2+fw.normalized()*.8+V3((0,.03*(1-2*i),0))
            if i: kn=kn.lerp(hp+V3(s.RK(dx))*1.25,sm(dx,-1.5,-1.0)*(1-sm(dx,1.3,2.4)))
            m['ankle'][i]=an; m['knee'][i]=kn; m['pitch'][i]=p; k=bend2(hp,an,kn,THIGH,SHIN); sh=(an-k).normalized(); out=V3((.25,-1,.15)) if i else V3((-sh.z,0,sh.x))+sh*.12
            m['foot'][i]=(tuple(out),tuple(-sh),sm(dx,-1.5,-.9)*(1-sm(dx,.7,1.3)) if i==0 else sm(dx,-1.3,-.7)*(1-sm(dx,.7,1.3)))
        return m
    def pose(s,t):
        for a,b,f in s.fl:
            if a<t<b: return f(t)
            t0=a-.111                                    # the push-off: from the running height smoothly onto the parabola, over the planted foot
            if t0<t<=a:
                if not hasattr(f,'c0'): f.c0=com(s.shape(t0)); f.v0=(f.c0-com(s.shape(t0-.004)))/.004
                q=(t-t0)/(a-t0); H=a-t0; c=f.c0*(2*q**3-3*q*q+1)+f.v0*H*(q**3-2*q*q+q)+f.a*(3*q*q-2*q**3)+f.v*H*(q**3-q*q); d=s.shape(t); m=com(d); return put(d,V3((m.x,m.y,c.z)),(0,1))
            if b<=t<b+.10:                               # the landing leg catches him
                if not hasattr(f,'c1'): f.c1=com(s.shape(b+.10)); f.v1=(com(s.shape(b+.104))-f.c1)/.004; f.b=com(s.shape(b))
                q=(t-b)/.10; H=.10; vz=f.v.z-9.81*(b-a); z=f.b.z*(2*q**3-3*q*q+1)+vz*H*(q**3-2*q*q+q)+f.c1.z*(3*q*q-2*q**3)+f.v1.z*H*(q**3-q*q); d=s.shape(t); m=com(d); return put(d,V3((m.x,m.y,z)),(1,0) if d['plant'][0] is not None else (0,0))
        return s.shape(t)
'''+s[b:]
s=s.replace("def stand(d,i,bx","BARS=[]\ndef stand(d,i,bx",1)
r("HX=[13.72+9.14*i for i in range(10)]; hs=","HX=[13.72+9.14*i for i in range(10)]; BARS[:]=HX; hs=")
open(p,'w').write(s)
