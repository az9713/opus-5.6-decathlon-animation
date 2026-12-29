import re
p='/tmp/decathlon/film.py'; s=open(p).read()
# shared helper: move the body so that its centre of mass is at c
if 'def put(d,c,fix' not in s.split('def s00')[0]:
    s=s.replace('import act\n','''import act
def put(d,c,fix=(0,0)):
    "move the body so that its centre of mass is at c; a fixed foot (1) stays where it is"
    for _ in range(5 if any(fix) else 1):
        m=c-com(d); o=dict(d); o['P']=d['P']+m
        for k in ('knee','wrist','elbow'): o[k]=[p+m for p in d[k]]
        o['ankle']=[p+m*(1-w) for p,w in zip(d['ankle'],fix)]; d=o
    for i in (0,1):
        h=d['P']+d['Rp']@V3((0,.09*(1-2*i),-.04)); r=d['ankle'][i]-h
        if r.length>.892: d['ankle'][i]=h+r*(.892/r.length)
    return d
def bridge(c1,v1,c2,v2,T,t):
    "smooth way of the centre of mass during one ground contact: starts at c1 with speed v1, ends at c2 with speed v2 after T seconds"
    u=t/T; return c1*(2*u**3-3*u*u+1)+v1*T*(u**3-2*u*u+u)+c2*(3*u*u-2*u**3)+v2*T*(u**3-u*u)
''',1)
s=s.replace("9,.95,.02,30); n=70; vs=[]","9,.95,.02,30); n=170; vs=[]").replace("""        for j in range(25): X=x0+(x1-x0)*i/n; Y=y-1.4+2.8*j/24; vs""","""        for j in range(49): X=x0+(x1-x0)*i/n; Y=y-1.4+2.8*j/48; vs""").replace("for j in range(24): k=i*25+j; fs.append((k,k+25,k+26,k+1))","for j in range(48): k=i*49+j; fs.append((k,k+49,k+50,k+1))")
a=s.index('@scene(12)\ndef s02():'); b=s.index('# ================================================================ 3 shot put')
new='''@scene(12)
def s02():
    S=Stadium(x=(-52,112)); H=hero(); runway(0,51); sm_=pitl(53,63,FY); box('board',(50.2,FY,.004),(.2,1.22,.012),WHITE); B=Bits(1100,sm_,.011); sand=bpy.data.objects['sand'].data; SV=np.array([v.co for v in sand.vertices])
    st=Act([(0,dict(chest=(10,0),head=(18,0),sL=(4,24,11),sR=(4,24,11))),(1,dict(chest=(0,0),head=(-4,0))),(1.9,dict(chest=(9,0),head=(8,0)))],at=(10,FY))
    # q = real seconds, 0 = the toe leaves the board. Run -> last contact (right foot on the board) -> one parabola with g = 9.81 -> braked by the sand
    BX=50.17; TD=-.105; vx,vz=8.35,3.4; ap=run(0,.1,9.3,2.2,1,5,FY); ev=[e for e in ap.ev[1] if e[0]>3.2][0]; sh=V3((BX-ev[2],0,0)); rn0=lambda q:turn(ap.pose(ev[0]+q-TD),(0,0,0),0,sh)
    to=Act([(TD,dict(P=(-.47,0,.86),pel=(-3,0),chest=(-3,0),head=(-2,0),aR=(0,-.045,.075),pR=-4,aL=(-.86,.06,.50),pL=88,sL=(38,84,12),sR=(-46,70,12))),(-.055,dict(P=(-.03,0,.93),pel=(0,0),chest=(-2,0),aR=g(0,-.045,4),pR=4,aL=(-.02,.08,.52),pL=70,sL=(-4,80,12),sR=(6,78,12))),(0,dict(P=(.45,0,1.03),pel=(1,0),chest=(-5,0),head=(-5,0),aR=g(0,-.045,56),pR=56,aL=(.86,.09,.60),pL=10,sL=(-46,62,14),sR=(86,72,12))),(.03,{})],at=(BX-.13,FY))
    fl=Act([(-.03,dict(air=1,pel=(1,0),chest=(-4,0),head=(-5,0),fL=(.36,.09,-.44),fR=(-.20,-.06,-.87),sL=(-34,66,14),sR=(66,74,12))),(0,dict(pel=(1,0),chest=(-5,0),fL=(.42,.09,-.42),fR=(-.35,-.05,-.85),sL=(-46,62,14),sR=(86,72,12))),
            (.10,dict(pel=(-2,0),chest=(-8,0),head=(-7,0),fL=(.71,.10,-.42),fR=(-.53,-.09,-.58),sL=(-38,40,26),sR=(138,36,16))),
            (.20,dict(pel=(-8,0),chest=(-18,0),head=(-10,0),fL=(.26,.11,-.80),fR=(-.50,-.12,-.60),sL=(44,28,40),sR=(166,18,18))),
            (.32,dict(pel=(-12,0),chest=(-28,0),head=(-16,0),fL=(-.24,.12,-.76),fR=(-.44,-.12,-.60),sL=(148,20,26),sR=(176,12,14))),
            (.46,dict(pel=(-10,0),chest=(-22,0),head=(-10,0),fL=(-.34,.12,-.64),fR=(-.22,-.12,-.72),sL=(168,14,22),sR=(180,16,16))),
            (.60,dict(pel=(-8,0),chest=(6,0),head=(4,0),fL=(.34,.11,-.56),fR=(.20,-.12,-.64),sL=(158,18,20),sR=(142,14,30))),
            (.73,dict(pel=(-16,0),chest=(36,0),head=(20,0),fL=(.76,.10,-.36),fR=(.70,-.11,-.42),sL=(112,12,16),sR=(70,14,40))),
            (.86,dict(pel=(-16,0),chest=(44,0),head=(22,0),fL=(.75,.10,-.46),fR=(.71,-.11,-.50),sL=(62,10,18),sR=(34,14,34)))])
    raw=lambda q:turn(fl.pose(q),(0,0,0),0,(50.4+8*q,FY,1.))
    for _ in range(4): sh.x+=com(to.pose(TD)).x-com(rn0(TD)).x
    dip=lambda q:.055*sm(q,TD-.27,TD-.06); c0=com(rn0(TD))-V3((0,0,dip(TD))); w0=(com(rn0(TD))-com(rn0(TD-.04)))/.04; w0.z=.1; a0=com(to.pose(0)); v0=V3((vx,0,vz)); par=lambda q:a0+v0*q-V3((0,0,4.905*q*q))
    tc=.7
    while min(a.z for a in put(raw(tc),par(tc))['ankle'])>.085: tc+=.002
    HIT=put(raw(tc),par(tc)); xh=max(a.x for a in HIT['ankle']); cc=par(tc); vc=v0-V3((0,0,9.81*tc))
    # in the sand: the heels dig in and plough on, the knees fold, the hips slide down into the hole the heels made
    ld=Act([(0,dict(P=(-.60,0,.40),pel=(-16,0),chest=(44,0),head=(22,0),aL=(0,.11,.08),aR=(-.03,-.12,.08),pL=-30,pR=-30,sL=(62,10,18),sR=(34,14,34))),(.05,dict(P=(-.38,0,.28),aL=(.16,.12,.0),aR=(.12,-.13,.0),pL=-26,pR=-26,chest=(48,0),sL=(40,12,24),sR=(8,16,36))),(.14,dict(P=(-.06,0,.17),pel=(-22,0),chest=(40,0),head=(10,0),aL=(.36,.14,-.03),aR=(.31,-.15,-.03),pL=-14,pR=-14,sL=(6,22,40),sR=(-22,24,44),spread=.10)),(.30,dict(P=(.08,0,.145),pel=(-20,0),chest=(30,2),head=(2,-6),aL=(.46,.14,-.04),aR=(.42,-.15,-.04),pL=-8,pR=-8,sL=(26,34,44),sR=(-30,20,40),spread=.14)),(.60,dict(P=(.10,0,.145),chest=(34,4),head=(6,-10),sL=(34,40,36),sR=(-26,20,34)))],at=(xh,FY))
    ce=com(ld.pose(.45)); tau=(ce.x-cc.x)/vc.x
    def path(q):
        if q<TD: return com(rn0(q))-V3((0,0,dip(q)))
        if q<0: return bridge(c0,w0,a0,v0,-TD,q-TD)
        if q<tc: return par(q)
        e=q-tc; w=19.; x0=cc.z-ce.z; return V3((cc.x+vc.x*tau*(1-math.exp(-e/tau)),mixf(cc.y,ce.y,sm(e,0,.3)),ce.z+math.exp(-w*e)*(x0+(vc.z+w*x0)*e)))
    def jump(q):
        c=path(q)
        if q<TD+.004: d=rn0(q); w=sm(q,TD-.085,TD); return put(mix(d,to.pose(TD),w) if w>0 else d,c,(1,1)) if q>TD-.29 else d
        if q<-.03: return put(to.pose(q),c,(0,1))
        if q<.03: return put(mix(put(to.pose(q),c,(0,1)),put(raw(q),c),sm(q,-.03,.03)),c,(0,1-sm(q,-.004,.03)))
        if q<tc: return put(raw(q),c)
        w=sm(q,tc,tc+.05); L_=put(ld.pose(q-tc),c,(1,1)); return L_ if w>=1 else put(mix(put(raw(min(q,.86)),c,(0,0)),L_,w),c,(1,1))
    def crater(e):
        "heels and hips push the sand up into a rim"
        Q=SV.copy(); w=1-math.exp(-max(0,e)/.05) if e>0 else 0
        if w>0: x1=xh+.46*w; u=np.clip(SV[:,0],xh-.10,x1); r=np.hypot((SV[:,0]-u)/1.0,(SV[:,1]-FY)*.85); fr=1+.9*np.clip((SV[:,0]-xh)/.6,0,1); Q[:,2]=SV[:,2]*(1-w*np.exp(-(r/.30)**4))+w*.085*fr*np.exp(-((r-.42)/.13)**2)
        sand.vertices.foreach_set('co',Q.ravel()); sand.update()
    Q0=-.22
    ju=Act([(0,dict(P=(0,0,.62),pel=(30,0),chest=(46,0),head=(30,0),aL=g(-.1,.13,28),aR=g(-.1,-.13,28),pL=28,pR=28,sL=(20,20,14),sR=(20,20,14))),(.8,dict(P=(0,0,.92),aL=g(-.1,.13),aR=g(-.1,-.13),pL=0,pR=0,pel=(2,0),chest=(-4,0),head=(-8,0),sL=(60,95,40),sR=(60,95,40))),(1.2,dict(P=(0,0,.86),pel=(8,0),chest=(8,0),head=(-4,0),sL=(38,118,34),sR=(38,118,34))),(1.6,dict(P=(0,0,.93),pel=(-3,0),chest=(-12,0),head=(-18,0),sL=(42,100,52),sR=(42,100,52))),(3,{})],at=(59.4,FY),face=-55)
    def f(t):
        k=cut(t,0,2,5,9); S.cheer(t,(.15,.6,.8,1)[k])
        if k==0: d=st.pose(t); H.show(d,mood={'blink':sm(t,.5,.7)-sm(t,1.2,1.4),'open':.18*sm(t,1.2,1.6)}); h=head(d); S.light(h,(2.4,-2.4,1.2),k=150,r=380); S.shoot(h+V3((2.5-.2*t,-1.2,-.05)),h+V3((0,0,-.05)),88,h,2.8)
        elif k==1: u=t-2; d=jump(Q0-3+u); H.show(d,mood={'open':.3}); x=d['P'].x; S.light((x,FY,1.3)); S.shoot((x+3.4-.7*u,FY-4.6,.55),(x+.35,FY,1.02),52,(x,FY,1.2),2.8)
        elif k==2:
            q=Q0+(t-5)/2.6; d=jump(q); e=q-tc; crater(e); B.burst(e,(xh+.18+.25*(1-math.exp(-max(0,e)/.08)),FY,.03),(2.1,0,2.5),1.15); H.show(d,mood={'open':.7,'pain':.35*sm(q,.5,.8)}); p=d['P']; S.light(p+V3((0,0,.3)),(2.6,-3.6,2.2)); S.shoot((53.2+2.6*sm(q,0,1.1),FY-6.4,.62),(p.x+.25,FY,mixf(p.z+.20,.85,.35)),47,p,2.8)
        else: crater(1); [setattr(o,'hide_render',True) for o in B.o]; u=t-9; d=ju.pose(u); w=sm(u,1.0,1.5); H.show(d,mood={'shout':w,'pain':.4*w,'open':.2}); h=head(d); S.light(h,(2.6,-2.6,1.3)); S.shoot((62.0-.12*u,FY-3.5,1.0+.1*u),(59.4,FY,1.22),50,h,2.8)
    return f
'''
s=s[:a]+new+s[b:]; open(p,'w').write(s)
