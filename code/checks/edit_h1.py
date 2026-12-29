import re
W='/tmp/decathlon_work/work/'
def patch(fn,reps):
    s=open(W+fn).read()
    for a,b in reps:
        assert s.count(a)==1,(fn,s.count(a),a[:90]); s=s.replace(a,b)
    compile(s,fn,'exec'); open(W+fn,'w').write(s)
s=open(W+'human.py').read()
def shp(n,f,sp,th):
    global s; pat=re.compile(r"(?m)^ "+n+r"=dict\(f=\(.*?\)\),sp=[\d.]+,th=\([^)]*\)\)"); assert len(pat.findall(s))==1,n; s=pat.sub(f" {n}=dict(f={f},sp={sp},th={th})",s)
shp('relax',((22,32,14),(28,38,17),(33,42,19),(37,44,20)),0.0,(32,-14,14,18))
shp('blade',((6,11,6),(8,13,7),(10,15,8),(13,17,9)),-0.15,(38,-22,12,14))
shp('open',((4,14,8),(7,17,9),(10,20,10),(14,24,12)),0.12,(26,-30,14,16))
shp('flick',((14,16,7),(20,21,9),(27,27,12),(33,31,14)),0.1,(28,-22,14,16))
shp('knee',((20,28,12),(22,30,13),(24,32,14),(26,34,15)),0.2,(20,-20,14,16))
for n,v in (('cup',.6),('disc',1.0)): s,c=re.subn(r"(?m)^( "+n+r"=dict\(f=.*?,sp=)[\d.]+",lambda m:m[1]+{'cup':'0.4','disc':'0.7'}[n],s); assert c==1
a="        # the model comes with stiff, spread hands"
new='''        # the model's hands are 22 cm long with thin finger tips: bring them to about 11 % of his height, with fingers as thick as a man's
        w_=json.load(open(MH/'rigs/default_weights.mhw'))['weights']
        for q in 'LR':
            o=h('wrist.'+q).copy(); S0=np.zeros(len(v)); D=np.zeros_like(v); hb=[b for b in w_ if b.endswith('.'+q) and b.startswith(('wrist','metacarpal','finger'))]; Jn={}
            for b in hb:
                m=re.match(r'finger(\\d)-(\\d)',b)
                if m: continue
                for i,w in w_[b]: D[i]+=w*((v[i]-o)*(HAND-1))
            for a in list(J):
                if any(a.startswith(b) for b in hb) and not a.startswith('finger'): Jn[a]=o+(J[a]-o)*HAND
            for f in range(1,6):
                e=o+(h(f'finger{f}-1.{q}')-o)*HAND
                for j in (1,2,3):
                    b=f'finger{f}-{j}.{q}'; o1=h(b); d=t(b)-o1; ln=np.linalg.norm(d); d=d/ln; al=HAND*(FLEN if f>1 else 1.); 
                    for i,w in w_.get(b,[]):
                        p=v[i]-o1; x=p.dot(d); u_=min(1.2,max(0,x/ln)); r_=HAND*(FAT[j-1]*(1-u_)+FAT[j]*u_); D[i]+=w*(e+d*x*al+(p-d*x)*r_-v[i])
                    Jn[b+'____head']=e; e=e+d*ln*al; Jn[b+'____tail']=e
            v+=D; J.update(Jn)
'''
assert s.count(a)==1; s=s.replace(a,new+a); s=s.replace("import json, numpy as np","import json, re, numpy as np",1); s=s.replace("unit=lambda a:","HAND,FLEN,FAT=.915,.96,(1.0,1.08,1.14,1.24)      # hand size, finger length, finger thickness at the knuckle, the two joints and the tip\nunit=lambda a:",1)
compile(s,'human','exec'); open(W+'human.py','w').write(s)
patch('film.py',[("hold(d,i,V3(p)-f*reach-n*gap,out,down)","hold(d,i,V3(p)-f*reach*.91-n*gap,out,down)"),("palm(d,i,p,f,n,w,r+.017,out,down,reach)","palm(d,i,p,f,n,w,r+.0155,out,down,reach)"),
 ("fw_(dd)*.085+dn_(dd)*.038","fw_(dd)*.077+dn_(dd)*.036"),("*.098+V3(z['grip'][i][1])*.036","*.089+V3(z['grip'][i][1])*.0345"),("z[0]*.092+z[1]*.031","z[0]*.084+z[1]*.029"),("+f_*.092+n_*.031","+f_*.084+n_*.029"),("+f2*.092+n2*.031","+f2*.084+n2*.029")])
patch('rig.py',[("Vector((line-.123,y+.235*s,.140))","Vector((line-.113,y+.232*s,.1165))"),("P=Vector((line-.50,y,.82+.002*breath))","P=Vector((line-.497,y,.804+.002*breath))")])
