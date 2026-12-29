W='/tmp/decathlon_work/work/'
def ed(f,*P):
    s=open(W+f).read()
    for a,b in P: assert s.count(a)==1,(f,a,s.count(a)); s=s.replace(a,b)
    open(W+f,'w').write(s)
# meas = how far each arm is a measured one: then the measured elbow is kept
ed('rig.py',("m=(SH(y)+wr)/2; d['elbow'][i]=m+(el-m).normalized()*.6\n","m=(SH(y)+wr)/2; d['elbow'][i]=m+(el-m).normalized()*.6; d['meas']=[1,1]\n"))
ed('act.py',("    d['wrist'][i]=wr; m=(sh+wr)/2; o=el-m;","    if 'meas' in d: d['meas']=[0 if q==i else v for q,v in enumerate(d['meas'])]\n    d['wrist'][i]=wr; m=(sh+wr)/2; o=el-m;"),
 ("    if G: o['grip']=G","    if 'meas' in a or 'meas' in b: o['meas']=[mixf(x,y,u) for x,y in zip(a.get('meas',(0,0)),b.get('meas',(0,0)))]\n    if G: o['grip']=G"))
ed('fit.py',("cur.append((i,{k:(v[0]+like(n,nm,k,i,v[1]),*v[1:]) for k,v in H.cand.items()}))","ms=d.get('meas',(0,0)); cur.append((i,{k:(v[0]+like(n,nm,k,i,v[1])+80*max(0,ms['LR'.index(k)])*(1-v[1]@v[1][15]),*v[1:]) for k,v in H.cand.items()}))"))
