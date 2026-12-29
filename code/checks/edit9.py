N='/tmp/decathlon_work/'
s=open(N+'nine/mkclip.py').read(); a="(('S00','01'),('S00','03'),('S02','05'),('S03','03'))"; assert a in s; open(N+'nine/mkclip.py','w').write(s.replace(a,"(('S02','01'),('S02','03'))"))
s=open(N+'work/film.py').read()
a=s.index("    TR=1.34; rel=lambda dd:shoulder(dd,1)"); b=s.index("\n",a); 
s=s[:a]+'''    # from the landing after the glide on: a real delivery (3D recording). It joins 0.55 s before the release, where both bodies differ by 12 degrees on average
    import mocap; TR=1.57; sc=mocap.Clip('shotS0201',(X+.76,FY+.08),1.,tuple(mocap_foot('shotS0201'))); VS=V3((9.4,0,7.7))
    def put_shot(q):
        "body and shot at time q"
        d=th.pose(min(q,1.06)); p=neck(d); palm(d,1,p,d['Rc']@V3((-.50,.66,.62)),d['Rc']@V3((.15,.80,.58)),1,.075,1.5,.3,.14); w=sm(q,.99,1.06)
        if w<=0: return d,p
        e=sc.pose(q-TR,stand); f_,n_=sc.hand(q-TR); b_=e['wrist'][1]+f_*.084+n_*.075; e['fyaw']=tuple(y+2*math.pi*round((z-y)/2/math.pi) for y,z in zip(e['fyaw'],d['fyaw'])); return mix(d,e,w),p.lerp(b_,w)'''+s[b:]
a=s.index("            q=(t-3)*.72; d=th.pose(q);"); b=s.index("            r2=sm(q,TR,TR+.06); hshape(d,1,cup=1-r2",a)
s=s[:a]+'''            q=(t-3)*.78; d,p=put_shot(q)
            if q>TR: s_=q-TR; p=put_shot(TR)[1]+V3((9.4*s_,0,7.7*s_-4.905*s_*s_))
            ball.location=p
'''+s[b:]
s=s.replace("def scene(sec):","def mocap_foot(n):\n    \"ball of the left foot at the release\"\n    import mocap; c=mocap.Clip(n); return c.C['bxL'][c.k0][:2]\ndef scene(sec):",1)
open(N+'work/film.py','w').write(s)
