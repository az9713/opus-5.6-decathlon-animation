p='/tmp/decathlon/film.py'; s=open(p).read()
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
# long jump touch-up
r("(.60,dict(pel=(-4,0),chest=(14,0)","(.56,dict(pel=(-4,0),chest=(14,0)"); r("(.73,dict(pel=(2,0)","(.69,dict(pel=(2,0)")
r("B=Bits(1100,sm_,.011)","B=Bits(1900,sm_,.011)"); r("(xh+.18+.25*(1-math.exp(-max(0,e)/.08)),FY,.03),(2.1,0,2.5),1.15)","(xh+.10+.25*(1-math.exp(-max(0,e)/.08)),FY,.03),(1.3,0,2.3),1.35)")
r("S.shoot((53.2+2.6*sm(q,0,1.1),FY-6.4,.62),(p.x+.25,FY,mixf(p.z+.20,.85,.35)),47,p,2.8)","S.shoot((53.0+3.4*sm(q,-.1,1.0),FY-6.4,.62),(p.x+.25,FY,mixf(p.z+.20,.85,.35)),50+8*sm(q,.5,.9),p,2.8)")
if 'def cspline' not in s: r('def bridge(c1,v1,','''def cspline(T,Y,v0,v1):
    "curve through all points with a continuous acceleration (no stall, no jerk); v0, v1 = speed at both ends"
    T=np.asarray(T,float); Y=np.asarray(Y,float); n=len(T); h=np.diff(T); A=np.zeros((n,n)); b=np.zeros((n,)+Y.shape[1:]); A[0,0]=A[-1,-1]=1; b[0]=v0; b[-1]=v1
    for i in range(1,n-1): A[i,i-1]=1/h[i-1]; A[i,i]=2/h[i-1]+2/h[i]; A[i,i+1]=1/h[i]; b[i]=3*((Y[i]-Y[i-1])/h[i-1]**2+(Y[i+1]-Y[i])/h[i]**2)
    m=np.linalg.solve(A,b)
    def f(t):
        i=int(np.clip(np.searchsorted(T,t)-1,0,n-2)); H=h[i]; u=(t-T[i])/H; return (2*u**3-3*u*u+1)*Y[i]+(u**3-2*u*u+u)*H*m[i]+(3*u*u-2*u**3)*Y[i+1]+(u**3-u*u)*H*m[i+1]
    return f
def bridge(c1,v1,''')
a=s.index('@scene(16)\ndef s08():'); b=s.index('# ================================================================ 9 javelin')
new='''@scene(16)
def s08():
    S=Stadium(x=(-52,110)); H=hero(); X=50.; Z=5.0; runway(5,X); foam=dent_top(X+3.6,FY,6.2,6.,.82); bar=crossbar(X+.45,FY,Z,4.5); pm=mat('pole',(.55,.50,.30),.3); N_=41; pole=tube('pole',[(0,0,0)]*(N_+1),.019,pm); BAR=[b.location.copy() for b in bar]
    se=Act([(0,dict(P=(0,0,.12),pel=(-14,0),chest=(34,0),head=(56,0),aL=(.52,.16,.075),aR=(.56,-.16,.075),sL=(60,50,6),sR=(60,50,6),spread=.15)),(2,dict(chest=(38,0),head=(62,0))),(3.2,dict(chest=(31,0),head=(30,0))),(4,dict(head=(12,0)))],at=(20,FY-1),face=-60)
    ms=Act([(0,dict(P=(.3,0,4.6),yaw=180,air=1,pel=(-60,8),chest=(-70,6),head=(-50,0),fL=(.35,.14,-.66),fR=(.10,-.16,-.78),sL=(110,30,50),sR=(60,40,60))),(.85,dict(P=(1.9,0,1.02),pel=(-92,0),chest=(-84,0),head=(-70,0),fL=(.42,.14,-.62),fR=(.36,-.14,-.66),sL=(60,20,70),sR=(60,20,70))),(1.0,dict(pel=(-84,0),chest=(-78,0),head=(-60,0),fL=(.56,.14,-.50),fR=(.50,-.14,-.54))),(1.3,dict(pel=(-88,0),chest=(-86,0),head=(-84,0),fL=(.14,.16,-.80),fR=(.24,-.16,-.72))),(3,dict(head=(-92,14)))],at=(X+.4,FY))
    ly=Act([(0,dict(P=(0,0,0),yaw=180,air=1,pel=(-74,0),chest=(-66,0),head=(-52,0),fL=(.40,.14,-.68),fR=(.46,-.14,-.62),sL=(100,24,62),sR=(100,24,62))),(.16,dict(pel=(-82,0),chest=(-72,0),head=(-58,0),fL=(.66,.16,-.44),fR=(.60,-.16,-.50),sL=(118,10,66),sR=(118,10,66))),(.6,dict(pel=(-88,0),chest=(-86,0),head=(-78,0),fL=(.34,.20,-.74),fR=(.20,-.20,-.80),sL=(120,8,72),sR=(120,8,72))),(1.6,dict(chest=(-84,0),sL=(100,60,50),sR=(100,60,50))),(3,dict(head=(-70,-20)))],at=(X+3.0,FY),face=22)
    # q = real seconds, 0 = the toe leaves the ground, R = the hand leaves the pole. One continuous way of the centre of mass from the run-up to the foam
    TD,R=-.105,1.50; AX=X-3.92; ap=run(0,.1,8.4,2.02,.9,4,FY); ev=[e for e in ap.ev[0] if e[0]>1.55][0]; sh=V3((AX+.13-ev[2],0,0)); rn=lambda q:turn(ap.pose(ev[0]+q-TD),(0,0,0),0,sh)
    to=Act([(TD,dict(P=(-.42,0,.88),pel=(-2,0),chest=(-4,0),head=(-8,0),aL=(0,.045,.075),aR=(-.84,-.08,.50),pR=86)),(-.05,dict(P=(-.08,0,.95),aL=g(0,.045,6),pL=6,aR=(-.10,-.09,.52),pR=66)),(0,dict(P=(.30,0,1.055),pel=(2,0),chest=(-8,0),aL=g(0,.045,50),pL=50,aR=(.68,-.09,.62),pR=8)),(.03,{})],at=(AX,FY))
    v1=Act([(-.03,dict(air=1,pel=(1,0),chest=(-7,0),head=(-10,0),fL=(-.12,.05,-.90),fR=(.32,-.09,-.44),sL=(168,6,8),sR=(168,6,8))),(0,dict(pel=(2,0),chest=(-8,0),fL=(-.23,.05,-.88),fR=(.38,-.09,-.42))),(.12,dict(pel=(3,0),chest=(-12,0),head=(-14,0),fL=(-.44,.08,-.79),fR=(.36,-.09,-.46))),(.28,dict(pel=(-30,0),chest=(-28,0),head=(-20,0),fL=(-.03,.09,-.915),fR=(.30,-.09,-.66))),(.42,dict(pel=(-64,0),chest=(-50,0),head=(-32,0),fL=(.40,.09,-.80),fR=(.42,-.09,-.70))),(.55,dict(pel=(-102,0),chest=(-82,0),head=(-58,0),fL=(.60,.09,-.66),fR=(.58,-.09,-.64))),(.70,dict(pel=(-140,0),chest=(-120,0),head=(-96,0),fL=(.60,.09,-.66),fR=(.57,-.09,-.66))),(.86,dict(pel=(-168,0),chest=(-156,0),head=(-136,0),fL=(.34,.08,-.82),fR=(.31,-.08,-.82))),(1.02,dict(pel=(-179,0),chest=(-176,0),head=(-166,0),fL=(.08,.08,-.90),fR=(.05,-.08,-.90))),(1.15,dict(yaw=14,pel=(-180,0),chest=(-180,0),head=(-176,0))),(1.32,dict(yaw=66))])
    v2=Act([(1.32,dict(yaw=66,air=1,pel=(180,0),chest=(180,0),head=(184,0),fL=(.08,.08,-.90),fR=(.05,-.08,-.90),sL=(30,110,24),sR=(170,4,8))),(1.50,dict(yaw=142,pel=(164,0),chest=(172,0),head=(160,0),fL=(.12,.08,-.88),fR=(.08,-.08,-.89),sL=(14,112,30),sR=(150,30,12))),(1.62,dict(yaw=172,pel=(134,0),chest=(156,0),head=(138,0),fL=(.26,.09,-.82),fR=(.22,-.09,-.84),sL=(8,114,30),sR=(70,86,20))),(1.76,dict(yaw=180,pel=(98,0),chest=(136,0),head=(118,0),fL=(.42,.09,-.74),fR=(.40,-.09,-.75),sL=(6,116,32),sR=(18,108,28))),(1.95,dict(pel=(62,0),chest=(100,0),head=(84,0),fL=(.40,.10,-.74),fR=(.36,-.10,-.77),sL=(10,108,34),sR=(16,104,34))),(2.15,dict(pel=(30,0),chest=(52,0),head=(40,0),fL=(.26,.11,-.80),fR=(.20,-.11,-.82),sL=(30,84,44),sR=(36,80,44))),(2.38,dict(pel=(-8,0),chest=(-2,0),head=(6,0),fL=(.20,.12,-.78),fR=(.28,-.12,-.74),sL=(64,50,54),sR=(70,46,54))),(2.70,dict(pel=(-62,0),chest=(-54,0),head=(-34,0),fL=(.36,.13,-.70),fR=(.42,-.13,-.66),sL=(96,28,62),sR=(96,28,62)))])
    body=lambda q:turn((v1 if q<1.32 else v2).pose(q),(0,0,0),0,(X-3+2*q,FY,2.))
    for _ in range(4): sh.x+=com(to.pose(TD)).x-com(rn(TD)).x
    c0=com(rn(TD)); w0=(com(rn(TD))-com(rn(TD-.04)))/.04; w0.z=.2; a0=com(to.pose(0)); v0=V3((6.9,0,2.0)); vR=V3((1.45,0,2.15)); SIDE=.21
    KN=[(0,(a0.x-X,0,a0.z)),(.15,(-2.80,.07,1.43)),(.32,(-2.10,.17,1.77)),(.52,(-1.62,SIDE,2.22)),(.72,(-1.24,SIDE,2.88)),(.92,(-.90,SIDE,3.62)),(1.12,(-.56,SIDE,4.33)),(1.32,(-.24,SIDE,4.88)),(R,(.03,SIDE,5.29))]
    way=cspline([k[0] for k in KN],[k[1] for k in KN],v0,vR); O=V3((X,FY,0)); BASE=V3((X,FY,-.05)); aR_=O+V3(way(R)); foot_=lambda c:.95
    zr=.93; hc=com(turn(v2.pose(2.68),(0,0,0),0,(0,0,0))).z
    def path(q):
        if q<TD: return com(rn(q))
        if q<0: return bridge(c0,w0,a0,v0,-TD,q-TD)
        if q<R: return O+V3(way(q))
        e=q-R; return aR_+vR*e-V3((0,0,4.905*e*e))
    def jump(q):
        c=path(q)
        if q<TD+.004: w=sm(q,TD-.085,TD); d=rn(q); return put(mix(d,to.pose(TD),w),c,(1,1)) if w>0 else d
        if q<-.03: return put(to.pose(q),c,(1,0))
        if q<.03: return put(mix(put(to.pose(q),c,(1,0)),put(body(q),c),sm(q,-.03,.03)),c,(1-sm(q,-.004,.03),0))
        return put(body(q),c)
    # where the top hand is: at the end of the stretched arm while he hangs, later on the straight pole
    HIT=-.045; ARMD=lambda q:V3((float(np.interp(q,(-.1,0,.15,.30,.45,.60,.8,1.0,1.2),(-.22,-.40,-.52,-.50,-.22,.02,.10,.06,.0))),0,1)).normalized(); LEN=lambda q:float(np.interp(q,(0,.60,.80,1.0,1.2),(.635,.635,.58,.52,.46)))
    hang=lambda q:shoulder(jump(q),1)+ARMD(q)*LEN(q)
    def flat(p): return V3((p.x,FY,p.z))
    L=(flat(hang(HIT))-BASE).length; TOPZ=[(q,flat(hang(q))) for q in np.arange(HIT,1.121,.045)]; TH=[(q,p) for q,p in TOPZ if q<1.0]
    ang=lambda p:math.atan2(p.z-BASE.z,BASE.x-p.x); qs=[q for q,_ in TH]+[1.20,1.34,1.70]; cs=[(p-BASE).length for _,p in TH]+[L,L,L]; an=[ang(p) for _,p in TH]+[rad(86.5),rad(89.5),rad(91.5)]
    CH=lambda q:min(L,float(act.pchip(qs,[[c] for c in cs],q)[0])); AN=lambda q:float(act.pchip(qs,[[a] for a in an],q)[0])
    for _ in range(6): cs=[cs[0]]+[cs[i]*.5+(cs[i-1]+cs[i+1])*.25 for i in range(1,len(TH)-1)]+cs[len(TH)-1:]; an=[an[0]]+[an[i]*.5+(an[i-1]+an[i+1])*.25 for i in range(1,len(TH)-1)]+an[len(TH)-1:]
    print('pole length to the top hand %.2f m, shortest chord %.0f %%'%(L,100*min(cs)/L))
    topw=lambda q:BASE+V3((-math.cos(AN(q)),0,math.sin(AN(q))))*CH(q)
    def bow(a,b,Ls,n=N_,k=1):
        "bent pole: a half wave over the line a-b whose length stays Ls; it bulges up and towards the pit"
        a,b=V3(a),V3(b); c=(b-a).length; u=(b-a)/c; nn=V3((u.z,0,-u.x)); T=np.linspace(0,1,201); lo,hi=0,Ls
        ln=lambda h:float(np.hypot(np.diff(T)*c,np.diff(h*np.sin(np.pi*T))).sum())
        if ln(0)<Ls:
            for _ in range(26): m=(lo+hi)/2; lo,hi=(m,hi) if ln(m)<Ls else (lo,m)
        h=lo*k; D=np.concatenate([[0],np.cumsum(np.hypot(np.diff(T)*c,np.diff(h*np.sin(np.pi*T))))]); ts=np.interp(np.linspace(0,D[-1],n),D,T); return [a+u*(c*x)+nn*(h*math.sin(math.pi*x)) for x in ts]
    GAP=.50; got=lambda z,i:z['wrist'][i]+V3(z['grip'][i][0])*.098+V3(z['grip'][i][1])*.036
    def vault(q):
        "whole pose with both hands on the pole, and the points of the pole"
        d=jump(q)
        if q<HIT:
            w=sm(q,-.52,-.06); s0=shoulder_mid(d); ch=s0+V3((-.22,-.23,-.36)); up=shoulder(d,1)+ARMD(q)*LEN(q); up=V3((up.x,mixf(ch.y,FY,w),up.z)); rh=ch.lerp(up,w)+V3((.16,-.10,0))*4*w*(1-w); tz=float(np.interp(q,(-1.5,-.95,-.55,-.25,-.10,HIT),(2.75,2.45,1.65,.62,.06,-.05)))
            wy=mixf(.95,0,sm(q,-.75,-.10)); dz=rh.z-tz; dr=V3((math.sqrt(max(.1,L*L-dz*dz-wy*wy)),wy+(FY-rh.y)*w,-dz)).normalized(); wf=lambda f_:V3((.2,.3,-.9)).lerp(f_,w)+V3((0,3.2*w*(1-w),0)); z=dict(d,wrist=[*d['wrist']],elbow=[*d['elbow']])
            for _ in range(4): grasp(z,1,rh,dr,1,1,.8,.4,way=wf); rh=rh.lerp(got(z,1),.9)
            grasp(d,1,rh,dr,1,1,.8,.4,way=wf); grasp(d,0,rh+dr*GAP,dr,-1,1,.8,.4); vault.err=(got(d,0)-(rh+dr*GAP)).length; vault.gap=GAP; return d,[rh+dr*(L*(1-i/(N_-1))) for i in range(N_)]+[rh-dr*.16]
        top=topw(q); k=mixf(.25,1,sm(q,HIT,.10)); ps=bow(BASE,top,L,N_,k); seg=[(ps[i],ps[i-1]) for i in range(N_-1,0,-1)]; a_=0; low=None
        for p1,p0 in seg:
            l_=(p0-p1).length
            if a_+l_>=GAP: low=(p1.lerp(p0,(GAP-a_)/l_),(p0-p1).normalized()); break
            a_+=l_
        a1=(ps[-2]-ps[-1]).normalized(); w1,w0=1-sm(q,R,R+.14),1-sm(q,1.24,1.44); q_=min(q,R)
        if q>R: b_=turn(d,(0,0,0),0,(0,0,0))
        grasp(d,1,top,a1,1,w1); vault.err=(got(d,1)-top).length if w1==1 else 0
        if w0>0: grasp(d,0,low[0],low[1],-1,w0); vault.err0=(got(d,0)-low[0]).length if w0==1 else 0
        [hshape(d,i,**{'hook' if i else 'grip':1-w_,'open':.35*w_}) for i,w_ in ((1,sm(q,R,R+.10)),(0,sm(q,1.24,1.40)))]
        if q>1.34 and 1 in d.get('grip',{}):                                         # letting go: the hand turns slowly into line with the arm
            k_=sm(q,R-.06,R+.20); fa_=(d['wrist'][1]-act.bend2(shoulder(d,1),d['wrist'][1],d['elbow'][1],act.UPARM,act.FOREARM)).normalized(); f0,n0,_=d['grip'][1]; d['grip'][1]=(tuple(V3(f0).lerp(fa_,k_)),n0,1-sm(q,R+.18,R+.5))
        if q>R: s_=q-R; A=AN(R)-rad(34*s_*s_*2.4+7*s_); A=max(A,rad(4)); dv=V3((-math.cos(A),0,math.sin(A))); ps=[BASE+dv*(L*i/(N_-1)) for i in range(N_)]; a1=-dv
        return d,ps+[ps[-1]-a1*.16]
    # failed attempt: a free fall, then the foam gives way, swallows him and lifts him again
    MS=flight(ms.pose,0,.85); fa=MS.a; fv=MS.v
    def sink(c,v,e,rest,w=12.,zt=.50):
        "damped foam: e seconds after the back touches it"
        wd=w*math.sqrt(1-zt*zt); x0=c.z-rest; gx=.11*(1-math.exp(-e/.11)); return V3((c.x+v.x*gx,c.y+v.y*gx,rest+math.exp(-zt*w*e)*(x0*math.cos(wd*e)+(v.z+zt*w*x0)/wd*math.sin(wd*e))))
    REST=1.02; tm=(fv.z+math.sqrt(fv.z**2+19.62*(fa.z-REST-.02)))/9.81; fpar=lambda q:fa+fv*q-V3((0,0,4.905*q*q)); fp=lambda u:fpar(u) if u<tm else sink(fpar(tm),fv-V3((0,0,9.81*tm)),u-tm,REST)
    ZL=REST; lc=V3((X+2.9,FY,ZL+.02)); lv=V3((1.45,0,-9.0)); lt=.045; lp=lambda u:lc+lv*(u-lt)-V3((0,0,4.905*(u-lt)**2)) if u<lt else sink(lc,lv,u-lt,ZL)
    def f(t):
        k=cut(t,0,4,7,13); S.cheer(t,(.05,.2,.5,1)[k]); [setattr(b,'location',l) for b,l in zip(bar,BAR)]; foam(X,FY,0,.5,.5)
        for b in bar: b.rotation_euler=(0,0,0)
        move_tube(pole,[(0,0,-9-i) for i in range(N_+1)])
        if k==0:
            d=se.pose(t); w=[kneept(d,i) for i in (0,1)]; [hold(d,i,w[i]+V3((0,0,.03))+d['Rc']@V3((.09,-.05*(1-2*i),0)),1.2,.6) for i in (0,1)]; [hshape(d,i,knee=.35) for i in (0,1)]; H.show(d,look=(0,.2*sm(t,3,3.6)),mood={'sad':1,'blink':1-sm(t,2.8,3.1)}); h=head(d); S.light(h,(-1.0,-2.6,2.6),(-2.4,2.6,1.5),70,420); S.shoot((22.4-.12*t,FY-4.9,.62),h+V3((-.02,.05,-.22)),66,h,2.8)
        elif k==1:
            u=(t-4)*.62; c=fp(u); d=put(ms.pose(u),c); foam(c.x+.1,c.y,max(0,.10+REST-c.z),.62,.50); H.show(d,mood={'pain':.7,'open':.3,'blink':sm(u,1.1,1.3),'sad':.6*sm(u,1.1,1.4)}); fz=lambda s_:max(Z-4.9*s_*s_,.86+.05*abs(math.sin(s_*9))*max(0,1.3-s_)); s_=max(0,u-.02); b_z=fz(s_)
            for b in bar: b.location=V3((min(1.1,1.3*s_),0,b_z-Z)); b.rotation_euler=(0,0,0)
            p=d['P']; S.light((X+2,FY,1.6),(-2.6,-3.8,2.6)); S.shoot((X-.6,FY-6.6,1.7),(X+1.5+.3*sm(u,.2,.9),FY,max(1.12,p.z-.25)),34,p,2.8)
        elif k==2:
            u=t-7; q1=1.45; q=u-q1 if u<q1 else (u-q1)/1.72; d,ps=vault(q); move_tube(pole,ps); H.show(d,mood={'open':.3} if q<0 else {'pain':.5*(1-sm(q,1.7,1.9)),'shout':.9*sm(q,1.95,2.2),'open':.3*(1-sm(q,0,.3))}); p=d['P']; w=sm(q,-.45,0); x=p.x
            a=sm(q,-.12,.25); S.light(V3((x,FY,1.4)).lerp(p+V3((0,0,.2)),a),(-2.8,-4.2,1.4),(2,3.6,2.6),260,520) if q>=0 else S.light((x,FY,1.4))
            S.shoot((mixf(X-6.2,X-1.6+.6*sm(q,0,2),sm(q,-.2,.5)),FY-6.4-1.0*sm(q,-.2,.5),1.0+1.3*sm(q,.2,1.6)),V3((x+1.6-1.1*w,FY,1.35+.45*w)).lerp(V3((mixf(p.x,X+.1,.45),FY,p.z-.05)),sm(q,-.05,.5)),mixf(42,54,sm(q,1.0,1.7)),p,2.8)
        else:
            u=t-13; c=lp(u); d=put(ly.pose(u),c); foam(c.x-.1,c.y,max(0,.10+ZL-c.z),.62,.50); h=head(d); c=V3((lc.x+.55,FY+.1,ZL-.05)).lerp(h,.35); H.show(d,mood={'shout':.8*(1-sm(u,.9,1.4)),'joy':sm(u,.2,.8),'blink':.7*sm(u,.7,1.1)}); S.light(h,(-1.6,-2.8,2.4),(2,2.4,1.6),190,460); S.shoot(c+V3((-1.7+.1*u,-3.1,1.35)),c+V3((-.12,.0,-.05)),52,h,2.8)
    f.vault=vault; f.path=path; f.L=L; f.CH=CH; return f
'''
s=s[:a]+new+s[b:]; open(p,'w').write(s)
