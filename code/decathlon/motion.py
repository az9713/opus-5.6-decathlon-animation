"""Motion core: skeleton, forward kinematics, body mass model, retargeting from motion capture, physics solver.
World axes: X = direction of travel, Y = athlete's left, Z = up. Metres, seconds. HZ frames per second."""
import json, os, glob, numpy as np
from scipy.spatial.transform import Rotation as Rot, Slerp
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu
from scipy.ndimage import gaussian_filter1d
HERE=os.path.dirname(os.path.abspath(__file__)); HZ=60.; G=9.81
SK=json.load(open(HERE+'/assets/skeleton.json'))
MOCAP=HERE+'/assets/mocap/'
SEG=['pelvis','chest','head']+[s+q for q in ('L','R') for s in ('uarm','farm','hand','thigh','shin','foot','toe')]
SI={s:i for i,s in enumerate(SEG)}
unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def frame(a,b):
    "rotation matrix whose first column is a, second is b made square to a"
    a=unit(a); b=unit(b-(b*a).sum(-1,keepdims=True)*a); return np.stack([a,b,np.cross(a,b)],-1)
REST=np.array([[0,-1,0],[1,0,0],[0,0,1]],float)      # rest body faces -Y in Blender: columns=(fwd,left,up) after transpose
FWD0,LEFT0,UP0=np.array([0,-1.,0]),np.array([1.,0,0]),np.array([0,0,1.])
F0=np.stack([FWD0,LEFT0,UP0],-1)                      # (forward,left,up) of the rest body
def rx(axis,deg): return Rot.from_rotvec(np.asarray(axis,float)*np.radians(deg)[...,None] if np.ndim(deg) else np.asarray(axis,float)*np.radians(deg)).as_matrix()

class Body:
    "one athlete: rest joints from the MakeHuman rig + de Leva (1996) male segment masses"
    def __init__(s,name='hero'):
        d=SK[name]; s.name=name; B=d['bones']; s.h=d['height']; s.palm={}; H=lambda b:np.array(B[b][0]); s.H=H; s.B=B
        s.J={}                                        # rest joint positions
        for q in 'LR':
            s.J.update({'hip'+q:H('upperleg01.'+q),'knee'+q:H('lowerleg01.'+q),'ankle'+q:H('foot.'+q),'sho'+q:H('upperarm01.'+q),'elb'+q:H('lowerarm01.'+q),'wri'+q:H('wrist.'+q)})
            s.J['ball'+q]=np.array([s.J['ankle'+q][0]+(.012 if q=='L' else -.012),s.J['ankle'+q][1]-.128,.022]); s.J['heel'+q]=s.J['ankle'+q]*[1,1,0]+[0,.052,.022]; s.J['tip'+q]=s.J['ball'+q]+[0,-.078,0]
            s.J['fing'+q]=s.J['wri'+q]+unit(s.J['wri'+q]-s.J['elb'+q])*.095
        s.R0={}                                       # rest frames (long axis, flexion axis)
        for q,sg in (('L',1),('R',-1)):
            J=s.J; s.R0['thigh'+q]=frame(J['knee'+q]-J['hip'+q],LEFT0); s.R0['shin'+q]=frame(J['ankle'+q]-J['knee'+q],LEFT0)
            s.R0['foot'+q]=frame(J['ball'+q]*[1,1,0]-J['ankle'+q]*[1,1,0],LEFT0)
            u=J['elb'+q]-J['sho'+q]; f=J['wri'+q]-J['elb'+q]; ax=unit(np.cross(f,u)); s.R0['uarm'+q]=frame(u,ax); s.R0['farm'+q]=frame(f,ax); s.eax=ax   # elbow axis points to the athlete's left when the arm hangs
        for q in 'LR':                                # palm normal at rest: away from the back of the hand
            i,p,k=[np.array(B[f'finger{f}-1.{q}'][0]) for f in (2,5,3)]; f=unit(k-s.J['wri'+q]); v=np.cross(f,unit(i-p)); v*=np.sign(-v[2]); s.palm[q]=unit(v); s.J['fing'+q]=s.J['wri'+q]+(k-s.J['wri'+q])*1.05
        s.leg=np.linalg.norm(s.J['kneeL']-s.J['hipL'])+np.linalg.norm(s.J['ankleL']-s.J['kneeL'])
        s.SP=['root','spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03','head']
    def spine(s,R):
        "world rotation of every spine and neck bone, bending spread along the chain"
        P,C,Hd=R[:,0],R[:,1],R[:,2]; f=lambda A,B,w:(Rot.from_matrix(A)*Rot.from_rotvec((Rot.from_matrix(A).inv()*Rot.from_matrix(B)).as_rotvec()*w)).as_matrix()
        return dict(root=P,spine05=f(P,C,.12),spine04=f(P,C,.32),spine03=f(P,C,.56),spine02=f(P,C,.82),spine01=C,neck01=f(C,Hd,.2),neck02=f(C,Hd,.45),neck03=f(C,Hd,.75),head=Hd)
    def clav(s,R,q):
        "shoulder blade follows the arm: one third of arm elevation beyond 45 degrees"
        sg=1 if q=='L' else -1; C=R[:,1]; d=np.einsum('nji,nj->ni',C,R[:,SI['uarm'+q]]@s.R0['uarm'+q][:,0]); el=np.degrees(np.arccos(np.clip(-d[:,2],-1,1)))
        up=np.clip((el-45)/3,0,36); pro=np.clip(-d[:,1],-1,1)*16*np.clip(np.sin(np.radians(el)),0,1)+30*np.clip(-sg*d[:,0]/.8,0,1)     # forward swing, more when the arm crosses the chest
        return C@rx(FWD0,sg*up)@rx(UP0,-sg*pro)
    def fk(s,root,R):
        "root (n,3), R (n,17,3,3) world rotation of each segment -> joint positions"
        H=s.H; sp=s.spine(R); o={'root':root}; p=root
        for a,b in zip(s.SP,s.SP[1:]): p=p+sp[a]@(H(b)-H(a)); o[b]=p
        o['top']=o['head']+sp['head']@np.array([0,.0,.175]); o['neck']=o['neck01']; J=s.J
        for q in 'LR':
            cl=s.clav(R,q); c=o['spine01']+sp['spine01']@(H('clavicle.'+q)-H('spine01')); o['clav'+q]=c; o['Rclav'+q]=cl
            o['sho'+q]=c+cl@(J['sho'+q]-H('clavicle.'+q)); g=lambda n:R[:,SI[n+q]]
            o['elb'+q]=o['sho'+q]+g('uarm')@(J['elb'+q]-J['sho'+q]); o['wri'+q]=o['elb'+q]+g('farm')@(J['wri'+q]-J['elb'+q]); o['fing'+q]=o['wri'+q]+g('hand')@(J['fing'+q]-J['wri'+q])
            o['hip'+q]=root+R[:,0]@(J['hip'+q]-H('root')); o['knee'+q]=o['hip'+q]+g('thigh')@(J['knee'+q]-J['hip'+q]); o['ankle'+q]=o['knee'+q]+g('shin')@(J['ankle'+q]-J['knee'+q])
            o['ball'+q]=o['ankle'+q]+g('foot')@(J['ball'+q]-J['ankle'+q]); o['heel'+q]=o['ankle'+q]+g('foot')@(J['heel'+q]-J['ankle'+q]); o['tip'+q]=o['ball'+q]+g('toe')@(J['tip'+q]-J['ball'+q])
        return o
    # mass fraction, from joint, to joint, centre fraction, gyration radius fraction (across, along)
    MASS=[('trunk',.4346,None,None,.5,.35,.19),('head',.0694,'neck','top',.52,.31,.26)]+[(a+q,m,b+q,c+q,f,k,l) for q in 'LR' for a,m,b,c,f,k,l in
        (('uarm',.0271,'sho','elb',.577,.277,.158),('farm',.0162,'elb','wri',.457,.27,.12),('hand',.0061,'wri','fing',.6,.5,.3),('thigh',.1416,'hip','knee',.41,.329,.149),('shin',.0433,'knee','ankle',.446,.25,.10),('foot',.0137,'heel','tip',.44,.25,.12))]
    def parts(s,o):
        M=[];P=[];K=[]
        for n,m,a,b,f,k,l in s.MASS:
            A,B_=((o['hipL']+o['hipR'])/2,o['spine01']*.35+(o['shoL']+o['shoR'])*.325) if n=='trunk' else (o[a],o[b])
            if n=='trunk': f=.53
            M.append(m); P.append(A+(B_-A)*f); L=np.linalg.norm(B_-A,axis=-1); K.append((k*L,l*L,unit(B_-A)))
        M=np.array(M); return M/M.sum(),P,K
    def com(s,o): M,P,_=s.parts(o); return sum(m*p for m,p in zip(M,P))
    def segrot(s,R):
        "rotation used for the spin of each mass part"
        t=(Rot.from_matrix(R[:,0])*Rot.from_rotvec((Rot.from_matrix(R[:,0]).inv()*Rot.from_matrix(R[:,1])).as_rotvec()*.5)).as_matrix()
        return [t,R[:,2]]+[R[:,SI[a+q]] for q in 'LR' for a in ('uarm','farm','hand','thigh','shin','foot')]
    def angmom(s,root,R,hz=HZ):
        "angular momentum about the centre of mass per kg of body mass, and the inertia tensor"
        o=s.fk(root,R); M,P,K=s.parts(o); c=sum(m*p for m,p in zip(M,P)); n=len(root); H=np.zeros((n,3)); I=np.zeros((n,3,3)); vc=np.gradient(c,axis=0)*hz
        for m,p,(kt,kl,ax),Rs in zip(M,P,K,s.segrot(R)):
            v=np.gradient(p,axis=0)*hz-vc; r=p-c; aa=np.einsum('ni,nj->nij',ax,ax); Is=m*(kt[:,None,None]**2*(np.eye(3)-aa)+kl[:,None,None]**2*aa)
            w=np.zeros((n,3)); Rr=Rot.from_matrix(Rs); w[1:-1]=(Rr[2:]*Rr[:-2].inv()).as_rotvec()*hz/2; w[0]=w[1]; w[-1]=w[-2]
            H+=m*np.cross(r,v)+np.einsum('nij,nj->ni',Is,w); I+=Is+m*((r*r).sum(-1)[:,None,None]*np.eye(3)-np.einsum('ni,nj->nij',r,r))
        return H,I,c
    # ---- two-bone reach
    def reach(s,R,o,q,limb,target,pole=None):
        "turn a limb so that its end lands on target; keeps the current bending plane unless pole is given"
        a,b,c,u,l=(('hip','knee','ankle','thigh','shin') if limb=='leg' else ('sho','elb','wri','uarm','farm')); J=s.J
        L1=np.linalg.norm(J[b+q]-J[a+q]); L2=np.linalg.norm(J[c+q]-J[b+q]); A=o[a+q]; d=target-A; D=np.linalg.norm(d,axis=-1); Dc=np.clip(D,abs(L1-L2)*1.02+.05,(L1+L2)*.9995); n=unit(d)
        old=R[:,SI[u+q]]@s.R0[u+q]; side=pole if pole is not None else (o[b+q]-A); perp=side-(side*n).sum(-1,keepdims=True)*n
        fwdish=np.cross(old[:,:,1],n)*(-1 if limb=='leg' else 1); w=np.clip(np.linalg.norm(perp,axis=-1,keepdims=True)/.06,0,1)*(limb!='leg'); perp=unit(unit(perp)*w+unit(fwdish)*(1-w)) if pole is None else unit(perp)
        x=(L1**2-L2**2+Dc**2)/(2*Dc); y=np.sqrt(np.maximum(L1**2-x**2,0)); K=A+n*x[:,None]+perp*y[:,None]; E=A+n*Dc[:,None]
        ax=np.cross(perp,n)*(1 if limb=='leg' else -1); ax=ax*np.sign((ax*old[:,:,1]).sum(-1,keepdims=True)+1e-9) if pole is None else ax
        R[:,SI[u+q]]=frame(K-A,ax)@s.R0[u+q].T; R[:,SI[l+q]]=frame(E-K,ax)@s.R0[l+q].T
        return R

def load(path,warp=None,sm=.8):
    "marker file -> dict of joint centres, turned so that the athlete travels along +X"
    # clips recorded on 2025-01-26 fall at 4 g if read at 60 frames per second, so they are 30-frame clips; they are not used
    assert '20250126' not in path
    x=np.load(path).astype(float)/1000; x=gaussian_filter1d(x,sm,axis=0,mode='nearest'); d=x[-1,0]-x[0,0]
    if d[0]<0: x[...,:2]*=-1
    if warp:                                          # (frame a, frame b, factor): play a..b faster, eased in and out
        a,b,f=warp; i=np.arange(len(x)); rate=1+(f-1)*np.exp(-np.maximum(np.maximum(a-i,i-b),0)**2/50.); T=np.r_[0,np.cumsum(1/rate)[:-1]]; u=np.interp(np.arange(int(T[-1])),T,i); j=np.minimum(u.astype(int),len(x)-2); w=(u-j)[:,None,None]; x=x[j]*(1-w)+x[j+1]*w
    return x
MK=dict(PELVIS=0,RASI=4,RPSI=5,RHIP=6,RKNE=9,RKNM=10,RKNL=11,RANK=15,RANM=16,RANL=17,RHEL=18,RTOE=19,RBAM=20,RMT5=21,LASI=22,LPSI=23,LHIP=24,LKNE=27,LKNM=28,LKNL=29,LANK=33,LANM=34,LANL=35,LHEL=36,LTOE=37,LBAM=38,LMT5=39,XIPH=40,T10=41,CLAV=45,C7=46,EARC=47,NAS=48,BHED=49,REAR=50,LEAR=51,VERT=52,LSHO=53,LELB=58,LELL=60,LELM=61,LWRT=62,LWSL=63,LWSM=64,LHND=65,RSHO=68,RELB=73,RELL=75,RELM=76,RWRT=77,RWSL=78,RWSM=79,RHND=80)
def scale_of(x,body): return body.leg/np.median(sum(np.linalg.norm(x[:,MK[a]]-x[:,MK[b]],axis=-1) for a,b in (('LKNE','LHIP'),('LANK','LKNE'))))
def retarget(x,body,headpitch=17.,sm=.7):
    "markers -> (root, segment rotations, foot contact) for this body"
    # dynamic similarity: a body sc times larger falls for sqrt(sc) times longer, so the clip is stretched by that factor
    sc=scale_of(x,body); n=int((len(x)-1)*np.sqrt(sc))+1; t=np.arange(n)/np.sqrt(sc); i=np.minimum(t.astype(int),len(x)-2); u=(t-i)[:,None,None]; x=x[i]*(1-u)+x[i+1]*u
    m={k:x[:,i] for k,i in MK.items()}; R=np.zeros((n,len(SEG),3,3)); S=lambda name,M:R.__setitem__((slice(None),SI[name]),M)
    f=(m['LASI']+m['RASI']-m['LPSI']-m['RPSI']); l=m['LASI']-m['RASI']+m['LPSI']-m['RPSI']; P=frame(l,f); P=np.stack([P[:,:,1],P[:,:,0],np.cross(P[:,:,1],P[:,:,0])],-1)
    S('pelvis',P@rx([0,1.,0],-9.)@F0.T)               # neutral pelvis: front spines ~9 degrees lower than the back ones
    up=(m['CLAV']+m['C7']-m['XIPH']-m['T10']); f=(m['CLAV']+m['XIPH']-m['C7']-m['T10']); U=frame(up,f); S('chest',np.stack([U[:,:,1],np.cross(U[:,:,0],U[:,:,1]),U[:,:,0]],-1)@F0.T)
    l=m['LEAR']-m['REAR']; f=m['NAS']-(m['LEAR']+m['REAR'])/2; Q=frame(l,f); Q=np.stack([Q[:,:,1],Q[:,:,0],np.cross(Q[:,:,1],Q[:,:,0])],-1); S('head',Q@rx([0,1.,0],headpitch)@F0.T)
    for q,sg in (('L',1),('R',-1)):
        k=lambda a:m[q+a]; ax=(k('KNL')-k('KNM'))*sg
        th,shn=k('KNE')-k('HIP'),k('ANK')-k('KNE'); bend=np.linalg.norm(np.cross(unit(th),unit(shn)),axis=-1,keepdims=True); hinge=unit(np.cross(unit(shn),unit(th))); hinge*=np.sign((hinge*ax).sum(-1,keepdims=True)); w=np.clip((bend-.3)/.4,0,1); ax=unit(unit(ax)*(1-w)+hinge*w)
        S('thigh'+q,frame(th,ax)@body.R0['thigh'+q].T); S('shin'+q,frame(shn,ax)@body.R0['shin'+q].T)
        ball=(k('BAM')+k('MT5'))/2; fd=ball-k('HEL'); fl=(k('MT5')-k('BAM'))*sg; S('foot'+q,frame(fd,fl)@body.R0['foot'+q].T)
        u,fo=k('ELB')-k('SHO'),k('WRT')-k('ELB'); ax=(k('ELL')-k('ELM'))*sg; hinge=np.cross(unit(fo),unit(u)); b=np.linalg.norm(hinge,axis=-1,keepdims=True); hinge=unit(hinge); w=np.clip((b-.2)/.3,0,1); ax=unit(unit(ax)*np.sign((ax*hinge).sum(-1,keepdims=True))*(1-w)+hinge*w)
        S('uarm'+q,frame(u,ax)@body.R0['uarm'+q].T); wx=(k('WSL')-k('WSM')); ref=frame(fo,ax)
        S('farm'+q,ref@body.R0['farm'+q].T); S('hand'+q,frame(unit(k('HND')-k('WRT'))+unit(fo)*.6,ax)@body.R0['farm'+q].T)
    for q in 'LR': R[:,SI['toe'+q]]=R[:,SI['foot'+q]]
    R=smooth_rot(R,sm); hipc=(body.J['hipL']+body.J['hipR'])/2-body.H('root')
    root=(m['LHIP']+m['RHIP'])/2*sc-R[:,0]@hipc; con={}
    for q in 'LR':                                     # a foot is on the ground when ball or toe is low and slow
        z=np.minimum((m[q+'BAM'][:,2]+m[q+'MT5'][:,2])/2,m[q+'TOE'][:,2]); v=np.linalg.norm(np.gradient((m[q+'BAM']+m[q+'MT5'])/2,axis=0)*HZ,axis=-1); con[q]=close((z<np.percentile(z,3)+.045)&(v<1.9))
    return root,R,con,sc
def close(c,k=2):
    "fill gaps and drop blips shorter than k frames"
    c=c.copy()
    for val in (True,False):
        i=0
        while i<len(c):
            j=i
            while j<len(c) and c[j]==c[i]: j+=1
            if c[i]!=val and j-i<=k and i>0 and j<len(c): c[i:j]=val
            i=j
    return c
def runs(c):
    e=np.flatnonzero(np.diff(np.r_[0,c.astype(int),0])); return list(zip(e[::2],e[1::2]))
def smooth_rot(R,s):
    n,k=R.shape[:2]; q=Rot.from_matrix(R.reshape(-1,3,3)).as_quat().reshape(n,k,4)
    for i in range(1,n): q[i]*=np.where((q[i]*q[i-1]).sum(-1,keepdims=True)<0,-1,1)
    if s: q=gaussian_filter1d(q,s,axis=0,mode='nearest')
    return Rot.from_quat(q.reshape(-1,4)).as_matrix().reshape(n,k,3,3)
def toes(R,o,con,body):
    "toe segment stays flat on the ground while the heel lifts"
    for q in 'LR':
        F=R[:,SI['foot'+q]]; fd=F@FWD0; flat=fd*[1,1,0]; T=frame(flat,F@LEFT0); T=np.stack([T[:,:,0],T[:,:,1],T[:,:,2]],-1)@np.stack([FWD0,LEFT0,np.cross(FWD0,LEFT0)],-1).T
        pit=np.degrees(np.arcsin(np.clip(-fd[:,2],-1,1))); w=np.clip(1-(o['ball'+q][:,2]-.022)/.06,0,1)*np.clip(pit/5,0,1)
        w=np.where(pit>62,w*62/np.maximum(pit,1),w); R[:,SI['toe'+q]]=(Rot.from_matrix(F)*Rot.from_rotvec((Rot.from_matrix(F).inv()*Rot.from_matrix(T)).as_rotvec()*w[:,None])).as_matrix()
    return R
def solve(root,R,con,body,air=None,anchors=None,iters=6,w_pos=.02,w_air=30.,floor=.022,w_foot=25.,ground=None):
    """Physics solver. Finds the root path so that
      * while no foot touches the ground the centre of mass falls freely (a = -g),
      * each planted foot stays on one spot,
      * the path otherwise stays near the captured one and is smooth.  Legs then reach the exact foot spots."""
    n=len(root); R=R.copy(); o=body.fk(root,R); air=~(con['L']|con['R']) if air is None else air; ground=ground or (lambda x:0.)
    spots={q:[] for q in 'LR'}; R0=R.copy(); ref=root.copy()
    for q in 'LR':
        for a,b in runs(con[q]):
            mid=slice(a,b) if b-a<4 else slice(a+1,b-1); p=np.median(o['ball'+q][mid],0) if anchors is None else np.array(anchors[q][len(spots[q])]); p=np.array([p[0],p[1],floor+ground(p[0])]); spots[q].append((a,b,p))
    # ankle offset while planted keeps the captured foot angle but never sinks heel or toe
    for q in 'LR':
        F=R[:,SI['foot'+q]]
        for a,b,p in spots[q]:
            for i in range(a,b):
                hz=(F[i]@(body.J['heel'+q]-body.J['ball'+q]))[2]
                if hz<0:                               # heel would go through the ground: flatten the foot
                    d=F[i]@FWD0; pit=np.arcsin(np.clip(d[2],-1,1)); ax=unit(np.cross(d,[0,0,1.])); 
                    F[i]=Rot.from_rotvec(-ax*max(pit,0)).as_matrix()@F[i]
    push=np.zeros(n,bool)                              # frames on the ground where the body would have to be pulled down: not allowed
    for it in range(iters):
        o=body.fk(root,R); c=body.com(o)-root;
        if it: ac=np.r_[0,np.diff((c+root)[:,2],2),0]*HZ**2; push|=(ac<-7.5)&~air
        I=[];Jc=[];V=[];B=[];r=0
        def row(js,vs,b): 
            nonlocal r; I.extend([r]*len(js)); Jc.extend(js); V.extend(vs); B.append(b); r+=1
        dt2=1/HZ**2; g=np.array([0,0,-G])
        for i in range(n): row([i],[w_pos if air[i] else w_pos*3],ref[i]*(w_pos if air[i] else w_pos*3))
        for i in range(1,n-1):
            acc=(c[i+1]-2*c[i]+c[i-1])
            if air[i]: row([i-1,i,i+1],[w_air,-2*w_air,w_air],w_air*(g*dt2-acc))
            else:
                w=w_air if push[i] else .8; want=ref[i+1]-2*ref[i]+ref[i-1]; want=np.array([want[0],want[1],-7.2*dt2-acc[2]]) if push[i] else want; row([i-1,i,i+1],[w,-2*w,w],w*want)
        for q in 'LR':
            for a,b,p in spots[q]:
                for i in range(a,b):
                    want=p-(o['ball'+q][i]-o['hip'+q][i])-(o['hip'+q][i]-root[i]); k=w_foot*.02*(1 if con['L'][i]!=con['R'][i] else .5); row([i],[k],want*k)
        A=coo_matrix((V,(I,Jc)),shape=(r,n)).tocsc(); B=np.array(B); root=splu((A.T@A).tocsc()).solve(A.T@B)
        R=ease(root,unground(root,feet(root,R0,R,spots,body,n),body,con),body,con)
    o=body.fk(root,R); R=toes(R,o,con,body); return root,R,spots
def feet(root,R0,R,spots,body,n,blend=7):
    "legs reach the planted spots; the correction fades in and out during the swing"
    R=R0.copy(); o=body.fk(root,R)
    for q in 'LR':
        off=np.zeros((n,3)); w=np.full(n,np.nan)
        F=R[:,SI['foot'+q]]
        for a,b,p in spots[q]:
            for i in range(a,b): off[i]=p-F[i]@(body.J['ball'+q]-body.J['ankle'+q])-o['ankle'+q][i]; w[i]=1
        idx=np.flatnonzero(~np.isnan(w))
        if not len(idx): continue
        t=np.arange(n)
        for i in t[np.isnan(w)]:
            j=np.searchsorted(idx,i); s=np.zeros(3)
            if j>0: u=np.clip((i-idx[j-1])/blend,0,1); s+=off[idx[j-1]]*(1-u*u*(3-2*u))
            if j<len(idx): u=np.clip((idx[j]-i)/blend,0,1); s+=off[idx[j]]*(1-u*u*(3-2*u))
            off[i]=s
        body.reach(R,o,q,'leg',o['ankle'+q]+off)
    return R
def ease(root,R,body,con):
    "the leg may not snap straight in one frame at toe-off: smooth the hip-ankle distance close to the end of each contact"
    o=body.fk(root,R); n=len(root); t=np.arange(n)
    for q in 'LR':
        v=o['ankle'+q]-o['hip'+q]; D=np.linalg.norm(v,axis=1); w=np.zeros(n)
        for a,b in runs(con[q]):
            if b<n: w=np.maximum(w,np.clip((8-np.abs(t-(b-.5)))/5,0,1))
        body.reach(R,o,q,'leg',o['hip'+q]+v*(1+w*(gaussian_filter1d(D,EASE)/D-1))[:,None])
    return R
EASE=1.6
def unground(root,R,body,con,a=0,b=None,floor=.016):
    "a swinging foot may not pass through the ground: tilt the foot, then lift the ankle"
    n=len(root); b=b or n; o=body.fk(root,R)
    for q in 'LR':
        F=R[:,SI['foot'+q]]
        for i in range(a,b):
            if con[q][i] and o['heel'+q][i,2]<floor-.004:
                d=F[i]@FWD0; F[i]=Rot.from_rotvec(-unit(np.cross(d,[0,0,1.]))*max(np.arcsin(np.clip(d[2],-1,1)),0)).as_matrix()@F[i]
        P=o['ankle'+q].copy(); bl=F@(body.J['ball'+q]-body.J['ankle'+q]); hl=F@(body.J['heel'+q]-body.J['ankle'+q]); tp=F@(body.J['tip'+q]-body.J['ankle'+q])
        dz=np.zeros(n); lo=np.minimum(np.minimum(bl,hl)[:,2],tp[:,2]+.012)+P[:,2]; dz[a:b]=np.maximum(floor-lo,0)[a:b]; dz=np.maximum(dz,gaussian_filter1d(dz,1.5)); dz[con[q]]=0
        fix=con[q]&(dz==0); tgt=P+np.stack([0*dz,0*dz,dz],1)
        if con[q].any():                              # a flattened planted foot keeps its ball on the spot
            m=con[q].copy(); m[:a]=False; m[b:]=False; tgt[m]=(o['ball'+q]-bl)[m]
        w=(np.linalg.norm(tgt-P,axis=1)>1e-4)
        if w.any(): R2=body.reach(R.copy(),o,q,'leg',tgt); R[w]=np.where(np.isin(np.arange(len(SEG)),[SI['thigh'+q],SI['shin'+q]])[None,:,None,None],R2[w],R[w])
    return R
def ground_clamp(root,R,body,floor=.022):
    o=body.fk(root,R); return min(o[k+q][:,2].min() for k in ('ball','heel') for q in 'LR')-floor
def spin(root,R,body,a,b,H=None,hold=None):
    """Free flight a..b: the shape (joint angles) is given; find the whole-body rotation that keeps angular momentum constant."""
    R=R.copy(); root=root.copy(); h,I,c=body.angmom(root,R); H=h[a:a+1].mean(0) if H is None else np.asarray(H,float); Q=np.eye(3)
    rel=R[a:b].copy(); rl=root[a:b]-c[a:b]
    hs,Is,_=body.angmom(root,R)                       # angular momentum of the shape as posed
    for i in range(a,b):
        w=np.linalg.solve(Q@Is[i]@Q.T,H-Q@hs[i])      # extra turn rate needed
        if i>a: Q=Rot.from_rotvec(w/HZ).as_matrix()@Q
        R[i]=Q@rel[i-a]; root[i]=c[i]+Q@rl[i-a]
    return root,R
def steady(root,R,con,body,passes=3):
    "captured flights: remove measurement drift so that angular momentum is constant, with no net change of attitude at landing"
    air=~(con['L']|con['R'])
    for _ in range(passes):
        h,I,_=body.angmom(root,R); R1=R.copy()
        for a,e in runs(air):
            if e-a>25 and a>0 and e<len(R):
                a0,e0=a-1,e+1; J=np.linalg.inv(I[a0:e0]); H=np.linalg.solve(J.sum(0),np.einsum('nij,nj->i',J,h[a0:e0])); R1[a0:e0]=spin(root,R,body,a0,e0,H)[1][a0:e0]
        root,R,sp=solve(root,R1,con,body)
    return root,R,sp
def ang(a,b): return np.degrees(np.arccos(np.clip((unit(a)*unit(b)).sum(-1),-1,1)))
def joint_angles(o):
    "simple anatomical angles, degrees: 0 = straight"
    r={}
    for q in 'LR':
        r['knee'+q]=ang(o['knee'+q]-o['hip'+q],o['ankle'+q]-o['knee'+q]); r['elbow'+q]=ang(o['elb'+q]-o['sho'+q],o['wri'+q]-o['elb'+q])
    return r
def cycle(root,R,con,q='R',n=10,span=1,length=None):
    "cut one full stride out of a run and repeat it n times; the seam is faded over up to 12 frames"
    # the end of the stride fades into the recorded frames before its start (or the start fades out of the frames after its end), so the seam joins two real poses
    tds=[a for a,b in runs(con[q]) if a>1]; a,b=tds[0],tds[span]; L=b-a; Rc=R[a:b].copy(); pre,post=min(a,12,L//2),min(len(R)-b,12,L//2); N=max(pre,post); w=(np.arange(N)+1)/(N+1); w=w*w*(3-2*w)
    fade=lambda A,B,w:(Rot.from_matrix(A.reshape(-1,3,3))*Rot.from_rotvec((Rot.from_matrix(A.reshape(-1,3,3)).inv()*Rot.from_matrix(B.reshape(-1,3,3))).as_rotvec()*np.repeat(w,A.shape[1])[:,None])).as_matrix().reshape(A.shape)
    if pre>=post: Rc[L-N:]=fade(R[b-N:b],R[a-N:a],w)
    else: Rc[:N]=fade(R[a:a+N],R[b:b+N],w[::-1])
    step=root[b]-root[a]; rc=root[a:b]-root[a]-np.outer(np.arange(L)/L,step*[0,1,1]); step=step*[1,0,0]
    if length: rc[:,0]*=length/step[0]; step=step*length/step[0]
    Rn=np.concatenate([Rc]*n); rn=np.concatenate([rc+step*k for k in range(n)]); cn={k:np.concatenate([con[k][a:b]]*n) for k in 'LR'}
    return rn+[0,0,root[a][2]],Rn,cn,L,step[0]
def sample(root,R,t):
    "pose at any time t (seconds)"
    f=np.clip(np.asarray(t)*HZ,0,len(root)-1.001); i=f.astype(int); u=(f-i)[:,None]; rt=root[i]*(1-u)+root[i+1]*u; k=R.shape[1]; A=Rot.from_matrix(R[i].reshape(-1,3,3)); B=Rot.from_matrix(R[i+1].reshape(-1,3,3))
    return rt,(A*Rot.from_rotvec((A.inv()*B).as_rotvec()*np.repeat(u,k,0))).as_matrix().reshape(len(f),k,3,3)

def rig_quats(body,R):
    """segment rotations -> local bone rotations (quaternion wxyz) for the MakeHuman rig"""
    n=len(R); G=body.spine(R); I=np.eye(3)
    for q in 'LR':
        g=lambda k:R[:,SI[k+q]]; cl=body.clav(R,q); G['pelvis.'+q]=R[:,0]; G['clavicle.'+q]=G['shoulder01.'+q]=cl
        def untwist(par,ch,axis,w):                    # take a share of the twist out near the parent joint
            r=np.swapaxes(par,1,2)@ch; a=r@axis; v=np.cross(np.broadcast_to(axis,a.shape),a); sn=np.linalg.norm(v,axis=-1,keepdims=True); an=np.arctan2(sn,(a@axis)[:,None]); sw=Rot.from_rotvec(unit(v)*an).as_matrix(); tw=Rot.from_matrix(np.swapaxes(sw,1,2)@r).as_rotvec()
            return par@sw@Rot.from_rotvec(tw*w).as_matrix()
        ua=unit(body.J['elb'+q]-body.J['sho'+q]); fa=unit(body.J['wri'+q]-body.J['elb'+q]); ta=unit(body.J['knee'+q]-body.J['hip'+q])
        G['upperarm01.'+q]=untwist(cl,g('uarm'),ua,.5); G['upperarm02.'+q]=g('uarm'); G['lowerarm01.'+q]=g('farm'); G['lowerarm02.'+q]=untwist(g('farm'),g('hand'),fa,.6)
        # forearm bones keep the forearm direction; only the twist follows the hand
        r=np.swapaxes(g('farm'),1,2)@g('hand'); tw=Rot.from_matrix(np.swapaxes(untwist(g('farm'),g('hand'),fa,0.),1,2)@g('hand')).as_rotvec(); G['lowerarm02.'+q]=g('farm')@Rot.from_rotvec(tw*.6).as_matrix(); G['wrist.'+q]=g('hand')
        G['upperleg01.'+q]=untwist(R[:,0],g('thigh'),ta,.5); G['upperleg02.'+q]=g('thigh'); G['lowerleg01.'+q]=G['lowerleg02.'+q]=g('shin'); G['foot.'+q]=g('foot')
        for k in range(1,6):
            if f'toe{k}-1.{q}' in body.B: G[f'toe{k}-1.{q}']=g('toe')
    return G
