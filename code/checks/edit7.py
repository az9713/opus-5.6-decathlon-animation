N='/tmp/decathlon_work/'
def ed(f,*P):
    s=open(N+f).read()
    for a,b in P: assert s.count(a)==1,(f,a[:80],s.count(a)); s=s.replace(a,b)
    open(N+f,'w').write(s)
ed('nine/mo.py',("(30,190),0)","(97,190),0)"),("(40,130),0)","(49,120),0)"),("for f in sorted(glob.glob(D+e+'/*/*.npy')):\n","for f in sorted(glob.glob(D+e+'/*/*.npy')):\n            if any(z in f for z in USED): continue\n"),("def refs(ev,step=2):","USED=('discus/S00/20250125_01','javelin/S03/20250125_06') if __import__('os').environ.get('HOLD') else ()      # recordings that drive the film are never used to judge it\ndef refs(ev,step=2):"))
# an almost straight elbow has no measurable direction: there the smooth solution decides
ed('work/mocap.py',("d['grip'][i]=(tuple(g('fi'+k))","d['meas'][i]=sm(math.degrees(Vector(g('ua'+k)).angle(Vector(g('fa'+k)))),14,40); d['grip'][i]=(tuple(g('fi'+k))"))
