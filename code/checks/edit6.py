W='/tmp/decathlon_work/work/'
def ed(f,*P):
    s=open(W+f).read()
    for a,b in P: assert s.count(a)==1,(f,a[:80],s.count(a)); s=s.replace(a,b)
    open(W+f,'w').write(s)
ed('film.py',
 # javelin: the recorded run-up and throw
 ("    ro=Act([(0,dict(P=(0,0,.86),pel=(12,0),chest=(22,0)","    import mocap; jc=mocap.Clip('jav',(X-1.80,FY),1.,(3.72,.10)); throw=lambda q:jc.pose(q,stand)      # a real throw (3D recording); the left foot blocks 1.8 m behind the line\n    ro=Act([(0,dict(P=(0,0,.86),pel=(12,0),chest=(22,0)"),
 ("            u=t-2; T1=1.45;","            u=t-2; T1=1.40;"),
 ("d['grip']={1:(tuple(f_),tuple(n_),1-sm(q,TR+.14,TR+.34))}","d['grip']={**d['grip'],1:(tuple(f_),tuple(n_),1-sm(q,TR+.14,TR+.34))}"),
 # discus: the recorded turn; after the release he settles on the right leg and stays in the ring
 ("    hd_=lambda q:float(act.pchip(sp.T","    import mocap; dc=mocap.Clip('disc',(X-1.10,FY),.87); throw=lambda q:dc.pose(q-TR if q<TR else .62*(1-math.exp(-(q-TR)/.62)),stand)\n    hd_=lambda q:float(act.pchip(sp.T"),
 ("d['grip']={1:(tuple(fw_(d)),tuple(dn_(d)),1-sm(q,TR,TR+.3))}","d['grip']={**d['grip'],1:(tuple(fw_(d)),tuple(dn_(d)),1-sm(q,TR,TR+.3))}"))
