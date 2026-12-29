N='/tmp/decathlon_work/'
s=open(N+'work/film.py').read()
for a,b in (("w=sm(dx,-2.8,-1.65)*(1-sm(dx,1.3,2.5))\n        if w<=0: return d\n        e=turn(s.AIR","w=sm(dx,-2.8,-1.65)*(1-sm(dx,1.5,3.2))\n        if w<=0: return d\n        e=turn(s.AIR"),
 ("(2.5,dict(pel=(9,0),chest=(14,0)))])\n","(2.5,dict(P=(0,0,.985),pel=(9,0),chest=(14,0)))])\n"),
 ("sm(dx,-1.5,-.9)*(1-sm(dx,.7,1.3)) if i==0 else sm(dx,-1.3,-.7)*(1-sm(dx,.7,1.3))","sm(dx,-2.7,-1.1)*(1-sm(dx,.7,1.4)) if i==0 else sm(dx,-1.75,-.5)*(1-sm(dx,1.0,2.4))")):
    assert s.count(a)==1,a[:60]; s=s.replace(a,b)
open(N+'work/film.py','w').write(s)
