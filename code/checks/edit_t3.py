import re
W='/tmp/decathlon_work/work/'
p=W+'film.py'; s=open(p).read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
r("class Bits:\n",'''def launch(pos,pT,v,TR,lo=.05,hi=.30):
    "way of a shot, discus or javelin in the hand: from its old path pos(q) with its old speed to the release point pT with the launch speed v; it only ever gets faster"
    E=lambda T:(pos(TR-T),(pos(TR-T)-pos(TR-T-.006))/.006); T=min(np.arange(lo,hi,.004),key=lambda T:abs((pT-E(T)[0]).length-.5*(E(T)[1].length+v.length)*T)); T=float(T); c,w=E(T); return TR-T,lambda q:bridge(c,w,pT,v,T,q-TR+T)
class Bits:
''')
# pole vault: the last centimetres of the grip; long jump: wide low curtain of sand
r("Matrix.Rotation(rad(float(np.interp(q,TWQ,TWP))),3,'Y'); return d","Matrix.Rotation(rad(float(np.interp(q,TWQ,TWP))),3,'Y')@Matrix.Rotation(rad(float(np.interp(q,(-.10,-.03,.05,.14),(0,-8,-9,0)))),3,'X'); return d")
r("def burst(a,t,at,v=(1,0,2.4),spread=1.1,ground=.0):","def burst(a,t,at,v=(1,0,2.4),spread=1.1,ground=.0,wide=1.):"); r("(v[0]+k[0]*spread,k[1]*spread,","(v[0]+k[0]*spread,k[1]*spread*wide,"); r("(1.3,0,2.3),1.35)","(1.3,0,1.9),1.30,0.,1.7)")
# ------- shot
r("V3((.055,-.115,.095))","V3((.065,-.112,.055))")
r("(1.17,dict(P=(.175,0,.81),yaw=279,twist=-50,pel=(10,3),chest=(28,4),head=(0,0),aR=G(-.14,-.04,285,40),pR=40,sL=(98,20,66)))","(1.17,dict(P=(.175,0,.81),yaw=279,twist=-50,pel=(12,3),chest=(33,4),head=(0,0),aR=G(-.14,-.04,285,40),pR=40,sL=(108,18,58))),(1.21,dict(chest=(18,7),pel=(5,4),sL=(84,34,62)))")
r("sL=(100,12,40))),","sL=(114,12,38))),"); r("sL=(70,56,62))),\n     (1.34,dict(P=(.46,0,.985)","sL=(62,60,56))),\n     (1.34,dict(P=(.47,0,1.01)")
r("    TR=1.34\n","    TR=1.34; rel=lambda dd:shoulder(dd,1)+V3((math.cos(rad(47)),0,math.sin(rad(47))))*.67; VS=V3((9.4,0,7.7)); QS,ride=launch(lambda q:neck(th.pose(q)),rel(th.pose(TR)),VS,TR)\n")
r("rel=lambda dd:shoulder(dd,1)+V3((math.cos(rad(40)),0,math.sin(rad(40))))*.70; p=neck(d); w=max(0,min(1,(q-1.10)/(TR-1.10)))**2.7; p=p.lerp(rel(d),w);","p=neck(d) if q<QS else ride(min(q,TR)); w=sm(q,QS,TR);")
r("r_=sm(q,TR+.06,TR+.5)","r_=sm(q,TR+.05,TR+.36)"); r("wr+V3((.05*k_,0,-.55*r_)),1,.3)","wr+V3((.07*k_-.20*r_,-.06*r_,-.56*r_)),1,.5)")
# ------- discus
r("(2.42,dict(P=(.33,.07,.87),yaw=652,twist=-44,","(2.42,dict(P=(.33,.07,.87),yaw=648,twist=-52,"); r("yaw=738,twist=32,chest=(2,-6)","yaw=766,twist=50,chest=(2,-6)"); r("yaw=775,twist=34,","yaw=800,twist=44,"); r("yaw=822,twist=20,","yaw=830,twist=22,")
i=s.index("    FL=track([(0,(-1.03,-.36"); j=s.index("    def throw(q):",i); b=s[i:j]; b=b.replace("-1.03,-.36,","-1.03,-.42,").replace("-1.03,.36,","-1.03,.42,").replace("(.90,.22,","(.81,.21,").replace("(.62,.24,560","(.56,.23,560"); s=s[:i]+b+s[j:]
r("stand(d,1,*[a+b for a,b in zip(FR(q),(X,FY,0,0,0))]); return d\n    fin=",'''stand(d,1,*[a+b for a,b in zip(FR(q),(X,FY,0,0,0))]); w=sm(q,2.24,2.36)*(1-sm(q,TR+.03,TR+.13))
        if w>0:                                      # the last half turn: the arm runs round a tilted circle, low behind him, climbing through the release
            D_=hd_(q)-hd_(TR); az=rad(hd_(q)-90+max(-16,min(10,D_*.14))); u_=max(0,1+D_/90); el=rad(-28+37*u_**2.2 if D_<0 else 9+45*math.sin(rad(min(80,D_*1.15)))); d['wrist']=[*d['wrist']]; d['elbow']=[*d['elbow']]; hold(d,1,d['wrist'][1].lerp(shoulder(d,1)+V3((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)))*.585,w),.4,.6)
        return d
    hd_=lambda q:float(act.pchip(sp.T,[[k['yaw']+k['twist']] for k in sp.K],q)[0])
    fin=''')
r("else: s_=q-TR; e=a(throw(TR)); disc.location=e+V3((18.4*s_,1.0*s_,12.8*s_-4.905*s_*s_))","else: s_=q-TR; e=a(throw(TR)); vd=(e-a(throw(TR-.004)))/.004; disc.location=e+vd*s_-V3((0,0,4.905*s_*s_)); f.vd=vd")
# ------- javelin
r("[-17.02,-15.60,-14.12,-12.70,-11.27,-9.86,-8.42,-7.0,-5.50,-3.56,-2.57,-2.17,-1.84,-1.50,-1.29,-1.22]","[-17.02,-15.60,-14.12,-12.70,-11.27,-9.86,-8.42,-7.0,-5.37,-3.60,-2.55,-2.07,-1.77,-1.47,-1.28,-1.22]")
r("(-.115,(.80,)),(0,(.945,)),(.10,(.955,)),(.27,(.87,))","(-.115,(.815,)),(0,(.965,)),(.10,(.975,)),(.27,(.88,))"); r("(-.115,.30,-1.88,.12,-8)","(-.115,.30,-1.80,.12,-8)")
r("u=(q-o[1])/(e[0]-o[1]); v=","u=(q-o[1])/(e[0]-o[1]); u=u**.75 if side>0 and n==5 else u; v=")
r("rr=(ER[4][2]+.46*sm(q,-.13,.05)","rr=(ER[4][2]+.64*sm(q,-.13,.05)"); r("mixf(ER[4][2]+.44,ER[5][2]","mixf(ER[4][2]+.63,ER[5][2]")
r("    def throw(q):\n        d=bd.pose(q);","    def body_(q):\n        d=bd.pose(q);")
r("w=min(1,max(0,(q+.115)/.115))**2.0; hold(d,1,shoulder(d,1)+V3(AR_(w) if q<=0 else AF(q)),.9,.1 if q<.02 else .5); hold(d,0,shoulder(d,0)+V3(AL_(q)),.8,.7); return d",'''hold(d,0,shoulder(d,0)+V3(AL_(q)),.8,.7); return d
    QJ=None; off_=lambda q:(lambda z:z[0]*.092+z[1]*.031)(whip(q)); trail=lambda q:shoulder(body_(q),1)+V3(AR_(0))+off_(q)
    def throw(q):
        nonlocal QJ
        if QJ is None: QJ=launch(trail,shoulder(body_(0),1)+V3(AR_(1))*.965+off_(0),v0,TR,.05,.14)
        d=body_(q); hold(d,1,shoulder(d,1)+V3(AR_(0)) if q<QJ[0] else QJ[1](q)-off_(q) if q<=0 else shoulder(d,1)+V3(AF(q)),.9,.1 if q<.02 else .5); return d''')
# ------- 100 m start
r("s.at(s.X,(a+b)/2)-.04-o)","s.at(s.X,(a+b)/2)-.04+o)")
r("(.36*k,(.84,)),(.52*k,(.848,)),(.755*k,(.868,)),(.97*k,(.888,)),(1.17*k,(.905,)),(1.36*k,(.92,)),(1.55*k,(.934,)),(1.93*k,(.955,))","(.36*k,(.865,)),(.52*k,(.868,)),(.755*k,(.888,)),(.97*k,(.906,)),(1.17*k,(.92,)),(1.36*k,(.932,)),(1.55*k,(.942,)),(1.93*k,(.957,))")
r("d=Runner.pose(s,t); set_=set_position(s.line,s.y,86)","d=Runner.pose(s,t,1+.26*(1-sm(t,1.1,2.2))); set_=set_position(s.line,s.y,96)"); r("(0,(86,)),(.36,(58,))","(0,(96,)),(.36,(62,))"); r("76-23*sm(t,1,2)","84-16*sm(t,1,2)")
# ------- hurdles
r("(0,1.50,-.03,.50,n+1)","(0,1.50,-.03,.64,n+1)"); r("ev[foot].append((at(h+x+a),at(h+x+b),h+x-.05))","ev[foot].append((at(h+x+a),at(h+x+b),h+x+(.10 if x==1.5 else -.05)))")
r("(-1.0,(.845,0,.09)),(-.72,(.86,0,.10)),(-.25,(.855,0,-.07)),(.10,(.79,0,-.35)),(.50,(.58,0,-.64)),(.95,(.30,0,-.82)),(1.4,(.08,0,-.87))","(-1.0,(.872,0,.09)),(-.72,(.882,0,.10)),(-.25,(.884,0,-.07)),(.10,(.80,0,-.38)),(.50,(.58,0,-.67)),(.95,(.31,0,-.833)),(1.4,(.08,0,-.886))")
r("(1-sm(dx,.85,1.45))","(1-sm(dx,1.42,1.70))")
r("(-1.35,(-.69,-.03,-.50)),(-1.0,(-.72,-.10,-.31)),(-.72,(-.64,-.19,-.17))","(-1.35,(-.65,-.02,-.61)),(-1.0,(-.70,-.08,-.50)),(-.72,(-.65,-.18,-.28))"); r("(-1.0,(-.28,-.24,-.26))","(-1.0,(-.28,-.17,-.33))")
r("w=sm(dx,-2.3,-1.65)*(1-sm(dx,1.3,2.5))","w=sm(dx,-2.8,-1.65)*(1-sm(dx,1.3,2.5))"); r("AIR=Act([(-2.3,","AIR=Act([(-2.8,"); r("(-1.95,dict(P=(0,0,.985)","(-2.15,dict(P=(0,0,.985)")
r("(.03 if n else -.0)","(.30 if 0<n<6 else .10 if n==0 else .12)"); r("(.24,(-.06,)),(.5,(-.085,)),(.9,(-.065,))","(.24,(-.035,)),(.5,(-.045,)),(.9,(-.035,))"); r("(.24,(30,)),(.5,(36,)),(.8,(27,)),(1.2,(14,))","(.24,(24,)),(.5,(25,)),(.8,(17,)),(1.2,(8,))")
# ------- 1500 m
r("(.6,dict(P=(-.12,0,.62),pel=(-8,0),chest=(4,0),head=(0,0),aR=g(.10,-.14),pR=0,","(.28,dict(aR=(-.02,-.13,.20),pR=14)),(.55,dict(aR=g(.12,-.15),pR=0)),(.6,dict(P=(-.12,0,.62),pel=(-8,0),chest=(4,0),head=(0,0),")
r("aL=g(.18,.15),aR=g(.12,-.15),sL=(-10,10,36),sR=(-10,10,36))),(1.45,","aL=g(.05,.12),aR=g(.12,-.15),sL=(-10,10,36),sR=(-10,10,36))),(1.45,"); r("head=(-84,0),sL=(20,60,40),sR=(-9,8,56))),(2.6,dict(chest=(-83,0))),(4,dict(chest=(-87,0),head=(-82,0)))","head=(-95,0),sL=(20,60,40),sR=(-9,8,56))),(2.6,dict(chest=(-83,0))),(4,dict(chest=(-87,0),head=(-94,0)))")
r("aL=g(.18,.15),aR=g(.12,-.15),sL=(30,20,30)","aL=g(.05,.12),aR=g(.12,-.15),sL=(30,20,30)"); r("(1.3,dict(P=(-.44,0,.14),pel=(-46,0),chest=(-34,0),head=(-20,0)))","(1.2,dict(P=(-.44,0,.13),pel=(-44,0),chest=(-34,0),head=(-20,0)))"); r("(3.0,dict(P=(.10,0,.90),pel=(2,0),chest=(2,0),head=(2,0)))","(3.0,dict(P=(.08,0,.95),pel=(2,0),chest=(2,0),head=(2,0)))")
r("(1.2,dict(P=(0,0,.80),pel=(28,0),chest=(44,0),head=(20,0))),(2.2,dict(P=(-.14,0,.80),pel=(4,0),chest=(10,0),head=(16,0))),(3.0,dict(P=(-.06,0,.90),pel=(2,0),chest=(4,0),head=(4,0))),(5,{})],at=(W-.98,-.56),face=30)","(.8,dict(P=(.02,0,.70),pel=(46,0),chest=(70,0),head=(34,0))),(1.2,dict(P=(.0,0,.70),pel=(44,0),chest=(66,0),head=(30,0))),(2.2,dict(P=(-.14,0,.82),pel=(6,0),chest=(12,0),head=(16,0))),(3.0,dict(P=(-.04,0,.945),pel=(2,0),chest=(4,0),head=(4,0))),(5,{})],at=(W-.74,-.42),face=30)")
r("w=sm(u,.2,1.1); \n","w=sm(u,.1,.85); br_=math.sin(u*4.2)\n            for z,k_ in ((d,1.6),(e,.8)): z['Rc']=Matrix.Rotation(rad(-k_*br_),3,z['Rc']@V3((0,1,0)))@z['Rc']\n            gl=1-sm(u,1.2,1.75)\n            if gl>0: bk=Matrix.Rotation(rad(-150),3,'Z'); gp=V3((W,0,0))+bk@V3((-.86,.26,0)); gp.z=.0; palm(d,0,gp,bk@V3((-.8,.6,0)),(0,0,-1),gl*sm(u,-.2,.35),.03,.5,.2)      # he props himself up on the other hand\n")
open(p,'w').write(s); compile(s,p,'exec')
