"""held-out athletes: first detector on the cut-out, two-detector consensus, then best moment + camera over the WHOLE movement. Control: the same photo against the nine other events."""
import sys; sys.argv=['x']; exec(open('/tmp/decathlon_work/nine/g2.py').read().split("if __name__")[0])
import os; sys.path.insert(0,X+'nine')
PK=[0,1,2,3,4,5,7,8,11,14,22,25,26,27,28,29,30,31,32,38,40,43,45,47,48,51,52,54,55,56,57,58,59,68,70,73,75,76,79,80,81,82,83]
P=pickle.load(open(X+'hold/people.pkl','rb'))
if not os.path.exists(X+'mp/hold.pkl'):
    from measure import det1; from PIL import Image; H={}
    for n in PK:
        f,i,K,Cf=P[n]; im=Image.open(X+f'hold/{f}.jpg').convert('RGB'); q=K[Cf>.5]; m=(q.min(0)+q.max(0))/2; r=np.ptp(q,axis=0).max()*.75+10; c=im.crop([int(m[0]-r),int(m[1]-r),int(m[0]+r),int(m[1]+r)]).resize((640,640)); d=det1(c,0)
        if d is None: print(n,'first detector sees nobody'); continue
        p=d[0]*(2*r/640)+m-r
        if np.median(np.linalg.norm(p[MP]-K,axis=1))>.25*np.ptp(q,axis=0).max(): print(n,'detectors look at different people')
        H[n]=(f,np.array(im),p,d[1],K,Cf)
    pickle.dump(H,open(X+'mp/hold.pkl','wb'))
H=pickle.load(open(X+'mp/hold.pkl','rb'))
RG={'s01':(50,312),'s02':(1,215),'s03':(1,264),'s04':(48,200),'s05':(10,240),'s06':(10,288),'s07':(1,240),'s08':(97,310),'s09':(40,264),'s10':(1,340)}
JJ={s:np.load(X+f'mp/j_{s}.npy') for s in RG}; own=[]; ctl=[]; bs=[]; O={}
for n,(f,a,p,v,K,Cf) in H.items():
    s=f[:3]; V,l,ar=consensus(p[MP],v[MP],K,Cf); b=fit2(V,JJ[s],RG[s],s in MIR)
    if b is None: print(n,f,'too few limbs both agree on'); continue
    d=degs(b); own+=d.values(); O[n]=b; me=np.mean(list(d.values())); cs=[]
    for z in RG:
        if z==s or {s,z}<={'s01','s05','s10','s06'}: continue
        e=degs(fit2(V,JJ[z],RG[z],z in MIR)); cs.append((np.mean(list(e.values())),z)); ctl+=e.values()
    bs.append(me<min(cs)[0]); print(f'{n:3d} {f:22s} p{b[1]:3d} limbs {len(d)} mean {me:3.0f}   best wrong event {min(cs)[0]:3.0f} {min(cs)[1]}   '+'  '.join(f'{k} {x:.0f}' for k,x in d.items() if x>25))
print('OWN EVENT  ',line(own)); print('WRONG EVENT',line(ctl)); print('own event is the best match: %d of %d'%(sum(bs),len(bs))); pickle.dump(O,open(X+'mp/holdfit.pkl','wb'))
