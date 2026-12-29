W='/tmp/decathlon_work/work/'
p=W+'film.py'; s=open(p).read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
r("BARS=[]\n",'''BARS=[]
def legang(d,i):
    "thigh angle (forward +, from straight down) and knee bend in degrees, for somebody who runs along +x"
    h=d['P']+d['Rp']@V3((0,.09*(1-2*i),-.04)); a=d['ankle'][i]; k=act.bend2(h,a,d['knee'][i],act.THIGH,act.SHIN); t=k-h; u=a-k; w=math.degrees(math.atan2(t.x,-t.z)); return w,w-math.degrees(math.atan2(u.x,-u.z))
def swing(d,i,th,kn):
    "free leg from its two angles: it can never stop or pump the way a foot path can"
    h=d['P']+d['Rp']@V3((0,.09*(1-2*i),-.04)); D_=lambda w:V3((math.sin(rad(w)),0,-math.cos(rad(w)))); k=h+D_(th)*act.THIGH; o=dict(d); o['ankle']=[*d['ankle']]; o['knee']=[*d['knee']]; o['ankle'][i]=k+D_(th-kn)*act.SHIN; o['knee'][i]=h+D_(th)*.8; return o
def freeleg(pose,i,q0,q1,keys):
    "between q0 and q1 leg i goes through the angle keys (q, thigh, knee); both ends join the old movement with its own speed"
    e=.008; K=[(q,*legang(pose(q),i)) for q in (q0-e,q0)]+list(keys)+[(q,*legang(pose(q),i)) for q in (q1,q1+e)]; T=[k[0] for k in K]; V=[k[1:] for k in K]
    return lambda q:pose(q) if not q0<q<q1 else swing(pose(q),i,*map(float,act.pchip(T,V,q)))
''')
r("    def crater(e):","    jump=freeleg(jump,0,-.215,-.004,[(-.17,-4,104),(-.14,0,112),(TD,14,118),(-.075,38,114),(-.045,63,104),(-.02,82,90)])\n    def crater(e):")
r("    # where the top hand is:","    jump=freeleg(jump,1,-.215,-.004,[(-.17,-4,104),(-.14,0,112),(TD,14,118),(-.075,36,114),(-.045,56,104),(-.02,68,92)])\n    # where the top hand is:")
r("+V3((.12,0,-.02))*sm(q,-.50,-.36)*(1-sm(q,-.17,-.06))","")
r("GAP=.46;","GAP=.52;")
r("    # where the top hand is:",'''    jr=jump; TWQ=[-.50,-.38,-.30,-.22,-.12,-.03,.10,.22,.34,.46,.58,.70,.82]; TWA=[0,-14,-26,-26,-10,-8,-14,0,0,-14,-16,-12,0]; TWP=[0,0,0,0,0,0,0,0,0,6,10,8,0]
    def jump(q):
        "the chest turns so that the lower hand reaches the pole"
        d=dict(jr(q)); d['Rc']=d['Rc']@Matrix.Rotation(rad(float(np.interp(q,TWQ,TWA))),3,'Z')@Matrix.Rotation(rad(float(np.interp(q,TWQ,TWP))),3,'Y'); return d
    # where the top hand is:''')
import os
open(p,'w').write(s); compile(s,p,'exec')
