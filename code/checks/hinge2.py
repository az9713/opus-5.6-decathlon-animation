"""hinge.py sNN ... | hinge.py inj : signed hinge test on the FINAL bones. knee and elbow must bend the right way, foot and hand must not be twisted on shin and forearm. inj = the 27 planted faults"""
import sys,pickle,glob,re,os; sys.dont_write_bytecode=True; sys.path.insert(0,'.'); import numpy as np; import human
from human import Human,elbows,NOW,unit,rodr,frame; X='/tmp/decathlon_work/'; H=Human(); dg=np.degrees; R0={n:H.R[n][1] for n in H.R}
def twist(A,B,z):                                              # turn of frame B against A about the axis z of A
    M=A.T@B; return dg(np.arctan2(M[1,0]-M[0,1],M[0,0]+M[1,1]))
FT0={k:R0['shin.'+k].T@R0['foot.'+k] for k in 'LR'}
def test(T,arm,grip):
    o={}
    for k in 'LR':
        th,sh,ft=[T[n+'.'+k][1] for n in ('thigh','shin','foot')]; HP,K,A=[T[n+'.'+k][0] for n in ('thigh','shin','foot')]; u=unit(HP-K); s=unit(A-K); x=th.T@s; ref=R0['thigh.'+k].T@unit(H.R['foot.'+k][0]-H.R['shin.'+k][0]); o['knee '+k]=dg(np.arctan2(-x[0],-x[2])); o['knee side '+k]=dg(np.arcsin(np.clip(x[1],-1,1)))
        E=(sh@FT0[k]).T@ft; o['foot twist '+k]=dg(np.arccos(np.clip((np.trace(E)-1)/2,-1,1)))
        S,El,W=[np.array(v) for v in arm[k]]; ax=T['upperarm2.'+k][1][:,1]; fz=T['forearm.'+k][1][:,2]; c=np.cross(unit(El-S),-fz); o['elbow '+k]=dg(np.arctan2(-c@ax,unit(El-S)@-fz)); hd=T['hand.'+k][1]; o['wrist '+k]=dg(np.arccos(np.clip(hd[:,2]@fz,-1,1)))
        f=frame(fz,ax); h=hd[:,1]-fz*(hd[:,1]@fz); sg=1 if k=='L' else -1; o['forearm turn '+k]=((dg(np.arctan2(np.cross(f[:,1],h)@fz,f[:,1]@h))-30*sg+180)%360-180) if np.linalg.norm(h)>.25 else 0
    return o
LIM={'knee':(-8,155),'knee side':(-20,20),'foot twist':(0,75),'elbow':(-8,150),'wrist':(0,86),'forearm turn':(-110,110)}
def out(o): return {n:round(float(v)) for n,v in o.items() if not LIM[n[:-2]][0]<=v<=LIM[n[:-2]][1]}
def pose(s,i,q,who='Hero'):
    d,J=q['d'],q['J']; H.grip={'LR'[k]:g for k,g in d.get('grip',{}).items()}; H.held={'LR'[k]:g for k,g in d.get('held',{}).items()}; NOW[:]=[s,i]; H.elbow=elbows(who); H.solve(J,d['Rp'],d['Rc'])
if __name__=='__main__':
    if sys.argv[1]=='inj':
        L=[a for a in re.findall(r's\d\d:\d+:\w+',open(X+'nine/injall.sh').read())]+'s06:52:kneeR s06:100:elbowL s06:148:footR s06:178:handL s00:58:kneeL s00:106:footL s00:160:elbowR s00:200:handR s03:70:wristL s03:130:kneeR s03:200:elbowR s10:52:footL s10:148:kneeR s10:300:elbowR s10:500:wristL s10:556:kneeL s01:52:elbowL s01:124:kneeL s01:172:footR s01:220:handR'.split()+['s09:52:elbowL','s09:58:handL','s09:64:wristL','s09:70:kneeL','s09:76:footR','s09:88:elbowL']; un=lambda v:v/(np.linalg.norm(v)+1e-12); n=0
        for a in L:
            s,p,f=a.split(':'); i=int(p)-1; q=pickle.load(open(X+f'rec/{s}.pkl','rb'))['L']['Younger' if s=='s00' else 'Hero'][i]; pose(s,i,q,'Younger' if s=='s00' else 'Hero'); b=out(test(H.T,H.arm,H.grip)); T=H.T; k=f[-1]; g=f[:-1]; S,E,W=[np.array(x) for x in H.arm[k]]; HP,K,An=[np.array(T[z+'.'+k][0]) for z in ('thigh','shin','foot')]
            def turn(names,o,ax,deg):
                R=rodr(un(ax),np.radians(deg))
                for nn in names: P,Q,l=T[nn+'.'+k]; T[nn+'.'+k]=(o+R@(np.array(P)-o),R@Q,l)
            if g=='hand': turn(['hand'],W,W-E,180)
            if g=='wrist': turn(['hand'],W,T['hand.'+k][1][:,1],100)
            if g=='foot': turn(['foot'],An,An-K,150)
            if g=='elbow': x=np.cross(E-S,W-E); fl=dg(np.arccos(np.clip(un(E-S)@un(W-E),-1,1))); turn(['forearm','forearm2','hand'],E,x,-(fl+50))
            if g=='knee': x=np.cross(K-HP,An-K); fl=dg(np.arccos(np.clip(un(K-HP)@un(An-K),-1,1))); turn(['shin','foot'],K,x,-(fl+45))
            r=out(test(T,H.arm,H.grip)); hit=any(z.split()[0] in ({'hand':('forearm','wrist'),'foot':('foot',)}.get(g,(g,))) and z[-1]==k for z in r); n+=hit; print(a,'CAUGHT' if hit else 'missed',r,'| before planting:',b)
        print('planted faults caught by measurement:',n,'of',len(L))
    else:
        for s in sys.argv[1:]:
            for who,Q in pickle.load(open(X+f'rec/{s}.pkl','rb'))['L'].items():
                B={}; n=0; A={}
                for i,q in enumerate(Q):
                    if q is None or abs(q['J'][0][1])>30 or q['J'][0][0]<-55: continue
                    pose(s,i,q,who); o=test(H.T,H.arm,H.grip); n+=1
                    for z,v in o.items(): A.setdefault(z[:-2],[]).append(v)
                    for z,v in out(o).items(): B.setdefault(z,[]).append((i+1,v))
                if n: print(s,who,n,'pictures |','; '.join(f'{z}: {len(v)} ({v[0][0]}-{v[-1][0]}, worst {max(v,key=lambda q:abs(q[1]))})' for z,v in B.items()) or 'none outside','|| range',{z:(round(min(v)),round(max(v))) for z,v in A.items()})
