exec(open('/tmp/decathlon_work/nine/edit1.py').read().split("sub('rig.py'")[0])
s=open('film.py').read(); print(s.count("V3((-.50,.42,.75))")); s=s.replace("V3((-.50,.42,.75))","V3((-.50,.80,.55))"); open('film.py','w').write(s)
sub('film.py',[("neck=lambda d:shoulder_mid(d)+d['Rc']@V3((.065,-.112,.055))","neck=lambda d:shoulder_mid(d)+d['Rc']@V3((.065,-.122,.058))")])
sub('fit.py',[("(.3,-.85,-.45),40.)","(.1,-.85,-.5),40.)")]); sub('rig.py',[("*c-44*k","*c-60*k")])
