"""Realistic athlete body (MakeHuman, CC0) moved by our own skeleton (rig.py). Metres; forward +X, left +Y, up +Z."""
import json, re, numpy as np
from pathlib import Path
import os; MH=Path(os.environ.get('MH_DATA',Path(__file__).resolve().parent/'makehuman/data'))   # MakeHuman data folder
FACE={'head/head-fat-decr':.5,'head/head-oval':.4,'head/head-scale-horiz-decr':.22,'chin/chin-width-incr':.25,'chin/chin-prominent-incr':.2,'chin/chin-bones-incr':.35,'nose/nose-hump-incr':.18,'nose/nose-width2-decr':.2,'nose/nose-point-width-decr':.2,
 'mouth/mouth-upperlip-volume-incr':.25,'mouth/mouth-lowerlip-volume-incr':.25,'mouth/mouth-cupidsbow-incr':.3,'forehead/forehead-temple-decr':.15,**{f'cheek/{s}-cheek-bones-incr':.4 for s in 'lr'},**{f'cheek/{s}-cheek-volume-decr':.3 for s in 'lr'}}
SEG=['pelvis','sp5','sp4','sp3','sp2','chest','neck','neck2','neck3','head']+[a+'.'+q for q in 'LR' for a in ('thigh','shin','foot','clav','scap','upperarm','upperarm2','forearm','forearm2','hand')]; SI={k:i for i,k in enumerate(SEG)}
def seg_of(b):
    q=b[-2:] if b[-2:] in ('.L','.R') else ''; n=b[:-2] if q else b
    for keys,sg in ((('upperleg',),'thigh'),(('lowerleg',),'shin'),(('foot','toe'),'foot'),(('upperarm01',),'upperarm'),(('upperarm02',),'upperarm2'),(('lowerarm01',),'forearm'),(('lowerarm02',),'forearm2'),(('clavicle',),'clav'),(('shoulder',),'scap'),(('wrist','metacarpal','finger'),'hand')):
        if n.startswith(keys): return sg+q
    if n.startswith(('root','pelvis')): return 'pelvis'
    if n.startswith(('spine01','breast')): return 'chest'
    if n.startswith('spine'): return 'sp'+n[6]
    return {'neck01':'neck','neck02':'neck2','neck03':'neck3'}.get(n,'head')
def wsum(W,*names):
    "weight of whole limbs: 'upperarm.L' counts both halves of the upper arm"
    return W[:,[i for k,i in SI.items() if any(k==n or (n.count('.') and k.split('.')[-1]==n[-1] and k.split('.')[0].rstrip('23')==n[:-2]) or (n=='neck' and k.startswith('neck')) for n in names)]].sum(1)
HAND,FLEN,FAT=.915,.96,(1.0,1.08,1.14,1.24)      # hand size, finger length, finger thickness at the knuckle, the two joints and the tip
SEAT,FLAT=0.,.55       # sitting: extra skin help (not needed any more) and how flat the front of the shorts lies
# the shoulder girdle, degrees: collar bone up / shoulder blade on top of that when the arm is straight up; collar bone forward when the arm reaches forward
RISE,BLADE,REACH=28,22,16
SPINE=dict(sp5=.10,sp4=.30,sp3=.55,sp2=.80)       # how far each vertebra group has turned from the hips (0) to the chest (1)
VOLUME=.75                                        # share of dual quaternion skinning: joints keep their thickness when they bend and twist
unit=lambda a:a/(np.linalg.norm(a)+1e-12)
sst=lambda x,a,b:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
def quat(M):
    t=np.trace(M); q=np.array((1+t,M[2,1]-M[1,2],M[0,2]-M[2,0],M[1,0]-M[0,1]))
    if t<-.5:
        i=int(np.argmax(np.diag(M))); j,k=(i+1)%3,(i+2)%3; q=np.zeros(4); q[1+i]=1+M[i,i]-M[j,j]-M[k,k]; q[0]=M[k,j]-M[j,k]; q[1+j]=M[j,i]+M[i,j]; q[1+k]=M[k,i]+M[i,k]
    return q/np.linalg.norm(q)
def rmat(q): w,x,y,z=q/np.linalg.norm(q); return np.array(((1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)),(2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)),(2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y))))
def slerp(A,B,u):
    a,b=quat(A),quat(B); d=a.dot(b); b=b if d>=0 else -b; g=np.arccos(min(1,abs(d))); return rmat(a if g<1e-5 else (np.sin((1-u)*g)*a+np.sin(u*g)*b)/np.sin(g))
def swing(F,z):
    "turn frame F the short way until its third axis is z: no twist"
    c=np.cross(F[:,2],z); n=np.linalg.norm(c); return F if n<1e-7 else rodr(c/n,np.arctan2(n,F[:,2].dot(z)))@F
def rodr(a,g): K=np.array(((0,-a[2],a[1]),(a[2],0,-a[0]),(-a[1],a[0],0))); return np.eye(3)+np.sin(g)*K+(1-np.cos(g))*K@K
def frame(z,side):
    "axes as columns: x = forward, y = side, z = along"
    z=unit(z); y=unit(side-z*side.dot(z)); return np.stack([np.cross(y,z),y,z],1)
# Hand shapes. Fingers index..little: bend in degrees at the knuckle, middle joint, tip joint (0 = straight), calculated so that the fingers touch the object they hold. sp: how much of the natural spread stays. th: thumb (towards the index, across the palm, bend of its two joints)
SHAPES=dict(
 relax=dict(f=((22, 32, 14), (28, 38, 17), (33, 42, 19), (37, 44, 20)),sp=0.0,th=(32, -14, 14, 18)),   # hanging loose
 grip=dict(f=((36, 64, 43), (70, 68, 40), (72, 60, 37), (66, 54, 30)),sp=0.1,th=(16, 10, 10, 14)),   # pole, diagonal across the palm
 hook=dict(f=((60, 64, 38), (74, 66, 41), (63, 60, 38), (38, 54, 32)),sp=0.1,th=(0, 0, 4, 9)),   # pole, straight across the fingers (top hand)
 jav=dict(f=((18, 57, 39), (72, 80, 42), (86, 68, 34), (94, 60, 29)),sp=0.1,th=(26, 13, 10, 14)),   # javelin along the palm, index finger along the shaft
 cup=dict(f=((7, 26, 12), (10, 29, 13), (20, 13, 12), (31, 16, 6)),sp=0.4,th=(20, 2, 0, -10)),   # shot on the finger bases
 disc=dict(f=((0, 13, 20), (4, 12, 20), (2, 14, 21), (0, 7, 15)),sp=0.7,th=(-14, -40, 12, 2)),   # last joints over the rim
 run=dict(f=((44, 66, 30), (50, 72, 33), (54, 74, 34), (56, 74, 34)),sp=0.05,th=(24, 1, 14, 20)),   # runner's soft fist
 blade=dict(f=((6, 11, 6), (8, 13, 7), (10, 15, 8), (13, 17, 9)),sp=-0.15,th=(38, -22, 12, 14)),   # sprinter's flat hand
 open=dict(f=((4, 14, 8), (7, 17, 9), (10, 20, 10), (14, 24, 12)),sp=0.12,th=(26, -30, 14, 16)),   # arms up
 flick=dict(f=((14, 16, 7), (20, 21, 9), (27, 27, 12), (33, 31, 14)),sp=0.1,th=(28, -22, 14, 16)),   # just after a throw: first two fingers long, the others follow
 knee=dict(f=((20, 28, 12), (22, 30, 13), (24, 32, 14), (26, 34, 15)),sp=0.2,th=(20, -20, 14, 16)),   # resting on a knee or a shoulder
 bridge=dict(f=((0, 6, -4), (7, 9, -4), (7, 9, -4), (0, 6, -4)),sp=0.1,th=(-15, -26, 0, 2)),   # start: finger tips and thumb on the track
 fist=dict(f=((78, 100, 55), (82, 102, 58), (84, 102, 58), (84, 100, 56)),sp=0.0,th=(22, 16, 26, 42)),   # clenched
 )
NOW=[None,0]            # scene and picture that is being made (film.py sets it)
ELBOW={}; PUSH={}       # PUSH: small shifts of wrists, elbows and ankles that keep skin out of skin and arms out of the foam (pushfit.py)
def elbows(name):
    n,i=NOW
    if n is None: return {}
    if n not in ELBOW: f=Path(__file__).parent/'elbows'/f'{n}.json'; ELBOW[n]=json.loads(f.read_text()) if f.exists() else {}
    if n not in PUSH: f=Path(__file__).parent/'push'/f'{n}.json'; PUSH[n]=json.loads(f.read_text()) if f.exists() else {}
    q=ELBOW[n].get(name,{}); o={k:v[i] for k,v in q.items() if i<len(v) and v[i]}; o['push']={k:np.array(v[str(i)]) for k,v in PUSH[n].get(name,{}).items() if str(i) in v}; return o
class Human:
    def __init__(s,face=FACE,muscle=.75,expr={}):
        L=(MH/'3dobjs/base.obj').read_text().splitlines(); v=np.array([[float(a) for a in l.split()[1:4]] for l in L if l.startswith('v ')])
        T={'macrodetails/caucasian-male-young':1,'macrodetails/universal-male-young-maxmuscle-averageweight':muscle,'macrodetails/universal-male-young-averagemuscle-averageweight':1-muscle,'macrodetails/proportions/male-young-maxmuscle-averageweight-idealproportions':muscle,'macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions':1-muscle,**face,**{'expression/units/caucasian/'+k:w for k,w in expr.items()}}
        for n,w in T.items():
            for l in open(MH/'targets'/(n+'.target')):
                if l.strip() and l[0]!='#': i,*d=l.split(); v[int(i)]+=w*np.array(d[:3],float)
        v=v[:,[2,0,1]]; g=''; F=[]; TF=[]
        for l in L:
            if l.startswith('g '): g=l[2:].strip()
            elif g in ('helper-upper-teeth','helper-lower-teeth') and l.startswith('f '): TF.append([int(t.split('/')[0])-1 for t in l.split()[1:]])
            elif g=='body' and l.startswith('f '): F.append([int(t.split('/')[0])-1 for t in l.split()[1:]])
        sk=json.load(open(MH/'rigs/default.mhskel')); J={k:v[i].mean(0) for k,i in sk['joints'].items()}; h=lambda b:J[b+'____head']; t=lambda b:J[b+'____tail']
        k=.90/(np.linalg.norm(h('upperleg01.L')-h('lowerleg01.L'))+np.linalg.norm(h('lowerleg01.L')-h('foot.L'))); v*=k; J={a:p*k for a,p in J.items()}
        # the model's hands are 22 cm long with thin finger tips: bring them to about 11 % of his height, with fingers as thick as a man's
        w_=json.load(open(MH/'rigs/default_weights.mhw'))['weights']
        for q in 'LR':
            o=h('wrist.'+q).copy(); S0=np.zeros(len(v)); D=np.zeros_like(v); hb=[b for b in w_ if b.endswith('.'+q) and b.startswith(('wrist','metacarpal','finger'))]; Jn={}
            for b in hb:
                m=re.match(r'finger(\d)-(\d)',b)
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
        # the model comes with stiff, spread hands: give it a relaxed one, and remember how to make the other shapes
        WT=json.load(open(MH/'rigs/default_weights.mhw'))['weights']; v0=v.copy(); h0={a:p.copy() for a,p in J.items()}
        def fingers(shape,skin_=True):
            q_=SHAPES[shape] if isinstance(shape,str) else shape; dv=np.zeros_like(v0); s.jn={}
            for q in 'LR':
                H0=lambda b:h0[b+'.'+q+'____head']; a_,b_=H0('finger2-1'),H0('finger5-1'); pn=unit(np.cross(a_-H0('wrist'),b_-H0('wrist')))*(-1 if q=='L' else 1); mid=unit(H0('finger3-1')-H0('wrist')); uln=unit(b_-a_)
                for f in range(1,6):
                    M=np.eye(4); e0=0
                    for j in (1,2,3):
                        b=f'finger{f}-{j}.{q}'; o=h0[b+'____head']; d=unit(h0[b+'____tail']-o); K=np.eye(3); el=np.arcsin(np.clip(d.dot(pn),-1,1)); rest=el-e0; e0=el      # bend that the model already has
                        if f==1:
                            ad,op,c2,c3=np.radians(q_['th'])
                            if j==1: Rm=rodr(unit(np.cross(d,unit(uln*.75+pn*.65))),op)@rodr(unit(np.cross(d,mid)),ad)
                            else: Rm=rodr(unit(np.cross(d,unit(uln*.85+pn*.5))),(c2,c3)[j-2])
                        else:
                            if j==1: K=rodr(unit(np.cross(d,mid)),np.arccos(np.clip(d.dot(mid),-1,1))*(1-q_['sp']))
                            Rm=rodr(unit(np.cross(K@d,pn)),np.radians(q_['f'][f-2][j-1])-rest)@K
                        A=np.eye(4); A[:3,:3]=Rm; A[:3,3]=o-Rm@o; M=M@A; s.jn.setdefault((q,f),[]).append(M[:3,:3]@o+M[:3,3])
                        if j==3: e_=h0[b+'____tail']; s.jn[q,f].append(M[:3,:3]@e_+M[:3,3]); s.jn[q,'pn']=pn
                        if skin_ is False: continue
                        for i,w in WT.get(b,[]): dv[i]+=w*((M[:3,:3]@v0[i]+M[:3,3])-v0[i])
            return dv
        relax=fingers('relax'); v+=relax; s.fingers=fingers; s._shape=lambda n:fingers(n)[s.ids]-relax[s.ids]
        s.mouth0=-6.6; s.mouth=(J['oris05____tail']-(J['eye.L____head']+J['eye.R____head'])/2)[2]/(k/10) if 'oris05____tail' in J else -6.6; s.k=k; s.eye={q:h('eye.'+q)for q in 'LR'}; s.v=v; ti=sorted({i for f in TF for i in f}); tm={a:i for i,a in enumerate(ti)}; s.TV=v[ti]; s.TF=[[tm[i] for i in f] for f in TF]; ids=sorted({i for f in F for i in f}); m={a:i for i,a in enumerate(ids)}; s.ids=ids; s.V=v[ids]; s.F=[[m[i] for i in f] for f in F]
        W=np.zeros((len(v),len(SEG)))
        for b,pairs in json.load(open(MH/'rigs/default_weights.mhw'))['weights'].items():
            for i,w in pairs: W[i,SI[seg_of(b)]]+=w
        W=W[ids]; s.W=W/np.maximum(W.sum(1,keepdims=True),1e-9); y=np.array((0,1.,0)); x=np.array((1.,0,0)); up=np.array((0,0,1.)); R={}
        hip=(h('upperleg01.L')+h('upperleg01.R'))/2; sh=(h('upperarm01.L')+h('upperarm01.R'))/2; s.torso=np.linalg.norm(sh-hip)
        R['pelvis']=(hip,np.eye(3),1); R['chest']=(sh,np.eye(3),1); R['neck']=(h('neck01'),np.eye(3),1); R['head']=(h('head'),np.eye(3),1); s.neck_up=h('head')-h('neck01'); s.neck_sh=h('neck01')-sh; s.sp={f'sp{i}':h(f'spine0{i}') for i in (5,4,3,2)}; s.nj={'neck2':h('neck02'),'neck3':h('neck03')}
        for n_,p_ in {**s.sp,**s.nj}.items(): R[n_]=(p_,np.eye(3),1)
        for q in 'LR':
            q='.'+q; H,K,A=h('upperleg01'+q),h('lowerleg01'+q),h('foot'+q); B=t('foot'+q); S,E,Wr=h('upperarm01'+q),h('lowerarm01'+q),h('wrist'+q); M=h('finger3-1'+q)
            R['thigh'+q]=(H,frame(H-K,y),np.linalg.norm(H-K)); R['shin'+q]=(K,frame(K-A,y),np.linalg.norm(K-A)); R['foot'+q]=(A,frame(A-B,y),1)
            hg=lambda u:unit(np.cross(u,x)); R['upperarm'+q]=(S,frame(S-E,-hg(E-S)),np.linalg.norm(S-E)); R['forearm'+q]=(E,frame(E-Wr,-hg(E-S)),np.linalg.norm(E-Wr)); R['hand'+q]=(Wr,frame(Wr-M,-hg(E-S)),1); R['upperarm2'+q]=R['upperarm'+q]; R['forearm2'+q]=R['forearm'+q]; R['clav'+q]=(h('clavicle'+q),np.eye(3),1); R['scap'+q]=(h('shoulder01'+q),np.eye(3),1)
        s.R=R
    grip={}
    def turned(s,k,f):
        "hand turned at the wrist: grip[side]=(where the fingers point, where the palm faces, how much 0..1)"
        if k not in s.grip or s.grip[k][2]<=0: return f
        fi,pa,w=s.grip[k]; sg=-1 if k=='L' else 1; pa=unit(np.array(pa,float)); fi=np.array(fi,float); fi=unit(fi-pa*fi.dot(pa)); G=frame(-fi,pa*sg)
        b=np.arccos(np.clip(G[:,2].dot(f[:,2]),-1,1)); m=np.radians(82)            # a wrist does not bend further than this
        if b>m: G=rodr(unit(np.cross(G[:,2],f[:,2])),b-m)@G
        if w>=1: return G
        D=G@f.T; g=np.arccos(np.clip((np.trace(D)-1)/2,-1,1)); 
        if g<1e-4: return G
        ax=unit(np.array((D[2,1]-D[1,2],D[0,2]-D[2,0],D[1,0]-D[0,1]))); return rodr(ax,g*w)@f
    elbow={}; want=False; cand={}
    held={}                                             # held[side] 1 = the hand stays exactly where it is (pole, javelin, knee, ground), 0 = the whole arm goes with the shoulder
    def girdle(s,k,S,E,Wr,sh,C):
        "collar bone and shoulder blade follow the arm: about a third of every arm lift comes from them"
        sg=1 if k=='L' else -1; o=sh+C@(s.R['clav.'+k][0]-s.R['chest'][0]); ac0=sh+C@(s.R['scap.'+k][0]-s.R['chest'][0]); u=C.T@unit(E-S); el=np.degrees(np.arccos(np.clip(-u[2],-1,1)))
        up=sst(el,50,160); fw=sst(u[0],.45,1)*(1-up)-.5*sst(-u[0],.55,1); la,lb=np.linalg.norm(E-S),np.linalg.norm(Wr-E); h=s.held.get(k,0); flex=lambda D:np.degrees(np.arccos(np.clip((D*D-la*la-lb*lb)/(2*la*lb),-1,1))); f0=flex(np.linalg.norm(Wr-S)); m=1.
        for _ in range(12):
            Q=rodr(C[:,0],sg*np.radians(RISE*up*m))@rodr(C[:,2],-sg*np.radians(REACH*fw*m)); S2=o+Q@(S-o); W2=Wr+(S2-S)*(1-h)
            if h<.01 or flex(np.linalg.norm(W2-S2))<f0+8+30*sst(f0,15,50): break
            m*=.8
        CF=rodr(C[:,0],sg*np.radians(RISE*up*max(m,.6)))@rodr(C[:,2],-sg*np.radians(REACH*fw*m))@C; BF=rodr(CF[:,0],sg*np.radians(BLADE*up*max(m,.6)))@CF; ac=o+CF@C.T@(ac0-o)
        d=S2-S; r=W2-S2; D=np.linalg.norm(r); z=r/D; D=min(D,(la+lb)*.9998); a=(la*la-lb*lb+D*D)/(2*D); p=E+d-S2; p=p-z*p.dot(z); n=np.linalg.norm(p); p=p/n if n>1e-6 else -C[:,0]; h_=np.sqrt(max(0,la*la-a*a)); W3=S2+z*D
        t_=1-sst(h_,.02,.08); pr_=-C[:,0]+C[:,0].dot(z)*z; p=unit(p*(1-t_)+unit(pr_)*t_) if t_>0 else p; gr=s.grip.get(k,(0,0,0))[2]; f_tw=lambda f:(lambda x:np.arctan2(np.cross(f[:,1],x).dot(f[:,2]),f[:,1].dot(x)) if np.linalg.norm(x)>.2 else None)((lambda h:h[:,1]-f[:,2]*h[:,1].dot(f[:,2]))(s.turned(k,f)))
        v=s.elbow.get(k)                                    # the elbow may swing round the line shoulder-hand. fit.py finds, for a whole shot at once, the way that a real shoulder and forearm allow and that stays outside the body
        if s.want:
            Hd=s.hd; Bz=BF@s.R['upperarm.'+k][1]; FI=np.radians(np.arange(-180,180,12)); co=np.zeros(len(FI)); dr=[]
            for j,fi in enumerate(FI):
                p_=rodr(z,fi)@p; e_=S2+z*a+p_*h_; zu=unit(S2-e_); U0=swing(Bz,zu); y=np.cross(z,p_); y=y-zu*y.dot(zu); g=abs(np.degrees(np.arctan2(np.cross(U0[:,1],y).dot(zu),U0[:,1].dot(y)))) if np.linalg.norm(y)>1e-6 else 0
                c=(max(0,g-85)/14)**2+(np.degrees(fi)/75)**2*min(1,h_/.06+.1); u_=C.T@(e_-S2)/la; c+=(max(0,-u_[0]-.86)/.05)**2+(max(0,-u_[1]*sg-.45)/.12)**2; dr.append(C.T@p_); c+=(max(0,.055-e_[2])/.03)**2      # not into the ground
                if gr>.05:
                    w_=f_tw(frame(e_-W3,y))
                    if w_ is not None: w_=(np.degrees(w_)-30*sg+180)%360-180; c+=min(gr*1.5,1)*(max(0,abs(w_)-65)/22)**2      # turning the palm up goes further (about 95) than turning it down (about 35)
                for q_ in (e_,(e_+W3)/2): x_=C.T@(q_-sh); c+=(max(0,1.35-np.sqrt((x_[0]/.10)**2+(x_[1]/.15)**2+((x_[2]+.22)/.28)**2))/.12)**2; v_=Hd[1].T@(q_-Hd[0])-np.array((.02,0,.09)); c+=(max(0,1.15-np.sqrt((v_[0]/.095)**2+(v_[1]/.075)**2+(v_[2]/.12)**2))/.10)**2
                co[j]=c
            s.cand[k]=(co,np.array(dr),C.T@z)
        if v is not None: v=C@np.array(v); v=v-z*v.dot(z); p=unit(v) if np.linalg.norm(v)>.2 else p
        if k in s.pu: v=p*h_+s.pu[k][3:]; v=v-z*v.dot(z); p=unit(v) if np.linalg.norm(v)>.01 else p
        return S2,S2+z*a+p*h_,W3,o,CF,ac,BF,np.cross(z,p)
    def solve(s,joints,Rp=None,Rc=None):
        "18 points from Rig.joints() (and how hips and chest are turned) -> where every bone is"
        q=[np.array(j,float) for j in joints]; P,N,hx,hz=q[:4]; hz=unit(hz); hx=unit(hx-hz*hx.dot(hz)); leg={'L':q[4:8],'R':q[8:12]}; arm={'L':q[12:15],'R':q[15:18]}; T={}; s.pu=s.elbow.get('push',{})
        if 'head' in s.pu: v=s.pu['head'][:3]; g=np.linalg.norm(v); R_=rodr(v/(g+1e-12),g); hx,hz=R_@hx,R_@hz
        for k in 'LR':
            if k in s.pu: arm[k][2]+=s.pu[k][:3]
            if 'leg'+k in s.pu: v=s.pu['leg'+k][:3]; leg[k][1]+=.4*v; leg[k][2]+=v; leg[k][3]+=v
        hip=(leg['L'][0]+leg['R'][0])/2; sh=(arm['L'][0]+arm['R'][0])/2; spine=sh-hip; Fp=frame(spine,leg['L'][0]-leg['R'][0]) if Rp is None else np.array(Rp,float); Fc=frame(spine,arm['L'][0]-arm['R'][0]) if Rc is None else np.array(Rc,float)
        T['pelvis']=(hip,Fp,1); T['chest']=(sh,Fc,1); hp,cp=s.R['pelvis'][0],s.R['chest'][0]
        for n,w in SPINE.items(): j=s.R[n][0]; T[n]=((hip+Fp@(j-hp))*(1-w)+(sh+Fc@(j-cp))*w,slerp(Fp,Fc,w),1)      # the back bends as one smooth curve
        Fh=np.stack([hx,np.cross(hz,hx),hz],1); n0=sh+Fc@s.neck_sh; Fn=slerp(Fc,Fh,.5); hd=n0+Fn@s.neck_up; T['neck']=(n0,slerp(Fc,Fh,.25),1); T['head']=(hd,Fh,1)
        for n,w in (('neck2',.5),('neck3',.8)): j=s.R[n][0]; T[n]=((n0+T['neck'][1]@(j-s.R['neck'][0]))*(1-w)+(hd+Fh@(j-s.R['head'][0]))*w,slerp(Fc,Fh,w),1)
        s.hd=(hd,Fh)
        for k in 'LR':
            H,K,A,B=leg[k]; d='.'+k; S,E,W,co,CF,ac,BF,ax=s.girdle(k,*arm[k],sh,Fc); T['clav'+d]=(co,CF,1); T['scap'+d]=(ac,BF,1); arm[k]=[S,E,W]
            zt=unit(H-K); zs=unit(K-A); th=swing(Fp@s.R['thigh'+d][1],zt); n=np.cross(-zt,-zs); fl=np.degrees(np.arcsin(min(1,np.linalg.norm(n)))) if zt@zs>0 else 90.; n=n/(np.linalg.norm(n)+1e-9); n=n-zt*n.dot(zt)
            g=np.arctan2(np.cross(th[:,1],n).dot(zt),th[:,1].dot(n)); g=0 if abs(g)>2.4 else np.clip(g,-.9,.9); th=rodr(zt,g*sst(fl,8,35))@th      # the knee is a hinge: its axis turns the thigh in the hip, up to about 50 degrees
            T['thigh'+d]=(H,th,np.linalg.norm(H-K)/s.R['thigh'+d][2]); sh_=swing(th,zs); T['shin'+d]=(K,sh_,np.linalg.norm(K-A)/s.R['shin'+d][2]); T['foot'+d]=(A,swing(sh_@s.R['shin'+d][1].T@s.R['foot'+d][1],unit(A-B)),1)
            U=frame(S-E,ax); lu=np.linalg.norm(S-E)/s.R['upperarm'+d][2]; T['upperarm2'+d]=(S,U,lu)
            U0=swing(BF@s.R['upperarm'+d][1],U[:,2]); g=np.arctan2(np.cross(U0[:,1],U[:,1]).dot(U[:,2]),U0[:,1].dot(U[:,1])); s.twist=getattr(s,'twist',{}); s.twist[k]=np.degrees(g); T['upperarm'+d]=(S,rodr(U[:,2],-g*.6*np.clip((np.pi-abs(g))/.6,0,1))@U,lu)
            f=frame(E-W,ax); lf=np.linalg.norm(E-W)/s.R['forearm'+d][2]; h=s.turned(k,f); T['hand'+d]=(W,h,1); g=0
            if k in s.grip: x=h[:,1]-f[:,2]*h[:,1].dot(f[:,2]); g=np.arctan2(np.cross(f[:,1],x).dot(f[:,2]),f[:,1].dot(x)) if np.linalg.norm(x)>.2 else 0
            s.ftw=getattr(s,'ftw',{}); s.ftw[k]=np.degrees(g); g*=np.clip((np.pi-abs(g))/.7,0,1); T['forearm'+d]=(E,rodr(f[:,2],g*.25)@f,lf); T['forearm2'+d]=(E,rodr(f[:,2],g*.65)@f,lf)        # the two forearm bones cross: the twist grows towards the wrist
        s.arm=arm; s.seat=min(np.degrees(np.arccos(np.clip(Fp[:,2].dot(T['thigh.'+k][1][:,2]),-1,1))) for k in 'LR')      # how far both hips are folded
        s.toe={}
        for k in 'LR':                                      # smallest bend that keeps the toes from going lower than the ball of the foot or the ground
            if not hasattr(s,'TP'): s.toeprep()
            o,R,_=s.R['foot.'+k]; p,Q,_=T['foot.'+k]; z=(Q@R.T)[2]; lo=lambda v:p[2]+((v-o)@z).min(axis=-1); G=np.radians(np.arange(0,76,3.)); d=np.array([lo(v) for v in s.TP[k][1]]); need=min(.002,lo(s.TP[k][0]))
            if d[0]>=need: s.toe[k]=0.; continue
            j=np.nonzero(d>=need)[0]; j=int(j[0]) if len(j) else int(d.argmax()); s.toe[k]=float(G[j-1]+(G[j]-G[j-1])*np.clip((need-d[j-1])/(d[j]-d[j-1]+1e-9),0,1)) if j else 0.
        s.T=T; o,_,_=s.R['head']; p,Q,_=T['head']; M=np.eye(4); M[:3,:3]=Q; M[:3,3]=p-Q@o; return M
    def toeprep(s):
        s.BALL={}; s.TP={}
        for k in 'LR':
            m=s.W[:,SI['foot.'+k]]>.6; v=s.V[m]; o=s.R['foot.'+k][0]; zm=v[:,2].min(); s.BALL[k]=(o[0]+.122,zm+.022); f=v[(v[:,0]>s.BALL[k][0]-.05)&(v[:,0]<=s.BALL[k][0]-.01)]; t=v[v[:,0]>s.BALL[k][0]+.015]; s.TP[k]=(f,[s.toes(k,t,np.radians(g)) for g in np.arange(0,76,3.)])
    def toes(s,k,V,g):
        "bend the front of the resting foot up by g radians about the ball of the foot"
        x,z=s.BALL[k]; u=np.clip((V[:,0]-x+.022)/.044,0,1); a=g*u*u*(3-2*u); dx,dz=V[:,0]-x,V[:,2]-z; o=V.copy(); o[:,0]=x+dx*np.cos(a)-dz*np.sin(a); o[:,2]=z+dx*np.sin(a)+dz*np.cos(a); return o
    def skin(s,V,W):
        u=np.clip((s.seat-80)/35,0,1); u=u*u*(3-2*u)
        if u>0:                                             # sitting: the skin between the legs goes with the thighs, so that he sits on his seat
            r=V-s.R['pelvis'][0]; lo=W[:,[SI['pelvis'],SI['sp5'],SI['sp4']]]; m=u*SEAT*np.clip((-.02-r[:,2])/.05,0,1)*np.clip((.085-np.abs(r[:,1]))/.035,0,1)*np.clip((r[:,0]+.075)/.05,0,1); l=np.clip(.5+r[:,1]/.08,0,1); W=W.copy(); W[:,[SI['pelvis'],SI['sp5'],SI['sp4']]]=lo*(1-m[:,None]); m=m*lo.sum(1); W[:,SI['thigh.L']]+=m*l; W[:,SI['thigh.R']]+=m*(1-l)
            c=u*np.clip((.03-r[:,2])/.06,0,1)*np.clip((.09-np.abs(r[:,1]))/.05,0,1)*(W[:,SI['hand.L']]+W[:,SI['hand.R']]<.01); V=V.copy(); V[:,0]-=c*np.maximum(0,r[:,0]-.02)*FLAT      # and the front of the shorts lies flatter
        for k,g in getattr(s,'toe',{}).items():             # the toes bend back at the ball of the foot
            if g>.002:
                w=W[:,SI['foot.'+k]]; on=np.nonzero((w>.3)&(V[:,0]>s.BALL[k][0]-.03)&(V[:,2]<s.R['foot.'+k][0][2]+.05))[0]
                if len(on): V=V.copy(); V[on]=s.toes(k,V[on],g)
        lin=np.zeros_like(V); V1=V.copy(); I=[(n,i,np.nonzero(W[:,i]>1e-4)[0]) for n,i in SI.items()]
        for n,i,on in I:                                    # small length differences first, along the bone, in the standing body
            o,R,_=s.R[n]; sc=s.T[n][2]
            if abs(sc-1)>1e-4 and len(on): z=R[:,2]; V1[on]+=(W[on,i]*(sc-1)*((V[on]-o)@z))[:,None]*z
        q0=np.zeros((len(V),4)); qd=np.zeros((len(V),4)); ref=quat(s.T['chest'][1])
        for n,i,on in I:
            if not len(on): continue
            o,R,_=s.R[n]; p,Q,_=s.T[n]; A=Q@R.T; t=p-A@o; w=W[on,i][:,None]; lin[on]+=w*(V1[on]@A.T+t); a=quat(A); a=a if a.dot(ref)>=0 else -a
            b=.5*np.array((-t@a[1:],*(a[0]*t+np.cross(t,a[1:])))); f=np.sign((q0[on]@a)); f[f==0]=1; w=w*f[:,None]; q0[on]+=w*a; qd[on]+=w*b
        nq=np.linalg.norm(q0,axis=1)[:,None]+1e-12; q0/=nq; qd/=nq; w0,v0=q0[:,:1],q0[:,1:]; x=V1+2*np.cross(v0,np.cross(v0,V1)+w0*V1)+2*(w0*qd[:,1:]-qd[:,:1]*v0+np.cross(v0,qd[:,1:])); return lin*(1-VOLUME)+x*VOLUME
    def pose(s,joints): M=s.solve(joints); return s.skin(s.V,s.W),M
    def shape(s,n):
        "how far every point of the body moves from the relaxed hand to hand shape n (left and right together)"
        s._sh=getattr(s,'_sh',{}); 
        if n not in s._sh: s._sh[n]=s._shape(n)
        return s._sh[n]
