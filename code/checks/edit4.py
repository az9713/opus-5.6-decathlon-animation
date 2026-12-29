p='/tmp/decathlon_work/work/rig.py'; s=open(p).read()
old=s[s.index("            c=l*(1-2*i); k=s.bk*max(0,c); fk_arm("):s.index("        d['hands']=[{s.hand:1},{s.hand:1}]")]
new="            c=l*(1-2*i); s.swing(d,i,f,b,e) if s.real else fk_arm(d,i,-14-arm*mixf(24,54,e)*c,92-16*c,mixf(12,10,e),s.inn if c<0 else .2)\n"
s=s.replace(old,new)
a="    def pose(s,t,arm=1):\n        e=s.effort(t); f=s.at(s.F,t)"
assert s.count(a)==1
s=s.replace(a,'''    real=True; ARMS=None
    def swing(s,d,i,f,b,e):
        """arm swing measured on real athletes with 3D cameras (AthleticsPose, Suzuki et al. 2025, CC BY-NC-SA 4.0), see arms.json"""
        if Runner.ARMS is None: Runner.ARMS=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'arms.json')))
        ph=(f+(0 if i==0 else .5)-(b+(1-b)*.68))%1*40; j=int(ph)%40; w=ph-int(ph); q=sm(e,.45,1); T=lambda k:[mixf(mixf(s.ARMS['running'][j][k+c],s.ARMS['running'][(j+1)%40][k+c],w),mixf(s.ARMS['sprint'][j][k+c],s.ARMS['sprint'][(j+1)%40][k+c],w),q) for c in range(3)]
        y=1-2*i; Rc=d['Rc']; up0=((d['Rp']@Vector((0,0,1))).lerp(Rc@Vector((0,0,1)),.5)).normalized(); SH=lambda z:d['P']+up0*TORSO-Rc@Vector((0,0,1))*.25+Rc@Vector((0,.198*z,.168)); up=((SH(1)+SH(-1))/2-(d['P']+d['Rp']@Vector((0,0,-.04)))).normalized(); l=SH(1)-SH(-1); l=(l-up*l.dot(up)).normalized(); fw=l.cross(up); D=lambda v:(fw*v[0]+l*(v[1]*y)+up*v[2]).normalized()
        el=SH(y)+D(T(0))*UPARM; wr=el+D(T(3))*FOREARM; d['wrist'][i]=wr; m=(SH(y)+wr)/2; d['elbow'][i]=m+(el-m).normalized()*.6
'''+a)
head=s.split('\n',12); 
if 'import json' not in s: s=s.replace('import math','import json,os,math',1)
open(p,'w').write(s)
