p='/tmp/decathlon/film.py'; s=open(p).read()
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
# ---- pole vault: the front post must not hide him; more room between body and pole while he turns
r("S.shoot((mixf(X-6.2,X-1.6+.6*sm(q,0,2),sm(q,-.2,.5))","S.shoot((mixf(X-6.2,X-2.2+4.6*sm(q,.55,1.65),sm(q,-.2,.5))")
r("(1.12,(-.56,SIDE,4.33)),(1.32,(-.24,SIDE,4.88)),(R,(.03,SIDE,5.29))","(1.12,(-.56,.25,4.33)),(1.32,(-.24,.28,4.88)),(R,(.03,.25,5.29))")
# ---- shared: a foot that stands on its ball at a fixed spot of the world
if 'def stand(d,i' not in s: r('def cspline(','''def stand(d,i,bx,by,hd,p=0,lift=0):
    "foot i with its ball at (bx,by), pointing to heading hd (degrees), heel lifted p degrees, whole foot lift metres above the ground; the knee points between foot and hips"
    a=rad(p); c=.13*math.cos(a)-.056*math.sin(a); h=rad(hd); an=V3((bx-c*math.cos(h),by-c*math.sin(h),.017+.018*sm(p,15,55)+.13*math.sin(a)+.056*math.cos(a)+lift)); hip=d['P']+d['Rp']@V3((0,.09*(1-2*i),-.04)); v=an-hip
    if v.length>.893: an=hip+v*(.893/v.length)
    fw=(V3((math.cos(h),math.sin(h),0))+d['Rp']@V3((1,0,0))*1.2); u=(an-hip).normalized(); fw=fw-u*fw.dot(u); d['ankle'][i]=an; d['knee'][i]=(hip+an)/2+fw.normalized()*.8+d['Rp']@V3((0,.03*(1-2*i),0)); d['pitch'][i]=p; fy=[*d['fyaw']]; fy[i]=h; d['fyaw']=fy
def track(K):
    "K = [(time, (values...)), ...] -> function of time, never overshoots"
    T=[k[0] for k in K]; Y=[k[1] for k in K]; return lambda q:act.pchip(T,Y,q)
def cspline(''')
# ---- shot put
r("aL=(.60,.11,.13),pL=22)),","aL=(.62,.10,.15),pL=22,sL=(92,8,14))),")
r("aL=(.65,.14,.09),pL=2)),","aL=G(.76,.08,315,8),pL=8,sL=(98,10,24))),")
r("(1.09,dict(P=(.05,0,.73),yaw=234,twist=-38,pel=(22,0),chest=(46,0),aL=G(.76,.08,315),pL=0,aR=G(-.16,-.04,240,26),pR=26,sL=(74,8,20)))","(1.09,dict(P=(.05,0,.73),yaw=236,twist=-40,pel=(22,0),chest=(46,0),aL=G(.76,.08,315),pL=0,aR=G(-.16,-.04,240,26),pR=26,sL=(100,12,40)))")
r("(1.17,dict(P=(.18,0,.82),yaw=288,twist=-46,pel=(6,0),chest=(16,0),head=(0,0),aR=G(-.14,-.04,285,40),pR=40,sL=(50,14,62)))","(1.17,dict(P=(.175,0,.81),yaw=279,twist=-50,pel=(10,3),chest=(28,4),head=(0,0),aR=G(-.14,-.04,285,40),pR=40,sL=(98,20,66)))")
r("(1.25,dict(P=(.33,0,.93),yaw=346,twist=-26,pel=(-3,0),chest=(-13,0),head=(-26,0),aR=G(-.11,-.04,325,52),pR=52,sL=(0,70,48)))","(1.25,dict(P=(.315,0,.90),yaw=326,twist=-37,pel=(0,4),chest=(-2,10),head=(-20,0),aR=G(-.11,-.04,325,52),pR=52,sL=(70,56,62)))")
r("(1.34,dict(P=(.46,0,.985),yaw=369,twist=0,pel=(2,0),chest=(3,0)","(1.34,dict(P=(.46,0,.985),yaw=373,twist=2,pel=(2,0),chest=(2,-7)")
r("sL=(-18,104,24))),\n     (1.52","sL=(-10,106,34))),\n     (1.52")
r("(1.85,dict(P=(.60,0,.85),yaw=424,pel=(16,0),chest=(34,0),head=(-14,-44),aR=G(.74,-.06,394),pR=0,aL=(-.10,.36,.52),pL=64,sL=(-10,40,58)))","(1.85,dict(P=(.60,0,.94),yaw=418,pel=(34,0),chest=(50,0),head=(-10,-40),aR=G(.74,-.06,394),pR=0,aL=(-.20,.44,.66),pL=80,sL=(-10,30,62)))")
r("(2.2,dict(P=(.59,0,.87),chest=(22,0),aL=(.0,.32,.36),pL=50))","(2.2,dict(P=(.59,0,.91),pel=(20,0),chest=(28,0),aL=(-.06,.36,.46),pL=60))")
r("rel=lambda dd:shoulder(dd,1)+V3((math.cos(rad(40)),0,math.sin(rad(40))))*.55; p=neck(d); w=max(0,min(1,(q-1.205)/(TR-1.205)))**2","rel=lambda dd:shoulder(dd,1)+V3((math.cos(rad(40)),0,math.sin(rad(40))))*.70; p=neck(d); w=max(0,min(1,(q-1.10)/(TR-1.10)))**2.7")
r("wr=rel(d)-V3((-.36,.42,.83)).normalized()*.13-D4.normalized()*.06","wr=rel(d)-V3((-.36,.42,.83)).normalized()*.13-D4.normalized()*.06+V3((.02,0,.02))")
# ---- discus: one and a half turns with feet that stand on the ground
a=s.index("    # one and a half turns: the hips travel across the ring"); b=s.index("    fin=Act([(0,dict(head=(-8,0)")
s=s[:a]+'''    # one and a half turns, right-handed, turning to the LEFT. Heading 180 = back to the field, 360 = first look at the field, 540 = back to the field again in the middle of the ring, 720 = release
    # both feet down -> right foot leaves 1.55 -> left leaves 2.02 -> short flight -> right lands in the middle 2.10 -> left lands at the front rim 2.30 -> release 2.52 -> the feet change places
    TR=2.52
    sp=Act([(0,dict(P=(-.93,.0,.82),yaw=180,twist=0,pel=(8,0),chest=(12,0),head=(6,0),sL=(80,14,58),sR=(-40,6,40))),(.85,dict(P=(-.93,.11,.79),yaw=160,twist=-60,pel=(8,0),chest=(14,0),sL=(88,12,40),sR=(-84,4,52))),(1.15,dict(P=(-.98,-.18,.75),yaw=186,twist=-42,pel=(9,0),chest=(14,0),sL=(86,8,70),sR=(-82,4,58))),
            (1.40,dict(P=(-.99,-.31,.735),yaw=240,twist=-36)),(1.55,dict(P=(-.95,-.34,.735),yaw=275,twist=-34,pel=(10,0),chest=(16,0))),(1.72,dict(P=(-.83,-.34,.75),yaw=318,twist=-34)),(1.90,dict(P=(-.57,-.28,.80),yaw=364,twist=-34,pel=(12,0),chest=(18,0),sL=(80,10,66))),(2.02,dict(P=(-.34,-.17,.845),yaw=405,twist=-42)),(2.10,dict(P=(-.19,-.09,.82),yaw=440,twist=-50,pel=(14,0),chest=(28,0),sL=(74,20,60),sR=(-80,3,56))),
            (2.20,dict(P=(-.01,-.02,.775),yaw=502,twist=-58,pel=(16,0),chest=(33,0),sL=(80,10,62))),(2.30,dict(P=(.15,.03,.775),yaw=566,twist=-60,pel=(15,0),chest=(32,0),sL=(88,8,72),sR=(-84,3,62))),(2.42,dict(P=(.33,.07,.87),yaw=652,twist=-44,pel=(4,0),chest=(6,6),head=(-6,0),sL=(60,60,62),sR=(-86,3,78))),
            (TR,dict(P=(.46,.10,.985),yaw=708,twist=8,pel=(-3,0),chest=(-5,-9),head=(-10,0),sL=(24,104,46),sR=(92,3,80))),(2.60,dict(P=(.52,.09,.99),yaw=738,twist=32,chest=(2,-6),sL=(4,100,40),sR=(110,14,50))),(2.76,dict(P=(.60,.04,.90),yaw=775,twist=34,pel=(10,0),chest=(20,0),head=(4,0),sL=(-6,70,50),sR=(92,44,26))),(3.05,dict(P=(.63,-.02,.87),yaw=822,twist=20,pel=(16,0),chest=(28,0),sL=(0,50,58),sR=(50,50,34))),(3.6,dict(P=(.60,-.03,.89),yaw=842,twist=8,pel=(8,0),chest=(14,0),sL=(16,40,40),sR=(26,40,34))),(3.95,dict(P=(.58,-.03,.90),yaw=836,chest=(8,0)))],at=(X,FY))
    # feet: ball x, ball y, heading, heel lift, height
    FL=track([(0,(-1.03,-.36,196,0,0)),(1.0,(-1.03,-.36,196,0,0)),(1.12,(-1.03,-.36,204,10,0)),(1.55,(-1.03,-.36,288,22,0)),(1.80,(-1.03,-.36,342,34,0)),(2.02,(-1.03,-.36,384,60,0)),(2.09,(-.70,-.24,420,78,.16)),(2.17,(-.08,.08,478,60,.20)),(2.25,(.62,.24,560,24,.09)),(2.30,(.90,.22,606,8,0)),(2.34,(.90,.22,620,0,0)),(TR,(.90,.22,690,4,0)),(2.62,(.90,.22,712,46,0)),(2.72,(.62,.26,745,70,.20)),(2.90,(.16,.36,800,74,.42)),(3.15,(-.02,.32,835,70,.34)),(3.6,(.16,.34,850,30,.03)),(3.7,(.16,.34,850,26,0)),(3.95,(.16,.34,850,24,0))])
    FR=track([(0,(-1.03,.36,164,0,0)),(1.12,(-1.03,.36,164,0,0)),(1.30,(-1.03,.36,172,16,0)),(1.55,(-1.03,.36,206,58,0)),(1.66,(-1.42,.22,246,60,.18)),(1.77,(-1.62,-.36,288,50,.32)),(1.87,(-1.30,-.92,328,42,.38)),(1.96,(-.74,-.90,368,40,.33)),(2.04,(-.28,-.42,412,40,.16)),(2.10,(-.05,-.03,452,30,0)),(2.30,(-.05,-.03,560,42,0)),(2.42,(-.04,-.03,634,54,0)),(TR,(-.01,-.03,686,66,0)),(2.58,(.10,-.06,712,72,.06)),(2.68,(.52,-.16,742,46,.14)),(2.76,(.86,-.14,764,12,0)),(3.05,(.86,-.14,800,0,0)),(3.95,(.86,-.14,806,0,0))])
    def throw(q):
        d=sp.pose(q); stand(d,0,*[a+b for a,b in zip(FL(q),(X,FY,0,0,0))]); stand(d,1,*[a+b for a,b in zip(FR(q),(X,FY,0,0,0))]); return d
'''+s[b:]
r("q=(t-4)*.78; d=sp.pose(q); O.show(far)","q=(t-4)*.78; d=throw(q); O.show(far)")
r("e=sp.pose(min(q,TR)); disc.rotation","e=throw(min(q,TR)); disc.rotation"); r("e=a(sp.pose(TR)); disc.location","e=a(throw(TR)); disc.location")
# ---- javelin: cross-steps, planted feet, braced left leg
a=s.index("; ap=run(X-11.6,.1,6.6,1.8,.55,5,FY)\n    th=Act("); b=s.index("    ro=Act([(0,dict(P=(0,0,.86),pel=(12,0),chest=(22,0)",a)
s=s[:a]+'''
    # q = real seconds, 0 = release. (lands, leaves, ball x, ball y, heading) of every step; he runs sideways: chest to the right, javelin far back, the right leg crosses in front
    EL=[(-2.36,-2.20,-16.6,.05,-28),(-1.91,-1.75,-13.7,.05,-28),(-1.47,-1.31,-10.85,.05,-28),(-1.02,-.86,-8.0,.05,-28),(-.57,-.42,-5.12,.05,-26),(-.115,.30,-1.88,.12,-8),(.75,.9,-1.7,.16,20)]
    ER=[(-2.14,-1.98,-15.2,-.05,-52),(-1.69,-1.53,-12.3,-.05,-52),(-1.25,-1.09,-9.45,-.05,-52),(-.80,-.64,-6.6,-.05,-52),(-.29,.03,-3.32,-.06,-46),(.27,.9,-.92,-.10,4)]
    PX=cspline([-2.36,-2.14,-1.91,-1.69,-1.47,-1.25,-1.02,-.80,-.57,-.29,-.115,0,.12,.27,.42,.60],[-17.02,-15.60,-14.12,-12.70,-11.27,-9.86,-8.42,-7.0,-5.50,-3.56,-2.57,-2.17,-1.84,-1.50,-1.29,-1.22],6.4,0); PZ=track([(-2.36,(.87,)),(-1.13,(.87,)),(-.95,(.89,)),(-.80,(.86,)),(-.68,(.87,)),(-.57,(.85,)),(-.49,(.86,)),(-.38,(.93,)),(-.29,(.875,)),(-.20,(.82,)),(-.115,(.80,)),(0,(.945,)),(.10,(.955,)),(.27,(.87,)),(.42,(.83,)),(.6,(.85,))])
    lb=lambda T,h:(-T*math.cos(rad(h)),T*math.sin(-rad(h)))                      # trunk leaning T degrees back against the run, for a body that faces heading h
    bd=Act([(-2.36,dict(P=(0,0,0),yaw=-42,twist=-24,pel=lb(6,-42),chest=lb(9,-66),head=(-4,44))),(-.80,dict(twist=-26,pel=lb(6,-42),chest=lb(10,-68))),(-.57,dict(yaw=-46,twist=-26,pel=lb(8,-46),chest=lb(13,-72))),(-.29,dict(yaw=-42,twist=-32,pel=lb(13,-42),chest=lb(20,-74))),(-.18,dict(yaw=-26,twist=-42,pel=lb(14,-26),chest=lb(24,-68))),(-.115,dict(yaw=-8,twist=-46,pel=lb(13,-8),chest=lb(25,-54),head=(-6,30))),(-.05,dict(yaw=8,twist=-22,pel=lb(8,8),chest=lb(16,-14),head=(-6,8))),(0,dict(yaw=14,twist=8,pel=lb(-2,14),chest=(3,-14),head=(-6,-10))),(.10,dict(yaw=20,twist=22,pel=(18,0),chest=(34,-8),head=(8,-16))),(.27,dict(yaw=26,twist=20,pel=(26,0),chest=(48,0),head=(16,-20))),(.45,dict(yaw=22,twist=14,pel=(20,0),chest=(38,0)))],at=(X,FY)); TR=0.
    def leg(ev,q,h,side):
        "ball x, ball y, heading, heel lift, height of one foot"
        for n,e in enumerate(ev):
            if e[0]<=q<=e[1]: u=(q-e[0])/(e[1]-e[0]); return e[2],e[3],e[4],52*sm(u,.45,1),0
            if n and ev[n-1][1]<q<e[0]:
                o=ev[n-1]; u=(q-o[1])/(e[0]-o[1]); v=u*u*(3-2*u)*.7+u*.3; return mixf(o[2],e[2],v),mixf(o[3],e[3],v)+side*math.sin(math.pi*u),mixf(o[4],e[4],v),mixf(52,0,sm(u,.45,1))+26*math.sin(math.pi*min(1,u*1.5))*(u<.667),h*math.sin(math.pi*u)**1.2
        return ev[-1][2],ev[-1][3],ev[-1][4],0,0
    AR_=track([(0,(-.555,-.10,.03)),(.35,(-.42,-.20,.20)),(.62,(-.16,-.20,.44)),(1,(.27,-.05,.52))]); AF=track([(0,(.27,-.05,.52)),(.05,(.50,.02,.26)),(.12,(.46,.16,-.16)),(.24,(.26,.26,-.40)),(.45,(.20,.20,-.48))]); AL_=track([(-2.4,(.46,-.26,-.02)),(-.29,(.50,-.22,.06)),(-.17,(.52,-.02,.10)),(-.10,(.40,.26,.06)),(-.04,(.08,.34,-.14)),(.02,(-.02,.22,-.26)),(.15,(-.20,.26,-.26)),(.45,(-.10,.30,-.36))])
    def throw(q):
        d=bd.pose(q); d=turn(d,(0,0,0),0,(float(PX(q)),0,float(PZ(q)[0]))); l=leg(EL,q,.20,.10); rr=leg(ER,q,.26,-.16)
        if -.115<=q<=.30: l=(EL[5][2],EL[5][3],EL[5][4],mixf(-16,0,sm(q,-.115,-.085))+48*sm(q,.12,.30),.05*(1-sm(q,-.115,-.085)))
        if -.29<=q<=.03: rr=(ER[4][2]+.46*sm(q,-.13,.05),ER[4][3],mixf(-46,-4,sm(q,-.24,-.04)),mixf(0,74,sm(q,-.25,-.06)),0)
        elif .03<q<.27: u=(q-.03)/.24; rr=(mixf(ER[4][2]+.44,ER[5][2],u*u*(3-2*u)),-.08-.08*math.sin(math.pi*u),mixf(-4,4,u),mixf(74,8,sm(u,.45,1))+24*math.sin(math.pi*min(1,u*1.6)),.46*math.sin(math.pi*u)**.9)
        stand(d,0,X+l[0],FY+l[1],*l[2:]); stand(d,1,X+rr[0],FY+rr[1],*rr[2:]); w=min(1,max(0,(q+.115)/.115))**2.0; hold(d,1,shoulder(d,1)+V3(AR_(w) if q<=0 else AF(q)),.9,.1 if q<.02 else .5); hold(d,0,shoulder(d,0)+V3(AL_(q)),.8,.7); return d
'''+s[b:]
r("at=(X-.8,FY),face=-50); v0=V3((24,0,15.5))","at=(X-1.2,FY),face=-50); v0=V3((24,0,15.5))")
r("a,b=sm(q,.33,TR+.01),sm(q,TR,TR+.09)","a,b=sm(q,-.08,TR+.005),sm(q,TR,TR+.09)")
a=s.index("            u=t-2; T1=1.45; d=None\n"); b=s.index("            H.show(d,mood={'pain':.5*sm(q,0,.2),'shout':sm(q,.25,.42)}); x=d['P'].x",a)
s=s[:a]+'''            u=t-2; T1=1.45; q=-.41-(T1-u) if u<T1 else -.41+(u-T1)/1.9; d=throw(q); w=sm(q,-.12,0); hshape(d,0,blade=.7*(1-w),fist=.8*w); f_,n_=whip(q); r2=sm(q,TR-.005,TR+.04); hshape(d,1,jav=1-r2,flick=r2*(1-sm(q,.22,.40))); d['grip']={1:(tuple(f_),tuple(n_),1-sm(q,TR+.14,TR+.34))}
            if q<TR: aimj(d['wrist'][1]+f_*.092+n_*.031,D)
            else: e2=throw(TR); f2,n2=whip(TR); aimj(e2['wrist'][1]+f2*.092+n2*.031+v0*q-V3((0,0,4.905*q*q)),D)
'''+s[b:]
r("H.show(d,mood={'pain':.5*sm(q,0,.2),'shout':sm(q,.25,.42)}); x=d['P'].x","H.show(d,mood={'pain':.5*sm(q,-.4,-.2),'shout':sm(q,-.12,.02)}); x=d['P'].x")
r("S.shoot((X+1.5-.1*u,FY-3.3,.75),(X-.8,FY,1.42),50,h,2.8)","S.shoot((X+1.1-.1*u,FY-3.3,.75),(X-1.2,FY,1.42),50,h,2.8)")
open(p,'w').write(s)
