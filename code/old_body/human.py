"""Realistic athlete body (MakeHuman, CC0) moved by our own skeleton (rig.py). Metres; forward +X, left +Y, up +Z."""
import json, re, numpy as np
from pathlib import Path
import os; MH=Path(os.environ.get('MH_DATA',Path(__file__).resolve().parent/'makehuman/data'))   # MakeHuman data folder
FACE={'head/head-fat-decr':.5,'head/head-oval':.4,'head/head-scale-horiz-decr':.22,'chin/chin-width-incr':.25,'chin/chin-prominent-incr':.2,'chin/chin-bones-incr':.35,'nose/nose-hump-incr':.18,'nose/nose-width2-decr':.2,'nose/nose-point-width-decr':.2,
 'mouth/mouth-upperlip-volume-incr':.25,'mouth/mouth-lowerlip-volume-incr':.25,'mouth/mouth-cupidsbow-incr':.3,'forehead/forehead-temple-decr':.15,**{f'cheek/{s}-cheek-bones-incr':.4 for s in 'lr'},**{f'cheek/{s}-cheek-volume-decr':.3 for s in 'lr'}}
SEG=['pelvis','chest','neck','head']+[a+'.'+q for q in 'LR' for a in ('thigh','shin','foot','upperarm','forearm','hand')]; SI={k:i for i,k in enumerate(SEG)}
def seg_of(b):
    q=b[-2:] if b[-2:] in ('.L','.R') else ''; n=b[:-2] if q else b
    for keys,sg in ((('upperleg',),'thigh'),(('lowerleg',),'shin'),(('foot','toe'),'foot'),(('upperarm',),'upperarm'),(('lowerarm',),'forearm'),(('wrist','metacarpal','finger'),'hand')):
        if n.startswith(keys): return sg+q
    if n.startswith(('root','pelvis','spine05','spine04')): return 'pelvis'
    if n.startswith(('spine','clavicle','shoulder','breast')): return 'chest'
    return 'neck' if n.startswith(('neck01','neck02')) else 'head'
HAND,FLEN,FAT=.915,.96,(1.0,1.08,1.14,1.24)      # hand size, finger length, finger thickness at the knuckle, the two joints and the tip
SEAT=.85
unit=lambda a:a/(np.linalg.norm(a)+1e-12)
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
        R['pelvis']=(hip,np.eye(3),1); R['chest']=(sh,np.eye(3),1); R['neck']=(h('neck01'),np.eye(3),1); R['head']=(h('head'),np.eye(3),1); s.neck_up=h('head')-h('neck01'); s.neck_sh=h('neck01')-sh
        for q in 'LR':
            q='.'+q; H,K,A=h('upperleg01'+q),h('lowerleg01'+q),h('foot'+q); B=t('foot'+q); S,E,Wr=h('upperarm01'+q),h('lowerarm01'+q),h('wrist'+q); M=h('finger3-1'+q)
            R['thigh'+q]=(H,frame(H-K,y),np.linalg.norm(H-K)); R['shin'+q]=(K,frame(K-A,y),np.linalg.norm(K-A)); R['foot'+q]=(A,frame(A-B,y),1)
            hg=lambda u:unit(np.cross(u,x)); R['upperarm'+q]=(S,frame(S-E,-hg(E-S)),np.linalg.norm(S-E)); R['forearm'+q]=(E,frame(E-Wr,-hg(E-S)),np.linalg.norm(E-Wr)); R['hand'+q]=(Wr,frame(Wr-M,-hg(E-S)),1)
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
    def solve(s,joints):
        "18 points from Rig.joints() -> where every body segment is"
        q=[np.array(j,float) for j in joints]; P,N,hx,hz=q[:4]; hz=unit(hz); hx=unit(hx-hz*hx.dot(hz)); leg={'L':q[4:8],'R':q[8:12]}; arm={'L':q[12:15],'R':q[15:18]}; T={}
        hip=(leg['L'][0]+leg['R'][0])/2; sh=(arm['L'][0]+arm['R'][0])/2; spine=sh-hip; Fp=frame(spine,leg['L'][0]-leg['R'][0]); Fc=frame(spine,arm['L'][0]-arm['R'][0]); st=np.linalg.norm(spine)/s.torso
        T['pelvis']=(hip,Fp,st); T['chest']=(sh,Fc,st); Fh=np.stack([hx,np.cross(hz,hx),hz],1); n0=sh+Fc@(s.neck_sh*np.array((1,1,st))); Fn=frame(Fc[:,2]+Fh[:,2],Fc[:,1]+Fh[:,1]); T['neck']=(n0,Fn,1); T['head']=(n0+Fn@s.neck_up,Fh,1)
        for k in 'LR':
            H,K,A,B=leg[k]; S,E,W=arm[k]; d='.'+k; T['thigh'+d]=(H,frame(H-K,Fp[:,1]),np.linalg.norm(H-K)/s.R['thigh'+d][2]); T['shin'+d]=(K,frame(K-A,Fp[:,1]),np.linalg.norm(K-A)/s.R['shin'+d][2]); T['foot'+d]=(A,frame(A-B,Fp[:,1]),1)
            c=np.cross(unit(E-S),unit(W-E)); ax=-(c+.12*np.cross(unit(E-S),Fc[:,0])); T['upperarm'+d]=(S,frame(S-E,ax),np.linalg.norm(S-E)/s.R['upperarm'+d][2]); f=frame(E-W,ax); T['forearm'+d]=(E,f,np.linalg.norm(E-W)/s.R['forearm'+d][2]); h=s.turned(k,f); T['hand'+d]=(W,h,1)
            if k in s.grip:                                     # half of the twist happens along the forearm, as with the two real bones
                x=h[:,1]-f[:,2]*h[:,1].dot(f[:,2]); g=np.arctan2(np.cross(f[:,1],x).dot(f[:,2]),f[:,1].dot(x)) if np.linalg.norm(x)>.2 else 0; T['forearm'+d]=(E,rodr(f[:,2],g*.5)@f,T['forearm'+d][2])
        s.seat=min(np.degrees(np.arccos(np.clip(Fp[:,2].dot(T['thigh.'+k][1][:,2]),-1,1))) for k in 'LR')      # how far both hips are folded
        s.T=T; o,_,_=s.R['head']; p,Q,_=T['head']; M=np.eye(4); M[:3,:3]=Q; M[:3,3]=p-Q@o; return M
    def skin(s,V,W):
        out=np.zeros_like(V); u=np.clip((s.seat-80)/35,0,1); u=u*u*(3-2*u)
        if u>0:                                             # sitting: the skin between the legs goes with the thighs, so that he sits on his seat
            r=V-s.R['pelvis'][0]; m=u*SEAT*np.clip((-.02-r[:,2])/.05,0,1)*np.clip((.085-np.abs(r[:,1]))/.035,0,1)*np.clip((r[:,0]+.075)/.05,0,1)*W[:,0]; l=np.clip(.5+r[:,1]/.08,0,1); W=W.copy(); W[:,0]-=m; W[:,SI['thigh.L']]+=m*l; W[:,SI['thigh.R']]+=m*(1-l)
            c=u*np.clip((.03-r[:,2])/.06,0,1)*np.clip((.09-np.abs(r[:,1]))/.05,0,1)*(W[:,SI['hand.L']]+W[:,SI['hand.R']]<.01); V=V.copy(); V[:,0]-=c*np.maximum(0,r[:,0]-.02)*.55      # and the front of the shorts lies flatter
        for n,i in SI.items():
            o,R,_=s.R[n]; p,Q,sc=s.T[n]; w=W[:,i]; on=w>1e-4; out[on]+=w[on,None]*(((V[on]-o)@R*np.array((1,1,sc)))@Q.T+p)
        return out
    def pose(s,joints): M=s.solve(joints); return s.skin(s.V,s.W),M
    def shape(s,n):
        "how far every point of the body moves from the relaxed hand to hand shape n (left and right together)"
        s._sh=getattr(s,'_sh',{}); 
        if n not in s._sh: s._sh[n]=s._shape(n)
        return s._sh[n]
