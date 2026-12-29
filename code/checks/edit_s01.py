p='/tmp/decathlon/film.py'; s=open(p).read()
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
r("@scene(13)\ndef s01():",'''class Starter(Runner):
    """Out of the blocks. w = seconds after the first movement. The left (front) foot stays on its block until .36 s, the right one until .18 s; the speed only grows while a foot pushes."""
    ST=[(1,.43,.61),(0,.675,.835),(1,.895,1.04),(0,1.10,1.235),(1,1.30,1.425),(0,1.495,1.61),(1,1.685,1.795),(0,1.875,1.98),(1,2.065,2.165),(0,2.255,2.35)]      # foot, lands, leaves
    VV=[3.5,4.45,5.25,5.9,6.45,6.9,7.3,7.65,7.95,8.2,8.4]; OFF=[-.22,-.17,-.13,-.10,-.08,-.07,-.06,-.05,-.05,-.04]
    BL=.05                                      # the blocks hold the feet a little above the track
    def __init__(s,line,y,k=1.):
        k=1/k; st=[(f,a*k,b*k) for f,a,b in s.ST]; s.t1,s.t2=.18*k,.36*k
        def v(t):
            if t<=0: return 0.
            if t<s.t2: return s.VV[0]/k*(t/s.t2)**1.25
            o=s.VV[0]
            for (_,a,b),q in zip(st,s.VV[1:]):
                if t<a: return o/k
                if t<b: return (o+(q-o)*(t-a)/(b-a))/k
                o=q
            return o/k
        super().__init__(line-.50,0,v,lambda t:2.4,lambda t:1.,2.4,y); s.line=line; T0=s.T0-1; ev=[[(T0,s.t2,line-.62)],[(T0,s.t1,line-1.02)]]; K=[(T0,-.02),(0,-.02),(s.t2,.30)]
        for n,((f,a,b),o) in enumerate(zip(st,s.OFF)): ev[f].append((a,b,s.at(s.X,(a+b)/2)-o*0+(-o*.0)+o*-1*0+(.0)+(-.0)+(o*1.))); K.append((a,.5+.5*n))
        for f in (0,1): ev[f].append((9,9.1,99.))
        s.ev=ev; N=len(s.F); s.F=list(np.interp([s.T0+i/s.HZ for i in range(N)],*zip(*K))); s.Hz=track([(-1,(.80,)),(0,(.80,)),(.18*k,(.812,)),(.36*k,(.84,)),(.52*k,(.848,)),(.755*k,(.868,)),(.97*k,(.888,)),(1.17*k,(.905,)),(1.36*k,(.92,)),(1.55*k,(.934,)),(1.93*k,(.955,)),(2.4*k,(.97,))]); s.k=k
    def beta(s,t): return .30
    def height(s,t): return float(s.Hz(t)[0])-.014*sm(t,.4,1.2)*math.cos(4*math.pi*(s.at(s.F,t)-.14))
    def stance(s,ev,t):
        if ev[0]>-1: return Runner.stance(s,ev,t)
        h=s.hipat(t); i=ev[2]<s.line-.8; p=58 if i else 34; e=ev[1]; p=mixf(p,74 if i else 62,sm(t,e*.35,e))
        for q in range(40):
            a=V3((ev[2],0,s.BL))+foot_off(p)
            if (a-h).length<=.886: break
            p+=1
        return a,p
    def pose(s,t):
        d=Runner.pose(s,t); set_=set_position(s.line,s.y,53)
        for i in (0,1):                              # in the blocks the feet stand 9 cm left and right of the middle
            q=.045*(1-2*i)*(1-sm(t,(s.t2,s.t1)[i],.6*s.k)); d['ankle'][i]=d['ankle'][i]+V3((0,q,0)); d['knee'][i]=d['knee'][i]+V3((0,q,0))
        L=float(s.LN(t/s.k)[0]); o=lean(d,L); m=mix(set_,o,sm(t,.03,.30*s.k))
        for k in ('ankle','knee','pitch'): m[k]=[*d[k]]
        m['P']=d['P']; m['plant']=d['plant']; m['Rh']=rot(float(s.HD(t/s.k)[0]),0)
        for i in (0,1):
            h=m['P']+m['Rp']@V3((0,.09*(1-2*i),-.04)); q=m['ankle'][i]-h
            if q.length>.895: m['ankle'][i]=h+q*(.895/q.length)
        return m
    LN=staticmethod(track([(0,(40,)),(.36,(40,)),(.8,(38,)),(1.3,(30,)),(1.85,(20,)),(2.4,(14,))])); HD=staticmethod(track([(0,(53,)),(.36,(40,)),(.9,(34,)),(1.4,(24,)),(1.9,(14,)),(2.4,(8,))]))
@scene(13)
def s01():''')
r("s.at(s.X,(a+b)/2)-o*0+(-o*.0)+o*-1*0+(.0)+(-.0)+(o*1.)))","s.at(s.X,(a+b)/2)-.04-o))")
r("acc=lambda t:1.2+7.6*(1-math.exp(-max(0,t)/.75)); go=lambda yy,s:run(.35,.62,lambda t:acc(t)*s,2.15,.95,3,yy); G=[go(0,1.03)]+[go(yy,1-.02*i) for i,(_,yy) in enumerate(Rv)]","G=[Starter(.62,0,1.)]+[Starter(.62,yy,.975-.015*i) for i,(_,yy) in enumerate(Rv)]")
r("w=max(0,u-.12-.03*i); d=lean(q.pose(w),44*(1-sm(w,.0,2.0))); d['P'].z-=.10*(1-sm(w,.1,.9)); d=mix(set_position(.62,yy,53),d,sm(w,0,.34)); R.show","d=q.pose(max(0,u-.12-.02*i)); R.show")
r("u=t-3; g0=set_position(.62,0,53); L=[]","u=t-3; L=[]")
open(p,'w').write(s)
# set position: arms nearly straight, head hanging in line with the back
p='/tmp/decathlon/rig.py'; s=open(p).read(); print(s.count("Rh=rot(look,0)"))
