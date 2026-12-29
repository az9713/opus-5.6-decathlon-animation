W='/tmp/decathlon_work/work/'
p=W+'film.py'; s=open(p).read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
# the leg swing must not disturb the way of the centre of mass
r("def freeleg(pose,i,q0,q1,keys):","def freeleg(pose,i,q0,q1,keys,way=None):")
r("    return lambda q:pose(q) if not q0<q<q1 else swing(pose(q),i,*map(float,act.pchip(T,V,q)))","    leg_=lambda q:swing(pose(q),i,*map(float,act.pchip(T,V,q)))\n    return lambda q:pose(q) if not q0<q<q1 else put(leg_(q),way(q),(i,1-i)) if way else leg_(q)")
r("(-.045,63,104),(-.02,82,90)])","(-.045,63,104),(-.02,82,90)],path)"); r("(-.045,56,104),(-.02,68,92)])","(-.045,56,104),(-.02,68,92)],path)")
r("dip=lambda q:.055*","dip=lambda q:.035*"); r("(0,dict(P=(.45,0,1.03),pel=(1,0)","(0,dict(P=(.46,0,1.052),pel=(1,0)"); r("(0,dict(P=(.30,0,1.055),pel=(2,0)","(0,dict(P=(.31,0,1.062),pel=(2,0)")
r("fL=(.86,.10,-.09),fR=(.83,-.11,-.17)","fL=(.87,.10,-.04),fR=(.85,-.11,-.11)"); r("fL=(.80,.10,-.32),fR=(.76,-.11,-.37)","fL=(.82,.10,-.27),fR=(.79,-.11,-.32)")
r("k[4]*.12,0))","k[4]*.12*wide,0))"); r("(1.3,0,1.9),1.30,0.,1.7)","(1.2,0,1.6),1.15,0.,2.6)")
# pole vault
r('.70,.82]; TWA','.70,.82,.92,1.08]; TWA')
r('chest=(100,0),head=(84,0)','chest=(100,0),head=(68,0)'); r('chest=(52,0),head=(40,0)','chest=(52,0),head=(30,0)'); r('vR=V3((1.45,0,2.15))','vR=V3((1.45,0,2.27))')
r("(.32,(-2.06,.05,1.77)),(.52,(-1.56,.14,2.22)),(.72,(-1.20,.20,2.88))","(.32,(-2.06,.11,1.77)),(.52,(-1.56,.225,2.22)),(.72,(-1.20,.235,2.88))")
r("sL=(6,116,32),sR=(18,108,28)","sL=(-6,118,38),sR=(8,112,34)")
r("sL=(24,112,46),sR=(30,112,46))),","sL=(-22,122,50),sR=(-18,122,50))),(2.05,dict(head=(50,0),sL=(-8,112,50),sR=(-4,112,50))),")
r("REST=.91;","REST=.875;"); r("GAP=.52;","GAP=.54;"); r("TWA=[0,-14,-26,-26,-10,-8,-14,0,0,-14,-16,-12,0]","TWA=[0,-20,-36,-32,-8,-4,-20,-12,-6,-16,-22,-12,8,8,0]")
r('TWP=[0,0,0,0,0,0,0,0,0,6,10,8,0]','TWP=[0,0,0,0,0,0,0,0,2,7,12,10,3,2,0]')
open(p,'w').write(s); compile(s,p,'exec')
