W='/tmp/decathlon_work/work/'
p=W+'film.py'; s=open(p).read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
# 1500 m: sinks down with growing speed, no freeze; both stand up straight at the end and shift their weight
r("fa=Act([(0,dict(P=(0,0,.84),","fa=Act([(0,dict(P=(0,0,.965),"); r("(.28,dict(aR=(-.02,-.13,.20),pR=14)),(.55,dict(aR=g(.12,-.15),pR=0)),(.6,dict(P=(-.12,0,.62),","(.24,dict(P=(-.005,0,.955),aR=(-.02,-.13,.20),pR=14)),(.50,dict(P=(-.04,0,.875),aR=g(.12,-.15),pR=0)),(.76,dict(P=(-.16,0,.60),")
r("(1.05,dict(P=(-.42,0,.16),","(1.10,dict(P=(-.42,0,.16),")
r("(3.0,dict(P=(.08,0,.95),pel=(2,0),chest=(2,0),head=(2,0))),(5,dict(","(3.0,dict(P=(.08,0,1.0),pel=(2,0),chest=(2,0),head=(2,0))),(4.0,dict(P=(.09,.022,.998))),(5,dict(P=(.075,-.012,1.0),")
r("(3.0,dict(P=(-.04,0,.945),pel=(2,0),chest=(4,0),head=(4,0))),(5,{})","(3.0,dict(P=(-.04,0,.995),pel=(2,0),chest=(4,0),head=(4,0))),(4.0,dict(P=(-.055,-.022,.993))),(5,dict(P=(-.035,.012,.995)))")
r("arm(q,i,138+3*math.sin(u*7+i),24,44,-.2)","arm(q,i,146+3*math.sin(u*7+i),11,50,-.2)")
# stumble: flat, braking feet under a sinking body; the landing foot does not snap forward
r("ST=[(0,0,.11),","ST=[(0,0,.09),"); r("s.at(s.X,tl+(a+b)/2)+(.30 if 0<n<6 else .10 if n==0 else .12)","s.xh+1.60 if n==0 else s.at(s.X,tl+(a+b)/2)+(.10 if n<6 else .08)")
r("(.24,(-.035,)),(.5,(-.045,)),(.9,(-.035,))","(.20,(-.06,)),(.5,(-.08,)),(.9,(-.065,))")
# trailing foot lower than the knee over the bar
r("(-.05,(-.41,-.33,.05)),(.35,(-.25,-.34,.09)),(.62,(-.02,-.30,.06))","(-.05,(-.41,-.33,-.02)),(.35,(-.25,-.34,.01)),(.62,(-.02,-.30,-.01))"); r("V3((0,0,.17*k))","V3((0,0,.10*k))")
open(p,'w').write(s); compile(s,p,'exec')
