"""Physics and anatomy audit, every frame, no rendering.  python audit.py s00 s01 ...
Anatomy: finger curl, wrist angle, hand flips, knee direction and range, elbow range, foot against knee, neck, bone lengths, feet through ground, feet sliding.
Physics: centre of mass in flight against g = 9.81, thrown objects against g, bar and hurdle clearance, release data, turning direction."""
import sys, os; ARG=sys.argv[1:]; sys.argv=['x']
import film, bpy, numpy as np; from rig import Rig; from human import Human
HU=Human(); u=lambda a:a/(np.linalg.norm(a)+1e-12); ang=lambda a,b:float(np.degrees(np.arccos(np.clip(u(a).dot(u(b)),-1,1))))
class A:
    all=[]; now=[None,0]
    def __init__(a,name,**k): a.name=name; a.rig=Rig(name); a.log=None; A.all.append(a)
    def show(a,d,look=(0,0),mood=None,key=None):
        a.rig.set(d); bpy.context.view_layer.update(); J=np.array([list(p) for p in a.rig.joints()]); HU.grip={'LR'[i]:q for i,q in d.get('grip',{}).items()}; import human; human.NOW[:]=[A.now[0],A.now[1]]; HU.elbow=human.elbows(a.name); HU.held={'LR'[i]:q for i,q in d.get('held',{}).items()}; HU.solve(J,np.array(d['Rp']),np.array(d['Rc']))
        a.log=dict(J=J,hL=HU.T['hand.L'][1].copy(),hR=HU.T['hand.R'][1].copy(),fa={k:HU.T['forearm.'+k][1].copy() for k in 'LR'},Rp=np.array(d['Rp']),Rc=np.array(d['Rc']),Rh=np.array(d['Rh']),fy=d.get('fyaw',(0,0)),grip=dict(d.get('grip',{})))
class S(film.Stadium):
    def __init__(a,**k): super().__init__(crowd=0)
    def cheer(a,*k): pass
film.Athlete=A; film.Stadium=S
CUT=dict(s00=(4,7),s01=(3,5,9),s02=(2,5,9),s03=(3,6),s04=(3,4.2,9),s05=(4,8),s06=(5,8),s07=(2,4,9,11),s08=(4,7,13),s09=(2,5,8),s10=(4,11,15,19),s11=())
def com(J):
    "body centre of mass from segment masses (de Leva 1996, men)"
    hip,neck=J[0],J[1]; m=[(.4346,neck*.55+hip*.45),(.0694,neck+u(J[3])*.17)]
    for a,(mt,ms,mf) in ((4,(.1416,.0433,.0137)),(8,(.1416,.0433,.0137))): h,k,an,to=J[a:a+4]; m+=[(mt,h+(k-h)*.41),(ms,k+(an-k)*.446),(mf,(an+to)/2)]
    for a in (12,15): s,e,w=J[a:a+3]; m+=[(.0271,s+(e-s)*.577),(.0162,e+(w-e)*.457),(.0061,w+u(w-e)*.08)]
    return sum(a*b for a,b in m)/sum(a for a,_ in m)
def fit(T,Z):
    "gravity that this path shows, and the largest distance from a true parabola"
    c=np.polyfit(T,Z,2); g0=np.polyfit(T,np.array(Z)+4.905*np.array(T)**2,1); return -2*c[0],float(np.abs(np.polyval(g0,T)-(np.array(Z)+4.905*np.array(T)**2)).max())
FLY=dict(s02=[('long jump flight',5.65,5+1.0*2.6,2.6)],s04=[('high jump flight',5.05,5+.88*3.2,3.2)],s08=[('vault, after letting go of the pole',8.45+1.68*1.72,8.45+2.60*1.72,1.72)])
for n in ARG:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    A.all=[]; sec,mk=film.SCENES[n]; f=mk(); L={}; ob={}
    for i in range(sec*24):
        for a in A.all: a.log=None
        A.now[:]=[n,i]; f(i/24)
        for a in A.all: L.setdefault(a.name,[]).append(a.log)
        for o in bpy.data.objects:
            if o.name in ('shot','discus','jav'): ob.setdefault(o.name,[]).append(np.array(o.location))
    bad={}; 
    def rep(name,what,t,v): bad.setdefault((name,what),[]).append((t,v))
    for name,Q in L.items():
        for i,q in enumerate(Q):
            if q is None: continue
            J=q['J']; t=i/24
            if abs(J[0][1])>30 or J[0][0]<-55: continue
            for k,b in (('L',4),('R',8)):
                h,kn,an,to=J[b:b+4]; flex=180-ang(h-kn,an-kn); fw=q['Rp']@np.array((1,0,0)); side=q['Rp']@np.array((0,1,0)); bend=np.cross(kn-h,an-kn)
                if flex>12 and u(bend).dot(side)<-.4: rep(name,'knee '+k+' bends the wrong way',t,round(float(u(bend).dot(side)),2))
                if flex>150: rep(name,'knee '+k+' bent too far',t,round(flex))
                hipf=ang(h-kn,q['Rp']@np.array((0,0,1))); ab=abs(np.degrees(np.arcsin(np.clip(u(kn-h).dot(side),-1,1))))
                if ab>(90 if n=='s06' else 62): rep(name,'hip '+k+' spread too wide',t,round(ab))
                fv=np.array((np.cos(q['fy'][k=='R']),np.sin(q['fy'][k=='R']),0)); kd=(kn-(h+an)/2); kd[2]=0
                if flex>25 and np.linalg.norm(kd)>.15 and to[2]<.12 and ang(fv,kd)>60: rep(name,'foot '+k+' points away from knee',t,round(ang(fv,kd)))
                foot=ang(an-kn,to-an)
                if foot>125 or foot<0: rep(name,'ankle '+k+' angle',t,round(foot))
                if min(an[2],to[2])<(-.16 if n=='s02' and 7.5<t<9 else -.03): rep(name,'foot '+k+' under ground',t,round(float(min(an[2],to[2])),2))
                for a_,b_,ln in ((h,kn,.45),(kn,an,.45)):
                    if abs(np.linalg.norm(a_-b_)-ln)>.015: rep(name,'leg bone length',t,round(float(np.linalg.norm(a_-b_)),3))
            for k,b,H in (('L',12,'hL'),('R',15,'hR')):
                s,e,w=J[b:b+3]; flex=180-ang(s-e,w-e); wr=ang(q[H][:,2],q['fa'][k][:,2])
                if flex>150: rep(name,'elbow '+k+' bent too far',t,round(flex))
                kz=(w+q[H][:,2]*.09)[2]-.012
                if min(kz,w[2]-.025)<-.01: rep(name,'hand '+k+' under ground',t,round(float(min(kz,w[2]-.025)),3))
                if wr>88: rep(name,'wrist '+k+' bent too far',t,round(wr))
                bk=u(e-s).dot(q['Rc']@np.array((-1,0,0))); 
                if bk>.93: rep(name,'shoulder '+k+' too far back',t,round(float(bk),2))
                tw=ang(q[H][:,1]-q[H][:,2]*q[H][:,1].dot(q['fa'][k][:,2]),q['fa'][k][:,1])
                if tw>125: rep(name,'forearm '+k+' twisted too far',t,round(tw))
                if i and Q[i-1] is not None and not any(i-1<c*24<=i for c in CUT[n]):
                    D=q[H]@Q[i-1][H].T; g=np.degrees(np.arccos(np.clip((np.trace(D)-1)/2,-1,1)))
                    if g>50: rep(name,'hand '+k+' flips',t,round(float(g)))
            nk=ang(q['Rh']@np.array((0,0,1)),q['Rc']@np.array((0,0,1)));
            if nk>62: rep(name,'neck bent too far',t,round(nk))
            ty=ang(q['Rh']@np.array((1,0,0)),q['Rc']@np.array((1,0,0)))
            if ty>88: rep(name,'head turned too far',t,round(ty))
            pc=q['Rc'].T@q['Rp']; tw=np.degrees(np.arctan2(pc[1,0]-pc[0,1],pc[0,0]+pc[1,1]))
            if abs(tw)>60: rep(name,'waist twisted too far',t,round(float(tw)))
    print(f'== {n}: {len(bad)} kinds of finding')
    for (nm,w),v in sorted(bad.items()): m=max(v,key=lambda x:abs(x[1])); print(f'   {nm:9s} {w:34s} {len(v):4d} frames, {v[0][0]:.2f}-{v[-1][0]:.2f} s, worst {m[1]} at {m[0]:.2f}')
    H=L.get('Hero') or L.get('Younger')
    for lab,a,b,sl in FLY.get(n,[]):
        I=[i for i in range(int(a*24)+1,int(b*24)) if H[i]]; C=np.array([com(H[i]['J']) for i in I]); T=(np.array(I)/24-a)/sl; g,r=fit(T,C[:,2]); vx=np.polyfit(T,C[:,0],1); rx=np.abs(np.polyval(vx,T)-C[:,0]).max(); print(f'   PHYS {lab}: gravity {g:.1f} (real 9.8), off a true parabola by {r*100:.0f} cm up/down, {rx*100:.0f} cm along, speed {vx[0]:.1f} m/s, peak {C[:,2].max():.2f} m')
    def over(lab,xb,zb,a,b,need):
        "smallest height of any limb or the trunk above the bar while it is over the bar"
        m=(999,0,'')
        for i in range(int(a*24),int(b*24)):
            if not H[i]: continue
            J=H[i]['J']; q0=lambda i_:J[i_]
            for nm,p_,q_,r in (('trunk',J[0],J[1],.11),('head',J[1],J[1]+u(J[3])*.27,.09),*[(k+'thigh',J[c],J[c+1],.075) for k,c in (('L ',4),('R ',8))],*[(k+'shin',J[c+1],J[c+2],.05) for k,c in (('L ',4),('R ',8))],*[(k+'foot',J[c+2],J[c+3],.045) for k,c in (('L ',4),('R ',8))],*[(k+'arm',J[c],J[c+1],.045) for k,c in (('L ',12),('R ',15))],*[(k+'forearm',J[c+1],J[c+2],.04) for k,c in (('L ',12),('R ',15))]):
                if (p_[0]-xb)*(q_[0]-xb)<=0 and abs(p_[0]-q_[0])>1e-6: z=(p_+(q_-p_)*(xb-p_[0])/(q_[0]-p_[0]))[2]-r-zb; m=min(m,(round(float(z)*100),round(i/24,2),nm))
        print(f'   PHYS {lab}: lowest part passes {m[0]} cm above it ({m[2]} at {m[1]} s)','' if m[0]>=need else '<-- TOUCHES')
    if n=='s04': over('high jump bar',50,2.095,5.05,8.2,0)
    if n=='s08': over('vault bar',50.45,5.015,8.45+1.5*1.72,13,0)
    if n=='s06':
        for t0,t1,sl in ((0,5,1.),(5,8,.8)):
            X_=[(i,H[i]['J']) for i in range(int(t0*24)+1,int(t1*24))]
            for hx in [13.72+9.14*k for k in range(10)]:
                I=[(i,J) for i,J in X_ if -1.55<J[0][0]-hx<1.33]
                if len(I)<5 or (t0==5 and abs(hx-68.56)<.1): continue
                T=np.array([i/24*sl for i,_ in I]); g,r=fit(T,[com(J)[2] for _,J in I]); print(f'   PHYS hurdle at {hx:.1f} m: gravity {g:.1f}, off a parabola {r*100:.0f} cm'); over(f'hurdle {hx:.1f}',hx,1.067,I[0][0]/24,(I[-1][0]+1)/24,-1)
    np.save(os.path.join(os.environ.get('WORK','/tmp'),f'aud_{n}.npy'),dict(L=L,ob=ob),allow_pickle=True)
