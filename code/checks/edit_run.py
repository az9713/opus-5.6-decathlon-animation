p='/tmp/decathlon/rig.py'; s=open(p).read()
a=s.index("    def beta(s,t): return"); b=s.index("    def pose(s,t,arm=1):")
s=s[:a]+'''    REACH=.86                                    # metres the body travels over one planted foot
    def beta(s,t): return max(.15,min(.40,s.REACH*s.cad(t)/max(.5,s.speed(t))))
    # the free leg from toe-off (0) to landing (1): time, thigh angle (forward +), knee angle; sprint, 1500 m pace, jog
    LEG=[(1.,[(0,-23,156),(.12,-20,118),(.25,-6,72),(.40,26,44),(.55,54,54),(.68,65,86),(.80,58,122),(.90,43,148),(1,30,153)]),(.5,[(0,-24,158),(.12,-21,122),(.25,-9,86),(.40,14,66),(.55,38,72),(.69,51,98),(.82,46,130),(.92,34,150),(1,26,155)]),(0.,[(0,-20,158),(.14,-16,126),(.28,-4,102),(.44,12,94),(.60,26,102),(.75,30,126),(.90,24,150),(1,20,156)])]
    def leg(s,u,e):
        "ankle seen from the hip joint, and heel lift"
        L=s.LEG; e=max(0,min(1,e)); (e1,A),(e0,B)=(L[0],L[1]) if e>=.5 else (L[1],L[2]); w=(e-e0)/(e1-e0); f=lambda K:spline([(k[0],k[1],k[2],0) for k in K],u); q=[mixf(y,x,w) for x,y in zip(f(A),f(B))]; th,kn=q[0],min(176,q[1]); ph=180-kn-th
        return THIGH*math.sin(rad(th))-SHIN*math.sin(rad(ph)),-THIGH*math.cos(rad(th))-SHIN*math.cos(rad(ph)),ph+mixf(16,-4,sm(u,0,.5))
    def height(s,t): e=s.effort(t); return mixf(.955,.988,min(1,e*2))-mixf(.026,.020,e)*math.cos(4*math.pi*(s.at(s.F,t)-s.beta(t)/2))
    def hipat(s,t): return Vector((s.at(s.X,t),0,s.height(t)-.04))
    def stance(s,ev,t):
        "planted foot: lands on the forefoot, sinks to the heel, rolls off over the ball; the heel comes up as far as the leg needs"
        u=max(0,min(1,(t-ev[0])/(ev[1]-ev[0]))); e=s.effort(t); p=4+mixf(3,13,e)*(1-sm(u,0,.32))+mixf(42,54,e)*sm(u,.45,1); h=s.hipat(t)
        for q in range(70):
            a=Vector((ev[2],0,.017+.018*sm(p,15,55)))+foot_off(p)
            if (a-h).length<=.886: break
            p+=1
        return a,p
    def foot(s,i,t):
        y=Vector((0,s.y+(.045 if i==0 else -.045),0))
        for k,ev in enumerate(s.ev[i][:-1]):
            nx=s.ev[i][k+1]
            if ev[0]<=t<ev[1]: a,p=s.stance(ev,t); return a+y,p,ev[2]
            if ev[1]<=t<nx[0]:
                u=(t-ev[1])/(nx[0]-ev[1]); F=lambda w,T:(lambda r:(s.hipat(T)+Vector((r[0],0,r[1])),r[2]))(s.leg(w,s.effort(T))); a,p=F(u,t); a0,p0=s.stance(ev,ev[1]); a1,p1=s.stance(nx,nx[0]); r0,q0=F(0,ev[1]); r1,q1=F(1,nx[0]); w0,w1=max(0,1-u/.55)**2*(1+2*u/.55),max(0,(u-.55)/.45)**2*(3-2*(u-.55)/.45)
                return a+(a0-r0)*w0+(a1-r1)*w1+y,p+(p0-q0)*w0+(p1-q1)*w1,None
'''+s[b:]
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
r("P=Vector((x,s.y,mixf(.915,.925,e)-mixf(.028,.022,e)*math.cos(4*math.pi*(f-mid))))","P=Vector((x,s.y,s.height(t)))")
r("s.at(s.X,(td+to)/2)-.05","s.at(s.X,(td+to)/2)-.04")
open(p,'w').write(s)
