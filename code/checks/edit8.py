N='/tmp/decathlon_work/'
def ed(f,*P):
    s=open(N+f).read()
    for a,b in P: assert s.count(a)==1,(f,a[:80],s.count(a)); s=s.replace(a,b)
    open(N+f,'w').write(s)
ed('nine/clip.py',("ca=1,sa=2)","ca=1,sa=2,r1=20)"))
ed('nine/mkclip.py',("l2=g('ls')-g('rs'); l2=","f2=(g('man')+g('xi')-g('c7')-g('t10')); l2=np.cross(up,f2); l2="))
ed('work/mocap.py',("    def pose(s,q,stand","    def hand(s,q,k='R'):\n        \"where the recorded fingers point and where the palm looks\"\n        u=max(0,min(s.n-1.001,s.k0+q*60)); j=int(u); w=u-j; return tuple(Vector(s.C[a+k][j]*(1-w)+s.C[a+k][j+1]*w).normalized() for a in ('fi','pa'))\n    def pose(s,q,stand"))
s=open(N+'work/film.py').read(); a=s.index("    def whip(q):\n"); b=s.index("    def f(t):",a); old=s[a:b]
new='''    def whip(q):
        "the recorded palm; the javelin lies across it, 28 degrees off the line of the fingers (measured), until it leaves"
        f1,n1=jc.hand(q); n0=(n1-D*n1.dot(D)).normalized(); F0=n0.cross(-D); f0=F0*math.sin(rad(28))-D*math.cos(rad(28)); b=sm(q,TR-.01,TR+.05); return f0.lerp(f1,b).normalized(),n0.lerp(n1,b).normalized()
'''
s=s[:a]+new+s[b:]; open(N+'work/film.py','w').write(s)
