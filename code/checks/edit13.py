N='/tmp/decathlon_work/work/'
s=open(N+'rig.py').read()
a="""                    for q in range(60):
                        p+=1; a=Vector((pl,a.y,.017+.018*sm(p,15,55)))+foot_off(p)
                        if (a-hip).length<=.893: break
"""; assert s.count(a)==1
s=s.replace(a,"""                    p0,a0=p,a
                    for q in range(60):
                        p+=1; a=Vector((pl,a.y,.017+.018*sm(p,15,55)))+foot_off(p)
                        if (a-hip).length<=.893 or p>=88: break
                    if (a-hip).length>.893: p=max(p0,min(p,88)); a=hip+(a-hip)*(.893/(a-hip).length); pl=None      # out of reach: the toe has left the ground
""")
open(N+'rig.py','w').write(s)
s=open(N+'film.py').read()
for a,b in (("sL=(-104,44,58),sR=(92,40,16)","sL=(-104,64,46),sR=(92,40,16)"),("sL=(-158,34,36),sR=(100,30,18)","sL=(-156,52,34),sR=(100,30,18)")):
    assert s.count(a)==1,a; s=s.replace(a,b)
open(N+'film.py','w').write(s)
