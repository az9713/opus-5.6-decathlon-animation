p='/tmp/decathlon/film.py'; s=open(p).read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("@scene(12)\ndef s06():",'''class Stumbler(Hurdler):
    "clips hurdle number hit with the trailing foot, lands pitched forward and saves himself with short, braking steps"
    ST=[(0,0,.11),(1,.18,.30),(0,.37,.50),(1,.57,.71),(0,.79,.95),(1,1.04,1.23),(0,1.33,1.6),(1,1.70,1.95),(0,2.0,2.2)]      # foot, lands, leaves; seconds after the landing
    def __init__(s,x0,v,HX,T,y,hit):
        super().__init__(x0,v,HX[:hit+1],T,y); s.xh=HX[hit]; s.tl=tl=(s.xh+1.47-x0)/v; f0=s.at(s.F,tl); sp=lambda t:max(1.6,v-4.3*max(0,t-tl)); x=None; K=[(tl,f0)]
        for i in range(len(s.X)):
            t=s.T0+i/s.HZ
            if t>tl: x=(s.X[i-1] if x is None else x)+sp(t)/s.HZ; s.X[i]=x
        s.ev=[[e for e in E if e[0]<tl-.02] for E in s.ev]
        for n,(f,a,b) in enumerate(s.ST): s.ev[f].append((tl+a,tl+b,s.at(s.X,tl+(a+b)/2)+(.03 if n else -.0))); K.append((tl+a+1e-4*(n==0),f0+.5*n))
        s.F=[f if s.T0+i/s.HZ<=tl else float(np.interp(s.T0+i/s.HZ,*zip(*K))) for i,f in enumerate(s.F)]; b=s.tl; a=(s.xh-1.75-x0)/v; s.fl=[q for q in s.fl if q[0]<a-.1]+[(a,b,flight(s.shape,a,b))]
    HH=staticmethod(track([(-.2,(0,)),(0,(0,)),(.24,(-.06,)),(.5,(-.085,)),(.9,(-.065,)),(1.3,(-.02,)),(2,(0,))])); LE=staticmethod(track([(-.17,(0,)),(0,(9,)),(.24,(30,)),(.5,(36,)),(.8,(27,)),(1.2,(14,)),(1.8,(6,))]))
    AL=staticmethod(track([(-.2,(60,70,12)),(0,(84,46,30)),(.22,(100,20,56)),(.45,(-10,40,60)),(.72,(88,30,48)),(1.0,(-20,60,26)),(1.3,(30,70,14)),(2,(20,80,12))])); AR=staticmethod(track([(-.2,(20,76,26)),(0,(-10,50,40)),(.22,(-40,30,56)),(.45,(95,20,50)),(.72,(-30,40,48)),(1.0,(60,60,22)),(1.3,(10,70,14)),(2,(20,80,12))]))
    def height(s,t): return Runner.height(s,t)+(float(s.HH(t-s.tl)[0]) if hasattr(s,'tl') else 0)
    def shape(s,t):
        d=Hurdler.shape(s,t); u=t-s.tl if hasattr(s,'tl') else -9; dx=d['P'].x-s.HX[-1]; k=sm(dx,-.40,.05)*(1-sm(dx,.55,1.15)) if u<0 else 0
        if k>0: d['ankle'][1]=d['ankle'][1]-V3((0,0,.17*k)); d['knee'][1]=d['knee'][1]-V3((0,0,.10*k))
        if u<-.17: return d
        d=lean(d,float(s.LE(u)[0])); f=dict(d,wrist=[*d['wrist']],elbow=[*d['elbow']]); [arm(f,i,*map(float,A(u)),.2) for i,A in ((0,s.AL),(1,s.AR))]; m=mix(d,f,sm(u,-.14,.10)); m['plant']=d['plant']; m['foot']=d.get('foot')
        for i in (0,1):                              # the feet stay where they are; only the heel comes up
            hp=m['P']+m['Rp']@V3((0,.09*(1-2*i),-.04)); a=m['ankle'][i]; p=m['pitch'][i]; pl=m['plant'][i]
            if pl is not None:
                while (a-hp).length>.89 and p<80: p+=1; a=V3((pl,a.y,.017+.018*sm(p,15,55)))+foot_off(p)
            elif (a-hp).length>.893: a=hp+(a-hp)*(.893/(a-hp).length)
            m['ankle'][i]=a; m['pitch'][i]=p
        return m
@scene(12)
def s06():''')
r("B=[lane(60.5,0)]+","B=[Stumbler(60.5,V,HX,8,0,6)]+")
a=s.index("    stum=Act([(0,dict(P=(.2,0,1.12)"); b=s.index("    be=Act([(0,dict(P=(0,0,.86),pel=(18,0),chest=(40,0)",a); s=s[:a]+s[b:]
r("if k==1 and x>xh+.2: th=(xh+.2-60.5)/V; d=mix(D[0],stum.pose(q-th),sm(q,th,th+.10)); tl=90*min(1,((q-th+.03)/.42)**2)\n            else: d=D[0]","d=D[0]\n            if k==1 and q>(xh+.27-60.5)/V: z=(q-(xh+.27-60.5)/V)/.45; tl=90*min(1,.35*z+.65*z*z)      # the foot knocks the bar over")
# ---- 400 m: he stops, both feet stay, the knees go down in front of them, then the hands
r("    x1=Cc[0].at(Cc[0].X,1.55); fa=","    c0=Cc[0]; c0.ev[1]=[e for e in c0.ev[1] if e[0]<1.5]+[(1.56,9,105.50),(10,11,106)]; c0.ev[0]=[(e[0],min(e[1],1.60),e[2]) for e in c0.ev[0] if e[0]<1.5]+[(1.88,9,105.54),(10,11,106)]\n    x1=c0.at(c0.X,1.55); fa=")
a=s.index("fa=Act([(0,dict(P=(0,0,.80),pel=(20,0),chest=(34,0),head=(30,0)"); b=s.index("    def f(t):",a)
s=s[:a]+'''fa=Act([(1.40,dict(P=(105.18,0,.93),pel=(12,0),chest=(22,0),head=(16,0),sL=(20,60,14),sR=(20,60,14))),(1.62,dict(P=(105.52,0,.90),pel=(20,0),chest=(38,0),head=(30,0),sL=(34,40,16),sR=(10,50,16))),(1.90,dict(P=(105.76,0,.83),pel=(27,0),chest=(50,0),head=(40,0),sL=(40,30,16),sR=(34,34,16))),(2.10,dict(P=(105.90,0,.69),pel=(33,0),chest=(56,0),head=(46,0),sL=(46,20,16),sR=(46,20,16))),(2.28,dict(P=(105.99,0,.545),pel=(44,0),chest=(63,0),head=(50,0),sL=(42,10,14),sR=(42,10,14))),
            (2.55,dict(P=(106.02,0,.50),pel=(66,0),chest=(78,0),head=(66,0),sL=(74,3,9),sR=(74,3,9))),(2.8,dict(P=(106.02,0,.495),pel=(72,0),chest=(81,0),head=(78,0),sL=(80,2,8),sR=(80,2,8))),(3.2,dict(chest=(84,0),head=(86,0))),(3.6,dict(chest=(79,0),head=(68,0))),(4.0,dict(chest=(83,0),head=(80,0)))])
    LP=track([(1.88,(0,)),(2.0,(16,)),(2.28,(82,)),(2.5,(94,)),(4,(94,))])
'''+s[b:]
r("            if u>1.45: d=mix(d if u<1.9 else fa.pose(0),fa.pose(u-1.5),sm(u,1.45,1.85))\n            g_=sm(u,1.75,2.2) ",'''            if u>1.4:
                e=fa.pose(u); m=mix(d,e,sm(u,1.4,1.9))
                for i,(td,bx) in enumerate(((1.88,105.54),(1.56,105.50))):
                    if u>=td: stand(m,i,bx,.10-.20*i if 0 else d['ankle'][i].y,0,max(float(LP(u)[0]),d['pitch'][i]*(1-sm(u,td,td+.3))))
                    else: m['ankle'][i],m['knee'][i],m['pitch'][i]=d['ankle'][i],d['knee'][i],d['pitch'][i]
                d=m
            g_=sm(u,2.25,2.6) ''')
r("mixf(1.0,.50,sm(u,1.4,2.2))","mixf(1.0,.50,sm(u,1.7,2.6))")
# ---- 1500 m: arms up instead of a cross; lying on his back: one hand on the chest, one arm on the track, heavy breathing
r("[arm(q,i,95,10,62,-.2) for i in (0,1)]","[arm(q,i,138+3*math.sin(u*7+i),24,44,-.2) for i in (0,1)]")
r("head=(-84,0),sL=(60,14,62),sR=(60,14,62)))","head=(-84,0),sL=(20,60,40),sR=(-9,8,56)))")
r("a=[run(8,.1,6.3,1.6,.45,5,-.2)]+[run(9.7+1.0*i,.3*i+.2,6.3,1.6,.45,5,yy)","a=[run(8,.1,6.3,1.7,.45,5,-.2)]+[run(9.7+1.0*i,.3*i+.2,6.3,1.66+.03*i,.45,5,yy)")
r("d=fa.pose(u); b_=.5+.5*math.sin(u*6); H.show(d,mood={'open':.3+.35*b_","""d=fa.pose(u); b_=.5+.5*math.sin(u*6); z=sm(u,1.2,1.6); d['Rc']=Matrix.Rotation(rad(-3.2*b_*z),3,d['Rc']@V3((0,1,0)))@d['Rc']; c_=shoulder_mid(d)+d['Rc']@V3((.135+.012*b_,.02,-.20)); palm(d,0,c_,d['Rc']@V3((0,-1,.25)),d['Rc']@V3((-1,0,0)),sm(u,1.2,1.75),.03,.8,.2); hshape(d,0,blade=.4*z)
            H.show(d,mood={'open':.3+.35*b_""")
open(p,'w').write(s)
