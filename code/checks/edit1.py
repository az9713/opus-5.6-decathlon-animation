import re
def sub(f,L):
    s=open(f).read()
    for a,b in L:
        assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
    open(f,'w').write(s)
sub('rig.py',[("    inn=.9\n    def pose(s,t,arm=1):","    inn=.9; bk=0.                                # bk 1 = out of the blocks: the arm behind goes up to shoulder height and opens (A. Eaton, M. Boling)\n    def pose(s,t,arm=1):"),
("fk_arm(d,i,-14-arm*mixf(24,54,e)*c,92-16*c,mixf(12,10,e),s.inn if c<0 else .2)","k=s.bk*max(0,c); fk_arm(d,i,-14-arm*mixf(24,54,e)*c-44*k,92-16*c-44*k,mixf(12,10,e)+20*k,s.inn if c<0 else .2*(1-k)-.3*k)")])
sub('film.py',[("s.inn=mixf(.25,.9,sm(t,.9,2.)); d=Runner.pose","s.inn=mixf(.25,.9,sm(t,.9,2.)); s.bk=1-sm(t,.8,2.2); d=Runner.pose"),
# long jump: free leg reaches out, take-off thigh hangs with the shin back, one arm goes up over the outside, the other stays in front (M. Tentoglou)
("(.05,dict(fL=(.64,.095,-.42),fR=(-.46,-.07,-.755))),(.10,dict(pel=(-2,0),chest=(-8,0),head=(-7,0),fL=(.79,.10,-.43),fR=(-.54,-.09,-.63),sL=(-38,40,26),sR=(138,36,16))),",
 "(.05,dict(fL=(.66,.095,-.42),fR=(-.47,-.07,-.70),sL=(-66,56,48),sR=(88,62,14))),(.10,dict(pel=(-2,0),chest=(-6,0),head=(-7,0),fL=(.80,.10,-.37),fR=(-.50,-.09,-.55),sL=(-104,44,58),sR=(92,40,16))),(.145,dict(pel=(-4,0),chest=(-9,0),fL=(.72,.10,-.50),fR=(-.47,-.10,-.52),sL=(-158,34,36),sR=(100,30,18))),"),
("sL=(44,28,40),sR=(166,18,18)","sL=(-190,28,26),sR=(128,24,22)"),("sL=(148,20,26),sR=(176,12,14)","sL=(-196,20,22),sR=(172,14,16)"),("sL=(168,14,22),sR=(180,16,16)","sL=(-192,14,22),sR=(180,16,16)"),("sL=(158,18,20),sR=(142,14,30)","sL=(-202,18,20),sR=(142,14,30)"),("sL=(112,12,16),sR=(70,14,40)","sL=(-248,12,16),sR=(70,14,40)"),("sL=(62,10,18),sR=(34,14,34)))])\n    raw=","sL=(-298,10,18),sR=(34,14,34)))])\n    raw="),
# high jump: the lead shin swings out (H. Kerr)
("fL=(-.15,.10,-.919),fR=(.33,-.11,-.42)","fL=(-.15,.10,-.919),fR=(.41,-.11,-.44)"),("fL=(-.32,.11,-.872),fR=(.20,-.13,-.50)","fL=(-.32,.11,-.872),fR=(.32,-.13,-.56)"),
# vault: top arm straight at the plant (Volkov, Duplantis); after letting go the arm hangs, then folds up
("LEN=lambda q:float(np.interp(q,(0,.60,.80,1.0,1.2),(.60,.60,.57,.52,.46)))","LEN=lambda q:float(np.interp(q,(-.30,-.09,-.045,.60,.80,1.0,1.2),(.62,.645,.60,.60,.57,.52,.46)))"),
("sL=(8,114,30),sR=(70,86,20)","sL=(8,114,30),sR=(104,34,16)"),("sL=(-6,118,38),sR=(8,112,34)","sL=(-6,118,38),sR=(66,52,24)"),
("AR_=track([(0,(-.555,-.10,.03)),(.35,(-.42,-.20,.20))","AR_=track([(0,(-.525,-.13,-.075)),(.35,(-.42,-.20,.17))")])
sub('fit.py',[("d=q['d']; H.grip=","d=q['d']; H.now=(n,i); H.grip="),("cur.append((i,{k:v for k,v in H.cand.items()}))","cur.append((i,{k:(v[0]+like(n,nm,k,i,v[1]),*v[1:]) for k,v in H.cand.items()}))"),
("for n in sys.argv[1:]:\n","""# where top athletes carry the elbow (chest frame: forward, left, up): scene, side -> pictures, direction, weight
LIKE={('s03','R'):[(1,115,(-.25,-.85,-.45),5.)],('s09','R'):[(50,99,(0,-.35,-1),2.)]}
def like(n,nm,k,i,dr):
    c=0
    for a,b,v,w in LIKE.get((n,k),[]) if nm=='Hero' else []:
        r=min(1,max(0,(i-a+3)/6),max(0,(b-i)/6)) if a>1 else min(1,max(0,(b-i)/6)); c=c+w*r*(1-dr@unit(np.array(v)))
    return c
for n in sys.argv[1:]:
""")])
