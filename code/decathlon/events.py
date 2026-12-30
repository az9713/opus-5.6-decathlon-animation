"""Build every athlete movement -> assets/clips/*.npz.   python events.py [name ...]
Captured: 100 m start and sprint, 400 m, 1500 m, hurdles, shot, discus, javelin (AthleticsPose, 60 frames per second).
Computed: long jump, high jump, pole vault (joint angles are authored; flight path, body rotation and pole are solved)."""
import sys, math
from skin import *
from scipy.interpolate import PchipInterpolator, CubicHermiteSpline
from scipy.optimize import brentq, least_squares, differential_evolution
OUT=HERE+'/assets/clips/'; os.makedirs(OUT,exist_ok=True); LOG={}
D0=frame(np.array([0,0,-1.]),np.array([0,1.,0]))
KEYS='px pr py sf ss st hf hs ht HL HR aL aR rL rR KL KR FL FR SL SR bL bR tL tR EL ER wL wR'.split()
def Rm(ax,deg): return Rot.from_euler(ax,np.asarray(deg),degrees=True).as_matrix()
def pose(body,P):
    "anatomical angles in degrees (arrays) -> world segment rotations. Hip/shoulder flexion forward +, abduction outward +, spine flexion forward +"
    n=len(P['px']); R=np.zeros((n,len(SEG),3,3)); A=Rm('z',P['py'])@Rm('y',P['px'])@Rm('x',P['pr']); C=A@Rm('z',P['st'])@Rm('y',P['sf'])@Rm('x',P['ss']); H=C@Rm('z',P['ht'])@Rm('y',P['hf'])@Rm('x',P['hs'])
    R[:,0],R[:,1],R[:,2]=A@F0.T,C@F0.T,H@F0.T
    for q,s in (('L',1),('R',-1)):
        T=A@Rm('y',-P['H'+q])@Rm('x',s*P['a'+q])@Rm('z',s*P['r'+q]); Sh=T@Rm('y',P['K'+q]); F=Sh@Rm('y',P['F'+q])
        U=C@Rm('y',-P['S'+q])@Rm('x',s*P['b'+q])@Rm('z',s*P['t'+q]); W=U@Rm('y',-P['E'+q])
        for nm,M in (('thigh',T@D0@body.R0['thigh'+q].T),('shin',Sh@D0@body.R0['shin'+q].T),('foot',F@F0.T),('toe',F@F0.T),('uarm',U@D0@body.R0['uarm'+q].T),('farm',W@D0@body.R0['farm'+q].T),('hand',W@Rm('y',P['w'+q])@D0@body.R0['farm'+q].T)): R[:,SI[nm+q]]=M
    return R
def keyed(body,keys,t):
    "keys: [(time, {angle: value})]; an angle not named keeps its interpolated course"
    P={}
    for k in KEYS:
        kt=[(a,d[k]) for a,d in keys if k in d]
        if not kt: P[k]=np.zeros(len(t)); continue
        T,V=map(np.array,zip(*kt)); P[k]=np.interp(t,T,V) if len(T)<3 else PchipInterpolator(T,V)(np.clip(t,T[0],T[-1]))
        P[k]=gaussian_filter1d(P[k],1.2,mode='nearest')
    return pose(body,P)
def smooth(x,a,b): u=np.clip((x-a)/(b-a),0,1); return u*u*(3-2*u)
def mix(A,B,w):
    n,k=A.shape[:2]; a=Rot.from_matrix(A.reshape(-1,3,3)); b=Rot.from_matrix(B.reshape(-1,3,3)); return (a*Rot.from_rotvec((a.inv()*b).as_rotvec()*np.repeat(w,k)[:,None])).as_matrix().reshape(A.shape)
PAR=dict(chest='pelvis',head='chest',**{a+q:(b+q if b not in('pelvis','chest') else b) for q in 'LR' for a,b in (('thigh','pelvis'),('shin','thigh'),('foot','shin'),('toe','foot'),('uarm','chest'),('farm','uarm'),('hand','farm'))})
def mixj(A,B,w):
    "blend two poses joint by joint, so that knees and elbows bend only as hinges"
    out=np.zeros_like(A); out[:,0]=mix(A[:,:1],B[:,:1],w)[:,0]; T=lambda M:np.swapaxes(M,1,2)
    for k in ['chest','head']+[a+q for q in 'LR' for a in ('thigh','shin','foot','toe','uarm','farm','hand')]:
        i,j=SI[k],SI[PAR[k]]; out[:,i]=out[:,j]@mix((T(A[:,j])@A[:,i])[:,None],(T(B[:,j])@B[:,i])[:,None],w)[:,0]
    return out
def drive(body,R,C,spots,iters=6,blend=7,reach=True,solid=None):
    "put the centre of mass on path C and the planted feet on their spots"
    n=len(R); R0=R.copy(); root=np.zeros((n,3)); con={q:np.zeros(n,bool) for q in 'LR'}
    for q in 'LR':
        for a,b,_ in spots[q]: con[q][a:b]=True
    for _ in range(iters):
        o=body.fk(np.zeros((n,3)),R); root=C-body.com(o)
        if reach: R=feet(root,R0,R,spots,body,n,blend)
        if solid is not None: R=unground(root,R,body,con,0,solid)
        if reach: R=ease(root,R,body,con)
    return root,toes(R,body.fk(root,R),con,body),con
def hermite(t,t0,c0,v0,t1,c1,v1): return CubicHermiteSpline([t0,t1],np.array([c0,c1]),np.array([v0,v1]))(t)
def save(name,body,root,R,con,air=None,over={},**extra):
    "write the clip and log the physics numbers of every free-flight part"
    n=len(root); o=body.fk(root,R); c=body.com(o); G_=rig_quats(body,R); air=~(con['L']|con['R']) if air is None else air
    if 'clavQ' in extra:
        for k in ('clavicle.L','shoulder01.L'): G_[k]=np.where(extra['held'][:,None,None],extra['clavQ'],G_[k])
    np.savez(OUT+name+'.npz',root=root,R=R,com=c,who=body.name,conL=con['L'],conR=con['R'],air=air,**{'G_'+k:v.astype(np.float32) for k,v in G_.items()},**{**{'o_'+k:v for k,v in o.items() if v.ndim==2},**over},**extra)
    print('%-12s %-6s %4d frames'%(name,body.name,n),flush=True)
    return o,c
def capture(name,who,path,trim=None,warp=None,turn=0,sm=.7,**kw):
    b=Body(who); x=load(MOCAP+path+'.npy',warp,sm)
    if trim: x=x[slice(*trim)]
    if turn: x=x@Rm('z',turn).T
    root,R,con,sc=retarget(x,b,sm=sm); root,R,sp=solve(root,R,con,b,**kw); return b,root,R,con,sp
def run_cycle(who,path,q='L',n=6,span=1,length=None):
    b,root,R,con,sp=capture('',who,path); r,Rn,cn,L,step=cycle(root,R,con,q,n,span,length); r[:,1]-=r[:,1].mean(); r,Rn,sp=solve(r,Rn,cn,b); r,Rn,sp=solve(r,free_arms(b,r,Rn,L,who),cn,b); Rn=free_arms(b,r,Rn,L,who+' 2'); return b,r,Rn,cn,sp,L,step
def free_arms(b,r,R,L,log=''):
    "correct the arms of one stride in the middle of a loop, then give every stride the same arms"
    a=2*L if len(R)>=4*L else L; w=slice(a-L,min(a+2*L,len(R))); Q=untangle(b,r[w],R[w],log=log)[L:2*L]; R=R.copy()
    for k in('uarm','farm','hand'):
        for q in 'LR': R[:,SI[k+q]]=Q[(np.arange(len(R))-a)%L][:,SI[k+q]]
    return R
def race(name,cast,n):
    for who,path in cast.items():
        b,r,R,con,sp,L,step=run_cycle(who,path,n=n); print('  %s %.2f m/s, stride %.2f m, %.2f strides/s'%(who,step*HZ/L,step,HZ/L)); save(f'{name}_{who}',b,r,R,con,speed=step*HZ/L)
def sprint100(): race('sprint',dict(hero='sprint/S15/20250216_10',red='sprint/S08/20250216_13',green='sprint/S14/20250216_09',gold='sprint/S22/20250216_00',teal='sprint/S15/20250216_12'),12)
def m400(): race('m400',dict(hero='sprint/S04/20250216_08',red='sprint/S23/20250216_11',green='sprint/S21/20250216_12',gold='sprint/S04/20250216_09'),12)
def m1500(): race('m1500',dict(hero='running/S19/20250215_02',red='running/S19/20250215_27',green='running/S19/20250215_10',gold='running/S19/20250215_18',teal='running/S19/20250215_34'),9)
def start():
    "block start: hands and feet stay on the ground until the athlete leaves the blocks"
    for who,path in dict(hero='sd/S04/20250216_04',red='sd/S15/20250216_01',green='sd/S14/20250216_07',gold='sd/S21/20250216_05',teal='sd/S23/20250216_01').items():
        b=Body(who); x=load(MOCAP+path+'.npy'); v=np.linalg.norm(np.gradient(x[:,0],axis=0),axis=1)*HZ; r_,R_,c_,_=retarget(x,b); k_=b.fk(r_,R_); x0=max(k_['ballL'][5,0],k_['ballR'][5,0]); f_=min(a for q in 'LR' for a,e in runs(c_[q]) if a>12 and k_['ball'+q][a,0]>x0+.25); f_=int(f_*len(x)/len(r_)); go=next(i for i in range(f_-8,-1,-1) if v[i]<.3 or i==0); x=x[max(0,go-20):]; x=np.concatenate([np.repeat(x[:1],max(0,20-go),0),x])
        root,R,con,sc=retarget(x,b); o=b.fk(root,R); n=len(root); feet={}; first=min(a for q in 'LR' for a,e in runs(con[q]) if a>12 and o['ball'+q][a,0]>max(o['ballL'][5,0],o['ballR'][5,0])+.25)
        for q in 'LR':
            c=con[q]; c[:first]=False if q else c[:first]; sp=np.linalg.norm(np.gradient(o['ball'+q],axis=0),axis=1)*HZ; feet[q]=next(i for i in range(10,first) if sp[i]>1.2)
        air=~(con['L']|con['R']); air[:max(feet.values())+1]=False
        # The captured athletes held their hands 0.2-0.3 m above the floor. Lower the hips and lean the upper body until the arms reach the line.
        w=1-smooth(np.arange(n),18,first-4); up_=[i for k_,i in SI.items() if k_[:5] not in('thigh','shin','shinL','shinR','footL','footR','toeL','toeR') and not k_.startswith(('shin','foot','toe'))]; arm=sum(np.linalg.norm(b.J[y+'L']-b.J[x+'L']) for x,y in(('sho','elb'),('elb','wri'),('wri','fing'))); ank={q:o['ankle'+q].copy() for q in 'LR'}; best=None
        def lean(th,dz):
            r=root.copy(); Q=R.copy(); hip=(o['hipL']+o['hipR'])/2; M=Rot.from_rotvec(np.outer(np.radians(th)*w,[0,1,0])).as_matrix(); r=hip+np.einsum('nij,nj->ni',M,r-hip); r[:,2]-=dz*w; Q[:,up_]=np.einsum('nij,nkjl->nkil',M,Q[:,up_]); return r,Q
        for dz,th in [(dz,th) for dz in(.07,.11,.15) for th in range(0,33)]:
            r,Q=lean(th,dz); k_=b.fk(r,Q)
            if max(k_['shoL'][3,2],k_['shoR'][3,2])<arm*.955+.02: break
        def plant(r,Q,o_):
            for q in 'LR': ww=1-smooth(np.arange(n),feet[q]-1,feet[q]+9); m=ww>0; Z=b.reach(Q.copy(),o_,q,'leg',o_['ankle'+q]+(ank[q]-o_['ankle'+q])*ww[:,None]); Q[m]=Z[m]
            return Q
        root2,R2,sp=solve(r,plant(r,Q,k_),con,b,air=air,iters=12); root2,R2,sp=solve(root2,plant(root2,R2,b.fk(root2,R2)),con,b,air=air,iters=12); R2=plant(root2,R2,b.fk(root2,R2)); o=b.fk(root2,R2); hands={}; print('  lean %d deg, shoulder %.2f m, hip %.2f m, feet leave %s'%(th,o['shoL'][3,2],o['hipL'][3,2],feet))
        for q in 'LR':                                 # fingertips on the line until the hand lifts
            z=o['fing'+q][:,2]; h=next(i for i in range(5,n) if z[i]>z[:8].mean()+.05); p=o['fing'+q][:8].mean(0); p[0]=(o['shoL'][3,0]+o['shoR'][3,0])/2-.04; p[2]=.02; w=1-smooth(np.arange(n),h-6,h+6); ih=SI['hand'+q]; dh=unit(o['fing'+q]-o['wri'+q]); g_=np.tile(unit(np.array([.25,0,-1.])),(n,1)); cr=np.cross(dh,g_); R2[:,ih]=np.einsum('nij,njk->nik',Rot.from_rotvec(unit(cr)*(np.arctan2(np.linalg.norm(cr,axis=1),(dh*g_).sum(1))*w)[:,None]).as_matrix(),R2[:,ih]); o=b.fk(root2,R2); tgt=o['wri'+q]+(p-o['fing'+q])*w[:,None]; m=w>0; Rr=b.reach(R2.copy(),o,q,'arm',tgt); R2[m]=Rr[m]; hands['hand'+q]=p
        R2=untangle(b,root2,R2,log=who); root2,R2,sp=solve(root2,plant(root2,R2,b.fk(root2,R2)),con,b,air=air,iters=12); R2=untangle(b,root2,plant(root2,R2,b.fk(root2,R2)),log=who+' 2')
        o=b.fk(root2,R2); print('  %s first step frame %d'%(who,first),{q:np.round(o['ball'+q][3],2).tolist() for q in 'LR'},'hands',np.round(hands['handL'],2)); save('start_'+who,b,root2,R2,con,air,go=20,blockL=o['ballL'][3],blockR=o['ballR'][3],line=max(hands['handL'][0],hands['handR'][0])+.05)
def hurdles():
    for who,path in dict(hero='hurdle/S18/20250215_08',red='hurdle/S18/20250215_09',green='hurdle/S18/20250215_00',teal='hurdle/S18/20250215_07').items():
        b,r,R,con,sp,L,step=hurdle_cycle(who,path); save('hurdles_'+who,b,r[:-4],R[:-4],{q:c[:-4] for q,c in con.items()},speed=step*HZ/L,hx=hurdle_cycle.hx)
HW={}
def hurdle_cycle(who,path):
    b,root,R,con,sp=capture('',who,path,warp=(20,41,HW.get(path,.88))); k=len([a for a,_ in runs(con['R']) if a>1])-1; r,Rn,cn,L,step=cycle(root,R,con,'R',4,k,9.14); r[:,1]-=r[:,1].mean(); r,Rn,sp=solve(r,Rn,cn,b); r,Rn,sp=solve(r,free_arms(b,r,Rn,L,who),cn,b); r,Rn,sp=steady(r,Rn,cn,b); Rn=free_arms(b,r,Rn,L,who+' 2'); air=~(cn['L']|cn['R']); f=[(a,e) for a,e in runs(air) if e-a>17]; o=b.fk(r,Rn); hx=[]; low=[]
    for a,e in f:                                      # best bar position under the flight: the one with most clearance
        def clear(x):
            z=9
            for i in range(a,e):
                for p,q_,rad in [('hip'+q,'knee'+q,.075) for q in 'LR']+[('knee'+q,'ankle'+q,.05) for q in 'LR']+[('ankle'+q,'tip'+q,.03) for q in 'LR']+[('hipL','hipR',.11)]:
                    P,Q=o[p][i],o[q_][i]
                    for u in np.linspace(0,1,7):
                        X=P+(Q-P)*u
                        if abs(X[0]-x)<.09: z=min(z,X[2]-rad)
            return z
        xs=np.linspace(o['hipL'][a,0]+.6,o['hipL'][e-1,0]-.5,30); c=[clear(x) for x in xs]; j=int(np.argmax(c)); hx.append(xs[j]); low.append(c[j])
    print('  %s %d ground contacts, %.2f m/s, lowest body point above the bar line %.2f m'%(who,k*2,step*HZ/L,min(low)),np.round(np.diff(hx),2)); hurdle_cycle.hx=np.array(hx); return b,r,Rn,cn,sp,L,step
def ballistic(p,v,ground=0.,lift=0.):
    t=(v[2]+np.sqrt(v[2]**2+2*(G-lift)*(p[2]-ground)))/(G-lift); return t,p+v*t+.5*np.array([0,0,-(G-lift)])*t*t
def throw(name,path,trim,warp,rel,off,turn=0,lift=0.,centre=None,scale=1.):
    "implement sits in the right hand until release, then flies free with the hand's own velocity"
    b,root,R,con,sp=capture(name,'hero',path,trim,warp,turn,.3); hand=dict(shot=(.42,.42),discus=(.35,.30),javelin=(.66,.66))[name]; root,R,sp=solve(root,untangle(b,root,R,dict(L=.25,R=np.interp(np.arange(len(R)),[0,rel,rel+3],[*hand,.11])),log=name),con,b)
    if centre: root=root.copy(); root[:,:2]=(root[:,:2]-centre)*scale; root,R,sp=solve(root,R,con,b)   # origin = middle of the circle; the captured path is made shorter if it is longer than the circle
    o=b.fk(root,R); air=~(con['L']|con['R'])
    for q in 'LR':                                     # a foot that the straight leg can no longer hold on its spot has left the ground
        for a,e,p in sp[q]:
            while e>a and np.linalg.norm(o['ball'+q][e-1]-p)>.008: e-=1; con[q][e]=False
            while a<e and np.linalg.norm(o['ball'+q][a]-p)>.008: con[q][a]=False; a+=1
    H=R[:,SI['handR']]; fd=unit(o['fingR']-o['wriR']); pal=H@b.palm['R']; P=o['wriR']+fd*off[0]+pal*off[1]; V=np.gradient(gaussian_filter1d(P,.35,axis=0),axis=0)*HZ; k=max(range(rel-12,rel+12),key=lambda i:V[i]@[.8,0,.6]*(P[i,2]>1.2)); v=V[k]
    if name=='discus':                                 # turn the forearm so that the palm lies flat on the discus at release
        vh=unit(v); want=-unit(np.array([0,0,1.])-vh[2]*vh+.17*np.cross(vh,[0,0,1.])); wf=want-(fd[k]@want)*fd[k]; wf=unit(wf); an=np.arctan2(np.cross(pal[k],wf)@fd[k],pal[k]@wf); i=np.arange(len(P)); w=smooth(i,k-24,k-2)*(1-smooth(i,k+4,k+34)); print('  forearm turn at release %.0f deg, palm then %.0f deg from the discus plane'%(np.degrees(an),np.degrees(np.arccos(wf@want))))
        R[:,SI['handR']]=np.einsum('nij,njk->nik',Rot.from_rotvec(fd*(an*w)[:,None]).as_matrix(),H); H=R[:,SI['handR']]; pal=H@b.palm['R']; P=o['wriR']+fd*off[0]+pal*off[1]; v=(np.gradient(gaussian_filter1d(P,.35,axis=0),axis=0)*HZ)[k]; R=untangle(b,root,R,dict(L=.25,R=.11),'R',log='discus 2'); H=R[:,SI['handR']]; o=b.fk(root,R)      # the turned hand needs its own test
    T,land=ballistic(P[k],v,lift=lift); print('  %s release %.1f m/s at %.0f deg, side %.0f deg, height %.2f m, flight %.2f s, distance %.2f m'%(name,np.linalg.norm(v),np.degrees(np.arcsin(v[2]/np.linalg.norm(v))),np.degrees(np.arctan2(v[1],v[0])),P[k][2],T,np.hypot(*(land-P[k])[:2])))
    Q=P.copy(); t=(np.arange(len(P))-k)/HZ; m=t>0; Q[m]=P[k]+np.outer(t[m],v)+.5*np.outer(t[m]**2,[0,0,-(G-lift)]); return b,root,R,con,o,dict(air=air,prop=Q,rel=k,vrel=v,prel=P[k],T=T,land_at=land,palm=pal,fdir=fd,lift=lift)
def shot():
    b,root,R,con,o,e=throw('shot','shotput/S02/20250125_04',(174,374),(248,264,1.7),88,(.085,.062),centre=(.28,.05)); save('shot',b,root,R,con,**e)
def discus():
    b,root,R,con,o,e=throw('discus','discus/S02/20250125_03',(263,443),(367,383,1.35),118,(.12,.03),centre=(2.13,0.),scale=.80); save('discus',b,root,R,con,**e)
def javelin():
    b,root,R,con,o,e=throw('javelin','javelin/S03/20250125_01',(0,242),(98,112,1.6),114,(.07,.03),lift=1.0); k=e['rel']; n=len(root); head=o['head']+R[:,2]@np.array([-.17,-.10,.04]); d=unit(head-e['prop']); el=np.clip(d[:,2],.2,.62); d=unit(np.c_[d[:,:2]/np.linalg.norm(d[:,:2],axis=1,keepdims=True)*np.sqrt(1-el**2)[:,None],el]); w=smooth(np.arange(n),k-16,k-2)[:,None]; d=unit(gaussian_filter1d(d,3,axis=0)*(1-w)+unit(e['vrel'])*w); save('javelin',b,root,R,con,jdir=d,**e)
SPRINT='sprint/S15/20250216_10'

def long_jump():
    b,r,Rr,cn,sp,L,step=run_cycle('hero','sprint/S23/20250216_07','L',6); td=[a for a,_ in runs(cn['L'])]; k0=td[-2]-1; pre=k0; T0=k0/HZ     # take-off foot lands at frame k0
    n=k0+150; t=np.arange(n)/HZ-T0; o=b.fk(r,Rr); cr=b.com(o); v0=(cr[k0]-cr[k0-3])*HZ/3; cr[:,2]-=.10*smooth(np.arange(len(cr)),k0-24,k0-9); c0=cr[k0];     # hips sink on the second-last step
    ball=[p for a,_,p in sp['L'] if a==k0+1][0]; ball=np.array([c0[0]+.37,ball[1],ball[2]])
    to=.125; tl=.80
    K=[(-.05,dict(px=-2,sf=2,HL=38,KL=22,FL=-2,HR=-8,KR=92,FR=30,SL=-42,SR=38,EL=85,ER=85,bL=14,bR=14,hf=2)),
       (0,dict(px=-6,sf=2,HL=34,KL=12,FL=2,HR=4,KR=112,FR=30,SL=-30,SR=24,EL=80,ER=82,bL=16,bR=16)),
       (.06,dict(px=-4,sf=3,HL=10,KL=26,FL=-14,HR=48,KR=110,SL=22,SR=-22,EL=85,ER=88)),
       (to,dict(px=-2,sf=2,HL=-20,KL=5,FL=36,HR=78,KR=82,FR=10,SL=95,SR=-48,EL=75,ER=85,bL=16,bR=20,hf=-4)),
       (.24,dict(px=-4,sf=-4,HL=-28,KL=38,FL=34,HR=52,KR=40,FR=8,SL=140,SR=-20,EL=40,ER=50,bL=18,bR=40)),
       (.40,dict(px=-8,sf=-12,HL=-24,KL=70,FL=30,HR=-6,KR=52,FR=22,SL=168,SR=120,EL=22,ER=28,bL=14,bR=26,hf=-8)),
       (.55,dict(px=-4,sf=-4,HL=22,KL=80,FL=16,HR=20,KR=78,FR=18,SL=165,SR=160,EL=15,ER=15,bL=12,bR=12)),
       (.70,dict(px=8,sf=26,HL=78,KL=48,FL=2,HR=76,KR=50,FR=2,SL=100,SR=100,EL=14,ER=14,hf=4)),
       (.84,dict(px=12,sf=34,HL=88,KL=16,FL=-10,HR=86,KR=18,FR=-10,SL=36,SR=36,EL=12,ER=12,bL=12,bR=12,hf=-6)),
       (.92,dict(px=12,sf=34,HL=86,KL=14,FL=-10,HR=85,KR=15,FR=-10,SL=10,SR=10)),
       (1.10,dict(px=22,sf=36,HL=112,KL=88,FL=-14,HR=112,KR=88,FR=-14,SL=-10,SR=-10,EL=20,ER=20,bL=22,bR=22,hf=-14)),
       (1.35,dict(px=32,sf=26,HL=118,KL=128,FL=-16,HR=118,KR=128,FR=-16,SL=60,SR=60,EL=16,ER=16,bL=18,bR=18,hf=-22)),
       (2.3,dict(px=30,sf=20,HL=112,KL=124,FL=-14,HR=112,KR=124,FR=-14,SL=62,SR=62,EL=20,ER=20,hf=-24))]
    Ra=keyed(b,K,t); m=min(len(Rr),n); w=np.clip((t+.075)/.09,0,1); w=w*w*(3-2*w); base=np.concatenate([Rr[:m],np.repeat(Rr[m-1:m],n-m,0)]) if n>m else Rr[:n]; R=mix(base,Ra,w)
    kt=k0+int(round(to*HZ)); pr=b.fk(np.zeros((1,3)),R[kt:kt+1]); rel=b.com(pr)[0]-pr['ballL'][0]; c1=ball+rel; v1=np.array([8.55,0,3.15]); T=2*(c1[0]-c0[0])/(v0[0]+v1[0])      # contact time follows from the distance covered
    print('  contact %.3f s  run-up %.2f m/s  toe-off com %.2f m'%(T,v0[0],c1[2])); kt=k0+max(5,int(round(T*HZ))); T=(kt-k0)/HZ
    # time-warp authored take-off to the real contact time
    tw=np.where(t<0,t,np.where(t<T,t*to/T,t-T+to)); R=mix(base,keyed(b,K,tw),w)
    def flight(Hy):
        r2,R2=spin(np.zeros((n,3)),R,b,kt,n,H=[0,Hy,0]); return R2
    kl=kt+int(tl*HZ); pitch=lambda R2:np.degrees(np.arctan2((R2[kl,1]@UP0)[0],(R2[kl,1]@UP0)[2]))
    print('  chest pitch at landing for spin values',[(h,round(pitch(flight(h)))) for h in (-.4,-.2,0,.2,.4)])
    Hy=brentq(lambda h:pitch(flight(h))-60,-.25,.35,xtol=1e-3); RF=flight(Hy); C=cr[np.minimum(np.arange(n),len(cr)-1)].copy(); s=t-T; fl=c1+np.outer(s,v1)+.5*np.outer(s**2,[0,0,-G]); C[k0:kt+1]=hermite(t[k0:kt+1],0,c0,v0,T,c1,v1); C[kt:]=fl[kt:]
    st=[s_ for s_ in sp['L'] if s_[0]<k0]+[(k0,kt,ball)]; sr=[s_ for s_ in sp['R'] if s_[1]<k0+2]
    for _ in range(3): _,RF,_=drive(b,RF,C,dict(L=st,R=sr)); RF=spin(np.zeros((n,3)),RF,b,kt,n,H=[0,Hy,0])[1]     # leg corrections after toe-off change the spin: solve again
    ro=C-b.com(b.fk(np.zeros((n,3)),RF)); o=b.fk(ro,RF); hz=np.minimum(o['heelL'][:,2],o['heelR'][:,2]); kl=next(i for i in range(kt+15,n) if hz[i]<.0)
    # landing: heels bury in the sand, knees give way, hips travel over the heel marks (critically damped, the sand takes the energy)
    QL=mix(RF,R,np.clip((np.arange(n)-kl)/12,0,1)); cl=C[kl]; vl=v1+[0,0,-G*(t[kl]-T)]; heel=(o['heelL'][kl]+o['heelR'][kl])/2; rel=b.fk(np.zeros((n,3)),QL); cend=np.array([heel[0]+.30,0,0])+[0,0,(b.com(rel)[-1]-(rel['ballL'][-1]+rel['ballR'][-1])/2)[2]-.01]
    k=np.array([10,10,13.]); A=cl-cend; B=vl+k*A; tt=(t[kl:]-t[kl])[:,None]; C[kl:]=cend+(A+B*tt)*np.exp(-k*tt); sand=lambda q:np.array([o['ball'+q][kl][0]+.02,o['ball'+q][kl][1],.0])
    spots=dict(L=st+[(kl+4,n,sand('L'))],R=sr+[(kl+4,n,sand('R'))]); Rf=QL
    root,Rf,con=drive(b,Rf,C,spots,blend=5,solid=kt+4); air=~(con['L']|con['R']); air[kl:]=False; dist=heel[0]-(ball[0]+.078); print('  long jump %.2f m  flight %.2f s  forward spin %.3f'%(dist,t[kl]-T,Hy))
    save('longjump',b,root,Rf,con,air,board=ball[0]+.078,land=kl,takeoff=kt,mark=dist,v0=v0[0],v1=v1)

CAPS=[('hip'+q,'knee'+q,.075) for q in 'LR']+[('knee'+q,'ankle'+q,.05) for q in 'LR']+[('heel'+q,'tip'+q,.03) for q in 'LR']+[('hipL','hipR',.10),('shoL','shoR',.07),('hipL','shoL',.09),('hipR','shoR',.09),('neck','head',.09)]+[('sho'+q,'elb'+q,.045) for q in 'LR']+[('elb'+q,'fing'+q,.035) for q in 'LR']
def lowest_over(o,a,e,xs,arms=True):
    "for each bar position x: height of the lowest body surface that passes over it during frames a..e"
    z=np.full(len(xs),9.); C=CAPS if arms else CAPS[:-4]
    for p,q,rad in C:
        P,Q=o[p][a:e],o[q][a:e]
        for u in np.linspace(0,1,9):
            X=P+(Q-P)*u; near=np.abs(X[:,0,None]-xs[None])<rad+.02; z=np.minimum(z,np.where(near,X[:,2,None]-rad,9).min(0))
    return z
def trunk_low(o): return np.minimum.reduce([o['hipL'][:,2]-.10,o['hipR'][:,2]-.10,o['shoL'][:,2]-.08,o['shoR'][:,2]-.08,o['head'][:,2]-.10])
def mat_land(b,RF,C,t,kl,v,Rlie,top,k=9.,settle=26):
    "foam mat: the body sinks in, the speed dies out (critically damped), the body relaxes on its back"
    n=len(t); R=mixj(RF,Rlie,smooth(np.arange(n),kl,kl+settle)); rel=b.fk(np.zeros((n,3)),R); cend=C[kl]+v*[.10,.10,0]; cend[2]=top-.09+(b.com(rel)[-1,2]-trunk_low(rel)[-1]); kk=np.array([k,k,k]); A=C[kl]-cend; B=v+kk*A; tt=(t[kl:]-t[kl])[:,None]; C=C.copy(); C[kl:]=cend+(A+B*tt)*np.exp(-kk*tt); return R,C
def up_axis(R): return R[:,1]@UP0
def fwd_axis(R): return R[:,1]@FWD0

HJ=[float(x) for x in os.environ.get('HJ','.63,.76,.50').split(',')]
def high_jump():
    "Fosbury flop, take-off from the left foot. Built with the take-off direction along +x, then turned so that the bar lies along y"
    b=Body('hero'); TH=42.; nb=np.array([np.cos(np.radians(TH)),-np.sin(np.radians(TH)),0]); b,r,Rr,cn,sp,L,step=run_cycle('hero','sprint/S04/20250216_08','L',5,1,4.15); tds=[a for a,_ in runs(cn['L'])]; k0=tds[-2]; sball=[p for a,_,p in sp['L'] if a==k0][0]; x0=sball[0]
    # bend the straight run onto a curve of 9.5 m radius that turns left; the runner leans in by atan(v^2/(r g))
    s=np.linspace(-30,6,3601); psi=-np.clip(-s,0,9.)/9.5; psi=gaussian_filter1d(psi,60); X=np.cumsum(np.cos(psi))*.01; Y=np.cumsum(np.sin(psi))*.01; X-=np.interp(0,s,X); Y-=np.interp(0,s,Y); at=lambda q:(np.interp(q,s,X),np.interp(q,s,Y),np.interp(q,s,psi)); V=step*HZ/L
    def bend(p,lean=0.):
        x,y,h=at(p[:,0]-x0); q=np.c_[0*x,p[:,1],p[:,2]]; M=Rm('z',np.degrees(h))@Rm('x',-lean); return np.c_[x,y,0*x]+np.einsum('nij,nj->ni',M,q),M
    sx=r[:,0]-x0; lean=np.degrees(np.arctan(V*V/9.5/G))*smooth(sx,-10.5,-7.5)*(1-.55*smooth(sx,-1.6,.2)); r2,M=bend(r,lean); R2=M[:,None]@Rr; Mz=bend(r)[1]
    for q in 'LR': R2[:,SI['foot'+q]]=Mz@Rr[:,SI['foot'+q]]; R2[:,SI['toe'+q]]=Mz@Rr[:,SI['toe'+q]]
    anc={q:[bend(p[None])[0][0] for _,_,p in sp[q]] for q in 'LR'}; r,Rr,sp=solve(r2,R2,cn,b,anchors=anc)
    n=k0+170; t=(np.arange(n)-k0)/HZ; cr=b.com(b.fk(r,Rr)); v0=(cr[k0]-cr[k0-3])*HZ/3; cr[:,2]-=.09*smooth(np.arange(len(cr)),k0-26,k0-10); v0[2]=min(v0[2],-.2); c0=cr[k0]; hd=np.arctan2(v0[1],v0[0]); ball=np.array([c0[0]+.60*np.cos(hd),c0[1]+.60*np.sin(hd)-.05,.022]); vh=np.linalg.norm(v0[:2])
    to=.16
    K=[(-.06,dict(px=-8,pr=-9,py=-4,sf=0,HL=36,KL=24,FL=0,HR=-14,KR=70,FR=30,SL=-35,SR=-10,EL=70,ER=60,bL=14,bR=16)),
       (0,dict(px=-15,pr=-9,py=-2,sf=-2,HL=36,KL=10,FL=2,HR=-10,KR=95,FR=25,SL=-45,SR=-30,EL=60,ER=60,bL=20,bR=20)),
       (.07,dict(px=-10,pr=-6,py=4,HL=14,KL=30,FL=-12,HR=38,KR=112,SL=25,SR=30,EL=80,ER=80,st=4)),
       (to,dict(px=-3,pr=-1,py=20,sf=-2,HL=-8,KL=4,FL=36,HR=80,KR=98,FR=5,SL=118,SR=140,EL=70,ER=55,aR=-8,bL=18,bR=14,st=8,hf=0)),
       (to+.14,dict(sf=-6,HL=-10,KL=26,FL=34,HR=52,KR=92,FR=15,SL=95,SR=140,EL=60,ER=35,aR=4,st=4,hf=-4)),
       (to+.30,dict(sf=-20,HL=-20,KL=72,FL=30,HR=-2,KR=88,FR=28,aL=10,aR=10,SL=40,SR=80,EL=40,ER=30,bL=22,bR=28,st=0,hf=-18)),
       (to+HJ[2],dict(sf=-28,HL=-26,KL=98,FL=30,HR=-26,KR=98,FR=30,aL=16,aR=16,SL=0,SR=10,EL=25,ER=25,bL=24,bR=26,hf=-22)),
       (to+HJ[0],dict(sf=-10,HL=10,KL=88,FL=20,HR=8,KR=88,FR=20,aL=14,aR=14,SL=-5,SR=-5,EL=20,ER=20,bL=28,bR=28,hf=8)),
       (to+HJ[1],dict(sf=12,HL=68,KL=30,FL=10,HR=66,KR=32,FR=10,aL=8,aR=8,SL=10,SR=10,bL=40,bR=40,hf=26)),
       (to+.90,dict(sf=26,HL=92,KL=14,FL=10,HR=90,KR=18,FR=10,SL=15,SR=15,EL=20,ER=20,bL=62,bR=62,hf=30)),
       (to+1.4,dict(sf=22,HL=88,KL=60,FL=10,HR=84,KR=66,FR=10,aL=8,aR=8,SL=15,SR=15,EL=25,ER=25,bL=66,bR=66,hf=22))]
    Ra=keyed(b,K,t); pr=b.fk(np.zeros((1,3)),Ra[k0+int(to*HZ)][None]); c1=ball+(b.com(pr)[0]-pr['ballL'][0]); v1=np.array([3.75,-.25,4.32]); T=2*np.linalg.norm((c1-c0)[:2])/(vh+3.75); kt=k0+max(7,int(round(T*HZ))); T=(kt-k0)/HZ; tw=np.where(t<0,t,np.where(t<T,t*to/T,t-T+to)); Ra=keyed(b,K,tw)
    m=len(Rr); base=np.concatenate([Rr,np.repeat(Rr[-1:],max(0,n-m),0)])[:n]; w=smooth(t,-.13,.0); kb=kt+int(.43*HZ); kd=kt+int(.92*HZ)
    def fly(p):
        ramp=smooth(np.arange(n),k0,kt); M=Rm('z',p[3]*ramp)@Rm('x',p[4]*ramp)@Rm('y',p[5]*ramp); R=mix(base,M[:,None]@Ra,w); return R,spin(np.zeros((n,3))[k0:],R[k0:],b,kt-k0,min(kd+30,n)-k0,H=p[:3])[1]
    def res(p):
        R,F=fly(p); i,j=kb-k0,kd-k0; return np.r_[2*(up_axis(F)[i]-unit(nb+[0,0,-.05])),2*(fwd_axis(F)[i]-[0,0,1]),1.2*(up_axis(F)[j]-unit(nb*.8-[0,0,.6])),.8*(fwd_axis(F)[j]-unit(nb*.6+[0,0,.8])),np.array(p[3:])/60]
    best=min((least_squares(res,[x,y,z,0,0,0],diff_step=1e-3,x_scale=[.1,.1,.1,10,10,10],max_nfev=25) for x,y,z in ((.05,.1,.05),(-.1,.1,.1))),key=lambda q:q.cost); p=best.x; print('  spin vector',np.round(p[:3],3),'take-off attitude change',np.round(p[3:],0),'misfit %.2f'%best.cost)
    R,F=fly(p); R[k0:]=F; C=np.zeros((n,3)); C[:k0]=cr[:k0]; C[k0:kt+1]=hermite(t[k0:kt+1],0,c0,v0,T,c1,v1); s=(t-T)[kt:]; C[kt:]=c1+np.outer(s,v1)+.5*np.outer(s*s,[0,0,-G])
    st=[a for a in sp['L'] if a[0]<k0]+[(k0,kt,ball)]; sr=[a for a in sp['R'] if a[1]<k0+2]
    for _ in range(3): _,R,_=drive(b,R,C,dict(L=st,R=sr),blend=6,solid=kt+4); R=spin(np.zeros((n,3)),R,b,kt,n,H=p[:3])[1]
    o=b.fk(C-b.com(b.fk(np.zeros((n,3)),R)),R); top=.75; kl=next(i for i in range(kt+30,n) if trunk_low(o)[i]<top); v=v1+[0,0,-G*(t[kl]-T)]
    yaw=np.degrees(np.arctan2(-up_axis(R)[kl,1],-up_axis(R)[kl,0])); lie={k:np.full(n,float(v_)) for k,v_ in dict.fromkeys(KEYS,0).items()}
    for k_,v_ in dict(px=-88,py=yaw,sf=6,hf=16,HL=52,HR=38,KL=78,KR=62,FL=12,FR=12,aL=8,aR=10,SL=12,SR=20,bL=62,bR=70,EL=30,ER=24).items(): lie[k_][:]=v_
    R,C=mat_land(b,R,C,t,kl,v,pose(b,lie),top)
    root,R,con=drive(b,R,C,dict(L=st,R=sr),blend=6,solid=kt+4)
    W=Rm('z',TH); root=root@W.T; R=W@R; o=b.fk(root,R); air=~(con['L']|con['R']); air[kl:]=False; c=b.com(o); pk=kt+int(v1[2]/G*HZ); xs=np.linspace(c[pk,0]-.4,c[pk,0]+.4,81); z=lowest_over(o,kt,kl,xs); j=int(np.argmax(z)); bar=np.floor(z[j]*100-1.5)/100; off=np.array([xs[j],o['ballL'][k0+3,1]+1.0,0]); root=root-off; o=b.fk(root,R)
    print('  high jump: contact %.3f s, run-up %.2f m/s, centre of mass peak %.2f m, best clearance %.3f m -> bar %.2f m; take-off foot %.2f m from bar, flight %.2f s, yaw %.0f'%(T,vh,c[pk,2],z[j],bar,-o['ballL'][k0+3,0],t[kl]-T,yaw)); save('highjump',b,root,R,con,air,takeoff=kt,land=kl,bar=bar,barx=0.,top=top)

def elastica():
    "shape of a pinned bent rod for each end-to-end ratio (length 1)"
    T=[]
    for al in np.linspace(.001,2.0,60):
        from scipy.special import ellipk
        lam=2*ellipk(np.sin(al/2)**2); N=400; th,w,x,y=al,0.,0.,0.; P=[(0,0)]; h=1/N
        for i in range(N): w-=lam*lam*np.sin(th)*h/2; th+=w*h; w-=lam*lam*np.sin(th)*h/2; x+=np.cos(th)*h; y+=np.sin(th)*h; P.append((x,y))
        T.append((x,np.array(P)[::10]))
    return np.array([a for a,_ in T]),np.array([P for _,P in T])
POLE=[10.776,.72,1.363,1.277,3.996,6.21,2.215]     # push N/kg; time factors of swing, inversion and turn; grip m; take-off speed forward and up m/s
def pole_vault(search=None):
    "The pole is an elastic rod: it pushes the top hand along the line box-hand with P(1+d/2), d = shortening. The path of the hand is integrated from Newton's law; the body shape is authored."
    b,r,Rr,cn,sp,L,step=run_cycle('hero','sprint/S23/20250216_10','L',5); tds=[a for a,_ in runs(cn['L'])]; k0=tds[-2]; sball=[p for a,_,p in sp['L'] if a==k0][0]; cr=b.com(b.fk(r,Rr)); v0=(cr[k0]-cr[k0-3])*HZ/3; cr[:,2]-=.05*smooth(np.arange(len(cr)),k0-24,k0-9); c0=cr[k0]; ball=np.array([c0[0]+.36,sball[1],.022]); to=.11; box=np.array([0,0,-.2])
    carry=dict(SR=-10,ER=88,bR=10,tR=0,SL=38,EL=98,bL=16,tL=30,wR=0)
    K=[(-1.2,carry),(-.62,dict(st=0,**carry)),(-.40,dict(st=-6,SR=-8,ER=105,SL=55,EL=95)),(-.20,dict(SR=78,ER=112,bR=4,st=-14,SL=95,EL=85,bL=16)),
       (0,dict(px=0,sf=0,st=-20,HL=32,KL=14,FL=0,HR=0,KR=105,FR=25,SR=145,ER=48,bR=-16,SL=125,EL=62,bL=6)),
       (.05,dict(px=1,HL=6,KL=24,FL=-14,HR=42,KR=105,SR=160,ER=20,SL=135,EL=50)),
       (to,dict(px=3,sf=-3,st=-34,HL=-24,KL=5,FL=36,HR=72,KR=86,FR=8,SR=168,ER=6,bR=-28,SL=140,EL=42,bL=2,hf=-6,hs=-12,ht=20)),
       (to+.16,dict(px=5,sf=-10,HL=-34,KL=22,FL=32,HR=52,KR=82,FR=12,SR=178,ER=4,SL=150,EL=40,hf=-8,hs=-12,ht=20)),
       (to+.34,dict(px=-4,sf=-4,HL=-4,KL=8,FL=28,HR=44,KR=62,FR=18,SR=170,ER=4,st=-34,bR=-28,hs=-8,ht=15)),
       (to+.52,dict(px=-40,sf=12,HL=52,KL=6,FL=26,HR=60,KR=46,FR=22,SR=138,ER=5,hf=6,st=-34,bR=-38,hs=0,ht=0)),
       (to+.70,dict(px=-92,sf=22,st=-34,HL=92,KL=14,FL=24,HR=90,KR=34,FR=24,SR=94,ER=8,hf=12,bR=-38,aL=0,aR=-6)),
       (to+.88,dict(px=-142,sf=22,HL=92,KL=18,HR=90,KR=24,SR=54,ER=18,hf=12,py=0,aL=0,aR=-6)),
       (to+1.02,dict(px=-168,sf=10,st=-8,HL=54,KL=8,HR=52,KR=10,SR=42,ER=44,hf=6,py=16,aL=0,aR=0)),
       (to+1.14,dict(px=-179,sf=2,st=0,HL=24,KL=3,HR=24,KR=4,SR=52,ER=74,hf=0,py=64,bR=6)),
       (to+1.25,dict(px=-184,HL=12,KL=2,HR=12,KR=2,SR=78,ER=88,py=118,hf=-4,bR=12,FL=30,FR=30,SL=60,EL=80,bL=20)),
       (to+1.36,dict(px=-190,HL=14,KL=2,HR=14,KR=2,SR=106,ER=74,py=160,hf=-8,bR=12,SL=50,EL=80,bL=22)),
       (to+1.45,dict(px=-197,sf=3,HL=24,KL=2,HR=24,KR=2,SR=126,ER=52,py=178,hf=-8,bR=10,SL=60,EL=70,bL=25)),
       (to+1.60,dict(sf=14,HL=58,KL=2,HR=58,KR=2,SR=150,ER=20,SL=95,EL=45,hf=-4)),
       (to+1.76,dict(sf=22,HL=84,KL=3,HR=84,KR=3,SR=125,ER=45,SL=110,EL=50,hf=0,bL=20,bR=20)),
       (to+1.96,dict(sf=6,HL=44,KL=6,HR=44,KR=6,SR=135,ER=70,SL=130,EL=70,hf=-8,bL=30,bR=30)),
       (to+2.16,dict(sf=-4,HL=22,KL=22,HR=26,KR=26,FL=20,FR=20,SR=120,ER=50,SL=115,EL=50,hf=6,bL=45,bR=45)),
       (to+2.50,dict(sf=18,HL=74,KL=42,HR=70,KR=46,FL=12,FR=12,SR=70,ER=30,SL=70,EL=30,hf=24,bL=60,bR=60))]
    trel=1.45; n=k0+int(4.0*HZ); t=(np.arange(n)-k0)/HZ; off=.085; ratio,shape=elastica(); LH=.30
    Rk=keyed(b,K,np.array([to])); pr=b.fk(np.zeros((1,3)),Rk); c1=ball+(b.com(pr)[0]-pr['ballL'][0]); v1=np.array([7.35,0,2.35]); T=2*(c1-c0)[0]/(v0[0]+v1[0]); kt=k0+max(5,int(round(T*HZ))); T=(kt-k0)/HZ; m=len(Rr); base=np.concatenate([Rr,np.repeat(Rr[-1:],max(0,n-m),0)])[:n]
    arms=[SI[x+q] for x in ('uarm','farm','hand') for q in 'LR']
    def shapes(k):
        k1,k2,k3=k; e0=T+.52*k1; e1=e0+.5*k2; e2=e1+(trel-1.02)*k3; tw=np.where(t<0,t,np.where(t<T,t*to/T,PchipInterpolator([T-.1,T,e0,e1,e2,e2+.3,e2+9],[to-.1,to,to+.52,to+1.02,to+trel,to+trel+.3,to+trel+9])(np.maximum(t,T)))); Ra=keyed(b,K,tw); R=mix(base,Ra,smooth(t,-.10,.02)); C_=base[:,1]@np.linalg.inv(base[:,1]); wa=smooth(t,-.10,.02)
        chest=base[:,1]@np.linalg.inv(Ra[:,1]); A=chest[:,None]@Ra; R[:,arms]=mix(A[:,arms],Ra[:,arms],wa); return R
    Lf={}
    grip=lambda o,q:o['wri'+q]+unit(o['fing'+q]-o['wri'+q])*off
    def sim(R,Pcr,kr,Lg,full=False):
        o=b.fk(np.zeros((n,3)),R); rr=gaussian_filter1d(b.com(o)-grip(o,'R'),2.,axis=0); ra=np.gradient(np.gradient(rr,axis=0),axis=0)*HZ**2; rv=np.gradient(rr,axis=0)*HZ
        P=np.zeros((n,3)); P[kt,2]=c1[2]-rr[kt,2]; P[kt,0]=-np.sqrt(Lg**2-(P[kt,2]+.2)**2); V=v1-rv[kt]; x,z,vx,vz=P[kt,0],P[kt,2]+.2,V[0],V[2]; sub=20; h=1/HZ/sub; D=np.zeros(n); U=np.tile(V,(n,1)); A=ra.tolist()
        for i in range(kt,kr):
            for j in range(sub):                       # a straight pole does not stretch: stiff and damped in tension
                c=math.hypot(x,z); ux,uz=x/c,z/c; d=1-c/Lg; F=Pcr*(1+.5*d)*math.tanh(d/.004) if d>0 else 9000*d-60*max(vx*ux+vz*uz,0); f=j/sub; vx+=(F*ux-A[i][0]*(1-f)-A[i+1][0]*f)*h; vz+=(F*uz-G-A[i][2]*(1-f)-A[i+1][2]*f)*h; x+=vx*h; z+=vz*h
            P[i+1]=x,0,z-.2; D[i+1]=d; U[i+1]=vx,0,vz
        return P,D,rr,U+rv
    def bow(P,Lg):
        u=P-box; c=np.linalg.norm(u); e=u/c; i=np.interp(min(c/Lg,ratio[0]),ratio[::-1],np.arange(len(ratio))[::-1]); j=int(min(i,len(ratio)-2)); f=i-j; S=shape[j]*(1-f)+shape[j+1]*f; S=S*[c/Lg/S[-1,0],1]; side=unit(np.cross([0,1.,0],e)*-1+np.array([0,.55,0])); side=side*np.sign(side[0]); return box+Lg*(np.outer(S[:,0],e)+np.outer(S[:,1],side))
    def fit(x):
        v1[:]=x[5],0,x[6]; k=x[1:4]; k_=kt+int(round((.52*k[0]+.5*k[1]+(trel-1.02)*k[2])*HZ)); P,D,rr,v=sim(shapes(k),x[0],k_,x[4]); kr=next((i for i in range(kt+int(D[kt:].argmax()),k_) if D[i+1]<.002),k_); v=v[kr]; u=P[kr]-box; d=D[kt:kr+1]; q=d[d.argmax():]     # the hand lets go when the pole is straight
        return np.array([(np.degrees(np.arctan2(u[2],u[0]))-88)/6,(D[kr]-.008)/.005,(P[kr,2]+rr[kr,2]+max(v[2],0)**2/2/G-5.1)/.1,(v[0]-1.5)/.3,(x[4]-4.2)/.25,(d.max()-.27)/.05,min(d.min(),0)/.001,(q-np.minimum.accumulate(q)).max()/.01,(k_-kr)/2.,((kr-kt)/HZ-1.4)/.1]),P,D,rr,v,kr       # last four: no stretch, no second bend, release pose on time, 1.4 s on the pole
    x=np.array(POLE)
    if search is not None: return differential_evolution(lambda x:float((fit(x)[0]**2).sum()),[(8,14),(.7,1.4),(.6,1.4),(.6,1.5),(3.9,4.5),(6.2,7.4),(1.7,2.5)],seed=search,popsize=6,maxiter=45,tol=1e-4)
    f,P,D,rr,v,kr=fit(x); Lg=x[4]; print('  misfit',np.round(f,2)); print('  pole push %.1f N per kg, time factors %.2f %.2f %.2f, grip %.2f m; release: chord angle %.0f deg, speed %.1f forward %.1f up; max shortening %.0f%%'%(*x[:4],Lg,np.degrees(np.arctan2(P[kr,2]+.2,P[kr,0])),v[0],v[2],100*D.max()))
    R=shapes(x[1:4])
    shift=P[kt,0]-(c1-rr[kt])[0]; C=np.zeros((n,3)); sh=np.array([shift,0,0]); y0=c1[1]-rr[kt,1]; P[:,1]=0
    def left(R,root,P):                                # the lower hand lets go 1.0 to 0.6 s before the top hand: later, the two forearms would have to pass through each other
        o=b.fk(root,R); w=1-smooth(np.arange(n),kr-62,kr-38); R=R.copy(); pts=np.zeros((n,41,3)); hR=grip(o,'R'); aim=unit(box-hR); lh0=unit(grip(o,'L')-hR); wa=smooth(t,-.75,-.12)
        for i in range(n):
            if i<kt:
                car=unit(o['neck'][i]*0+np.array([1,.22,.28+.25*(1-smooth(t[i],-1.6,-.6))])); d=unit(car*(1-wa[i])+aim[i]*wa[i]); pts[i]=hR[i]+d*np.linspace(Lg,0,41)[:,None]
            elif i<=kr: pts[i]=bow(P[i],Lg)
        for _ in range(3):
            o=b.fk(root,R); g=41-1-LH/Lg*40; a=int(g); tg=pts[:,a]*(1-g+a)+pts[:,a+1]*(g-a); cur=grip(o,'L'); ww=np.where(np.arange(n)<=kr,w,0)[:,None]; tgt=o['wriL']+(tg-cur)*ww
            # the collar bone lifts and swings forward (up to 40 degrees) when the straight arm is too short
            cl=o['clavL']; arm=o['shoL']-cl; Rc=o['RclavL']; L=.992*(np.linalg.norm(b.J['elbL']-b.J['shoL'])+np.linalg.norm(b.J['wriL']-b.J['elbL'])); ax=unit(np.cross(arm,tgt-cl)); ga=np.zeros(n)
            for dg in range(0,41,2):
                s_=cl+Rot.from_rotvec(ax*np.radians(dg)).apply(arm); far=(np.linalg.norm(tgt-s_,axis=1)>L)&(ww[:,0]>1e-3); ga=np.where(far,dg,ga)
            ga=gaussian_filter1d(ga,2.5); Q=Rot.from_rotvec(ax*np.radians(ga)[:,None]).as_matrix(); o=dict(o); o['shoL']=cl+np.einsum('nij,nj->ni',Q,arm); sh_=o['shoL']-b.fk(root,R)['shoL']; o['elbL']=o['elbL']+sh_; o['wriL']=o['wriL']+sh_
            side=o['elbL']-o['shoL']; out_=.28*unit(R[:,SI['chest']]@(LEFT0*.75-np.array([0,0,.66])));       # the left elbow points out and towards the hips while the hand holds the pole
            R2=b.reach(R.copy(),o,'L','arm',tgt,pole=out_*ww+side*(1-ww)); mk=ww[:,0]>1e-3; R[mk]=R2[mk]; Lf.update(Q=Q@Rc,sho=o['shoL'],held=mk)
        return R,pts
    st=[(a,e,p+sh) for a,e,p in sp['L'] if a<k0]+[(k0,kt,ball+sh)]; sr=[(a,e,p+sh) for a,e,p in sp['R'] if e<k0+2]
    for it in range(3):
        P,D,rr,v=sim(R,x[0],kr,Lg); v=v[kr]; C[:k0]=cr[:k0]+sh; C[kt:kr+1]=P[kt:kr+1]+rr[kt:kr+1]; C[kt:kr+1,1]=c1[1]+(rr[kt:kr+1,1]-rr[kt,1])*0; C[k0:kt+1]=hermite(t[k0:kt+1],0,c0+sh,v0,T,C[kt],v1); s=(np.arange(n)-kr)/HZ; fl=s>0; C[fl]=C[kr]+np.outer(s[fl],v)+.5*np.outer(s[fl]**2,[0,0,-G])
        root,R1,_=drive(b,R,C,dict(L=st,R=sr),blend=6,solid=kt+4); o=b.fk(root,R1)
        P2=P.copy(); P2[:,1]=grip(o,'R')[:,1]; P2[kt:kr+1]=grip(o,'R')[kt:kr+1]; R,pts=left(R1,root,P2)
    kd=kr+int(1.05*HZ); m2=min(kd+50,n)
    def land(h): F=spin(np.zeros((n,3))[kr:m2],R[kr:m2],b,0,m2-kr,H=[0,h,0])[1]; return F
    hs=np.linspace(0.,1.4,15); g=[]
    for h in hs: F=land(h); a=np.unwrap(np.arctan2(up_axis(F)[:,0],up_axis(F)[:,2])); g.append(np.degrees(a[kd-kr]-a[0]))
    best=(0,); o=b.fk(root,R)
    for tn in range(215,300,6):
        h=np.interp(tn,g,hs); F=land(h); cc=C[kr:m2]; oo=b.fk(cc-b.com(b.fk(np.zeros((m2-kr,3)),F)),F); X=np.linspace(0,.8,41); lo_=trunk_low(oo); e=next((i for i in range(40,m2-kr) if lo_[i]<.8),m2-kr); z=np.minimum(lowest_over(oo,0,e,X),lowest_over(o,kt,kr,X)); z[z>8]=0; ua=up_axis(F)[e-1]; print('    turn',tn,'clear %.2f at %.2f, trunk at landing %.2f forward %.2f up'%(z.max(),X[z.argmax()],ua[0],ua[2])); best=max(best,(z.max() if -.3<ua[2]<.7 and ua[0]>.6 else 0,h))
    H=best[-1]; print('  turn after release for each spin',np.round(g).tolist(),'-> spin %.3f'%H); R=spin(np.zeros((n,3)),R,b,kr,n,H=[0,H,0])[1]; o=b.fk(C-b.com(b.fk(np.zeros((n,3)),R)),R); top=.80; kl=next(i for i in range(kr+40,n) if trunk_low(o)[i]<top); vl=v+[0,0,-G*(kl-kr)/HZ]; yaw=np.degrees(np.arctan2(-up_axis(R)[kl,1],-up_axis(R)[kl,0])); lie={k:np.zeros(n) for k in KEYS}
    for k_,v_ in dict(px=-88,py=yaw,sf=6,hf=16,HL=48,HR=60,KL=66,KR=82,FL=12,FR=12,aL=10,aR=8,SL=15,SR=25,bL=70,bR=62,EL=25,ER=30).items(): lie[k_][:]=v_
    R,C=mat_land(b,R,C,t,kl,vl,pose(b,lie),top); root,R,con=drive(b,R,C,dict(L=st,R=sr),blend=6,solid=kt+4); o=b.fk(root,R); Rl=np.where(Lf['held'][:,None,None],Lf['Q'],b.clav(R,'L')); R=untangle(b,root,R,dict(L=np.interp(np.arange(n),[kr-56,kr-50],[.72,.2]),R=np.interp(np.arange(n),[kr,kr+5],[.72,.2])),'L',log='vault',clav=Rl); o=b.fk(root,R); air=~(con['L']|con['R']); air[kt:kr+1]=False; air[kl:]=False
    ang_=np.arctan2(P[kr,2]+.2,P[kr,0]); w=-.55; a=ang_+0.                    # the freed pole tips back toward the runway
    for i in range(kr+1,n): w+=-1.5*G/5.*np.cos(a)*-1*(-1)/HZ if False else 1.5*G/5.*(-np.cos(a))*1/HZ*1; w=w if a<np.pi/2 else abs(w); a=a+(.55 if a<np.pi/2+.02 else w)/HZ; a=min(a,np.pi-.05); pts[i]=box+np.outer(np.linspace(0,Lg,41),[np.cos(a),0,np.sin(a)])
    pk=kr+int(v[2]/G*HZ); c=b.com(o); xs=np.linspace(0.,.85,86); z=lowest_over(o,kt,kl,xs); z[z>8]=0; j=int(np.argmax(z)); bar=min(5.,np.floor(z[j]*100-1.5)/100)
    print('  pole vault: contact %.3f s, run-up %.2f m/s, take-off foot %.2f m from box, centre of mass peak %.2f m at x=%.2f, best clearance %.2f m at x=%.2f -> bar %.2f m, flight %.2f s'%(T,v0[0],-(ball+sh)[0],c[pk,2],c[pk,0],z[j],xs[j],bar,(kl-kr)/HZ)); save('polevault',b,root,R,con,air,takeoff=kt,release=kr,land=kl,bar=bar,barx=xs[j],top=top,pole=pts,grip=Lg,H=H,over={'o_'+k+'L':np.where(Lf['held'][:,None],o[k+'L']+Lf['sho']-o['shoL'],o[k+'L']) for k in ('sho','elb','wri','fing')},clavQ=Lf['Q'],held=Lf['held'])

if __name__=='__main__':
    E=dict(longjump=long_jump,highjump=high_jump,polevault=pole_vault,sprint=sprint100,m400=m400,m1500=m1500,start=start,hurdles=hurdles,shot=shot,discus=discus,javelin=javelin)
    for k in (sys.argv[1:] or E): E[k]()
