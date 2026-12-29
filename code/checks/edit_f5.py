W='/tmp/decathlon_work/work/'
p=W+'film.py'; s=open(p).read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
# shot put: hips, trunk and foot keep turning through the delivery
r("(1.21,dict(chest=(18,7),pel=(5,4),sL=(84,34,62)))","(1.21,dict(P=(.245,0,.857),yaw=303,twist=-44,chest=(23,7),pel=(6,4),aR=G(-.125,-.04,305,46),pR=46,sL=(84,34,62)))")
# discus: leans back over the right leg a little longer, left foot lands nearer
r("yaw=648,twist=-52,pel=(4,0),chest=(6,6)","yaw=648,twist=-52,pel=(7,0),chest=(13,5)"); r("(.81,.21,","(.75,.19,",s.count("(.81,.21,"))
# javelin: the hand passes out to the right with the elbow open, the toe drags, the front foot lands in time
r("(1,(.27,-.05,.52))]); AF=track([(0,(.27,-.05,.52)),(.05,(.50,.02,.26))","(1,(.24,-.34,.40))]); AF=track([(0,(.24,-.34,.40)),(.05,(.50,-.06,.24))")
r("ER[4][2]+.64*sm(q,-.13,.05)","ER[4][2]+float(DR_(q)[0])"); r("ER[4][2]+.63,","ER[4][2]+.78,"); r("    QJ=None; off_=","    DR_=track([(-.17,(0,)),(-.11,(.20,)),(-.03,(.60,)),(0,(.74,)),(.05,(.80,))]); QJ=None; off_=")
r("QJ[1](q)-off_(q) if q<=0","QJ[1](q)-off_(q)+V3((0,-.10,.08))*math.sin(math.pi*min(1,max(0,(q-QJ[0])/(TR-QJ[0]))))**2 if q<=0"); r("(-.115,.30,-1.80,.12,-8)","(-.115,.30,-1.80,.12,-8)")
r('(-.115,(.815,)),(0,(.965,)),(.10,(.975,))','(-.115,(.835,)),(-.05,(.915,)),(0,(.975,)),(.10,(.98,))')
open(p,'w').write(s); compile(s,p,'exec')
