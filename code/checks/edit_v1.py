p='/tmp/decathlon_work/work/film.py'; s=open(p).read()
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r("vR=V3((1.45,0,2.27))","vR=V3((1.62,0,2.60))")
# the camera rises with him to the height of the bar, so the gap above it can be seen
r("X-2.2+4.6*sm(q,.55,1.65),sm(q,-.2,.5)),FY-6.4-1.0*sm(q,-.2,.5),1.0+1.3*sm(q,.2,1.6))","X-2.2+6.2*sm(q,.55,1.75),sm(q,-.2,.5)),FY-6.4-1.0*sm(q,-.2,.5)+1.2*sm(q,.8,1.75),1.0+.9*sm(q,.2,1.1)+3.45*sm(q,.75,1.75))")
# elbows high and hands at the chest until he is past the bar, chest hollow, then the arms open to the sides
r("(2.15,dict(pel=(30,0),chest=(52,0),head=(30,0),fL=(.26,.11,-.80),fR=(.20,-.11,-.82),sL=(30,84,44),sR=(36,80,44)))","(2.15,dict(pel=(34,0),chest=(44,0),head=(26,0),fL=(.30,.11,-.79),fR=(.24,-.11,-.81),sL=(136,66,52),sR=(128,74,52)))")
r("(2.38,dict(pel=(-8,0),chest=(-2,0),head=(6,0),fL=(.20,.12,-.78),fR=(.28,-.12,-.74),sL=(64,50,54),sR=(70,46,54)))","(2.38,dict(pel=(-4,0),chest=(-14,0),head=(4,0),fL=(.20,.12,-.78),fR=(.28,-.12,-.74),sL=(164,22,30),sR=(156,30,30)))")
r("sL=(-8,112,50),sR=(-4,112,50)","sL=(70,134,84),sR=(64,134,84)")
r("sL=(96,28,62),sR=(96,28,62)))])","sL=(128,26,46),sR=(122,30,46)))])")
# waiting with the javelin: it lies in the hand where the hand really is
r("p=h+d['Rc']@V3((-.02,-.17,.10))","p=h+d['Rc']@V3((-.02,-.17,.10))+V3((.06,-.02,.04))"); r("gap=.031,out=1.3,down=.6,reach=.092)","gap=.031,out=.3,down=2.5,reach=.092)"); r("reach=.092); aimj(p,jx);","reach=.092); jf=jfing(jx,jn); jf=(jf-jn*jf.dot(jn)).normalized(); aimj(d['wrist'][1]+jf*.084+jn*.029,jx);")
r("S.light(h,(2.6,-2,1),k=140,r=420); S.shoot(h+V3((1.9-.12*t,-1.35,.02)),h+V3((.02,-.04,0)),100,","S.light(h,(2.4,2.2,1),k=140,r=420); S.shoot(h+V3((2.05-.12*t,1.05,.04)),h+V3((.02,-.06,.03)),92,")
open(p,'w').write(s); compile(s,p,'exec')
