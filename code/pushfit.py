"""Keep skin out of skin and arms out of the foam: pushfit.py s03 ...  Reads rec/ and the elbows, writes push/<scene>.json.
For every picture: how deep does a hand, forearm or foot lie inside another part (real surface)? Shift the wrist, the elbow or the ankle out along the surface normal until it only touches; then spread each shift smoothly over the neighbouring pictures of the same shot."""
import bpy,sys,json,pickle,os; X=os.environ.get('WORK','/tmp')+'/'; import numpy as np
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'checks/skinpen.py')).read().split('for z in SC:')[0]; sys.argv=['x','1']+sys.argv[1:]; exec(src)
import human
HOLDS=dict(s08=(97,258),s03=(1,120),s07=(83,185),s09=(1,115))       # pictures in which the hands hold something: only the elbow may give way
def solve(who,d,J,pu):
    H.elbow={**elbows(who),'push':pu}; H.solve(J,d['Rp'],d['Rc']); return H.skin(handed(d),W)
def surf(m,p): x,y,l,w,h,cx,cy,dep,sx,sy=m; return h-dep*np.exp(-(((p[0]-cx)/sx)**2+((p[1]-cy)/sy)**2)) if abs(p[0]-x)<l/2-.1 and abs(p[1]-y)<w/2-.1 else -9
def over(V,TOL=.004):
    "list of (part, where along the forearm 0..1, push vector)"
    bb={g:(V[vi[g]].min(0),V[vi[g]].max(0)) for g in vi}; T={}; o=[]
    for A,B in P:
        if (bb[A][0]>bb[B][1]).any() or (bb[B][0]>bb[A][1]).any(): continue
        if B not in T: T[B]=BVHTree.FromPolygons(V.tolist(),fl[B])
        p=V[C[A]]; p=p[((p>bb[B][0])&(p<bb[B][1])).all(1)]; D=[]
        for x in p:
            l,n,_,ds=T[B].find_nearest(x.tolist(),.09)
            if l is None or ds<.004: continue
            if (Vector(x.tolist())-l).dot(n)<-.85*ds: D.append((ds,np.array(l)-x,x))
        if len(D)>=3:
            m=max(q[0] for q in D); v=sum(q[1]*q[0] for q in D); v=v/(np.linalg.norm(v)+1e-9)*(m-TOL); 
            if m>.008: o.append((A,B,m,v,np.mean([q[2] for q in D],0)))
    return o
def fit(s,who,d,J,i,foam,pu):
    pu={k:v.copy() for k,v in pu.items()}; eo=who=='Hero' and s in HOLDS and HOLDS[s][0]<=i+1<=HOLDS[s][1]; worst=0
    for it in range(14):
        V=solve(who,d,J,pu); O=over(V); worst=max([q[2] for q in O]+[0]); done=True
        for A,B,m,v,x in O:
            k,part=A.split(' ',1); done=False
            if part in ('shin','foot'):
                k2=B[0]; kk='leg'+(k if H.T['foot.'+k][0][2]>=H.T['foot.'+k2][0][2] else k2); sg=1 if kk[-1]==k else -1; pu.setdefault(kk,np.zeros(6)); pu[kk][:3]+=.6*sg*v; continue
            S_,E,Wr=[np.array(q) for q in H.arm[k]]; t=1. if part=='hand' else float(np.clip((x-E)@(Wr-E)/((Wr-E)@(Wr-E)),0,1)); p_=pu.setdefault(k,np.zeros(6)); f=.6 if B[2:] not in ('hand','forearm','upper arm') else .3
            if eo and B=='head': r=x-np.array(H.T['head'][0]); p_=pu.setdefault('head',np.zeros(6)); p_[:3]+=.5*np.cross(r,-v)/(r@r); continue
            if eo: p_[3:]+=1.2*f*v
            else: p_[:3]+=f*v*max(t,.35); p_[3:]+=f*v*(1-t)
        if foam is not None:
            for k in 'LR':
                S_,E,Wr=[np.array(q) for q in H.arm[k]]; de=surf(foam,E)-E[2]+.012; dw=surf(foam,Wr)-Wr[2]+.012
                if de>.012 or dw>.012: done=False; p_=pu.setdefault(k,np.zeros(6)); p_[2]+=.6*max(0,dw,.7*de); worst=max(worst,de,dw)
        if s not in ('s02','s00'):                           # hands stay on top of the track (in the long jump the sand gives way)
            for k in 'LR':
                for g,o in (('hand',0),('forearm',3)):
                    m=-V[vi[k+' '+g]][:,2].min()
                    if m>.006 and foam is None: done=False; worst=max(worst,m); pu.setdefault(k,np.zeros(6))[2]+=.8*m if g=='hand' else .3*m; pu[k][5]+=.4*m if g=='forearm' else .2*m
            for k in 'LR':
                m=-V[vi[k+' foot']][:,2].min()
                if m>.006 and foam is None: done=False; worst=max(worst,m); pu.setdefault('leg'+k,np.zeros(6))[2]+=.8*m
        for k in list(pu): n=np.linalg.norm(pu[k][:3]); pu[k][:3]*=min(1,(.35 if k=='head' else .14)/(n+1e-9)); n=np.linalg.norm(pu[k][3:]); pu[k][3:]*=min(1,.05/(n+1e-9))
        if done: break
    return pu,worst
R_=9
if __name__=='__main__':
    os.makedirs('push',exist_ok=True)
    for s in SC:
        Q=pickle.load(open(X+f'rec/{s}.pkl','rb'))['L']; F=pickle.load(open(X+f'mrec/{s}.foam','rb')) if os.path.exists(X+f'mrec/{s}.foam') else None; out={}
        if F:
            for i in range(1,len(F)): F[i]=F[i] or F[i-1]
        for who,LQ in Q.items():
            N=len(LQ); P0=[{} for _ in range(N)]; jp=[None if q is None else np.array(q['J'][0],float) for q in LQ]; cut=[0]+[i for i in range(1,N) if (jp[i] is None)!=(jp[i-1] is None) or (jp[i] is not None and np.linalg.norm(jp[i]-jp[i-1])>.55)]+[N]; ST_=1
            for rnd in range(2):
                raw=[None]*N
                for i in range(0,N,ST_):
                    q=LQ[i]
                    if q is None or abs(jp[i][1])>30: continue
                    d,J=q['d'],q['J']; H.grip={'LR'[k]:g for k,g in d.get('grip',{}).items()}; H.held={'LR'[k]:g for k,g in d.get('held',{}).items()}; NOW[:]=[s,i]; human.PUSH[s]={}
                    pu,w=fit(s,who,d,J,i,F[i] if F and who=='Hero' else None,P0[i]); raw[i]=pu
                P1=[{} for _ in range(N)]
                for a,b in zip(cut,cut[1:]):
                    for k in ('L','R','legL','legR','head'):
                        A=np.zeros((b-a,6)); 
                        for i in range(a,b):
                            if raw[i] and k in raw[i]: A[i-a]=raw[i][k]
                        if not A.any(): continue
                        n=np.linalg.norm(A,axis=1); B=np.zeros_like(A)
                        for j in range(b-a):                          # the strongest push nearby, fading out over R_ pictures
                            z=np.arange(max(0,j-R_),min(b-a,j+R_+1)); w=.5+.5*np.cos(np.pi*np.abs(z-j)/(R_+1)); m=(n[z]*w).max()
                            if m>1e-4: v=(A[z]*w[:,None]).sum(0); B[j]=v/(np.linalg.norm(v)+1e-9)*m
                        for _ in range(2): G=np.pad(B,((1,1),(0,0)),'edge'); B=.25*G[:-2]+.5*G[1:-1]+.25*G[2:]
                        for i in range(a,b):
                            if np.linalg.norm(B[i-a])>4e-4: P1[i][k]=B[i-a]
                P0=P1
            if any(k in p for p in P0 for k in ('legL','legR')) and s not in ('s02','s08'):      # a planted foot stays where it is: the side shift fades with its height, then it is lifted just onto the ground
                lift={}
                for i,p in enumerate(P0):
                    if LQ[i] is None or abs(jp[i][1])>30: continue
                    q=LQ[i]; d,J=q['d'],q['J']; H.grip={}; H.held={}; NOW[:]=[s,i]; human.PUSH[s]={}
                    V=solve(who,d,J,{k:v for k,v in p.items() if k[:3]!='leg'}); 
                    for k in 'LR':
                        z=V[vi[k+' foot']][:,2].min(); up=max(0,-z-.002)
                        if 'leg'+k in p: p['leg'+k]=p['leg'+k]*np.clip((z-.01)/.12,0,1)
                        if up>.003: lift[i,k]=up
                for (i,k),u in lift.items():
                    for j,w in ((i-2,.25),(i-1,.6),(i,1.),(i+1,.6),(i+2,.25)):
                        if 0<=j<N and LQ[j] is not None: v=P0[j].setdefault('leg'+k,np.zeros(6)); P0[j]['leg'+k]=v=v.copy(); v[5]=max(v[5],u*w)
                for p in P0:
                    for k in ('legL','legR'):
                        if k in p: p[k]=p[k].copy(); p[k][2]+=p[k][5]; p[k][5]=0
            o={}
            for i,p in enumerate(P0):
                for k,v in p.items(): o.setdefault(k,{})[str(i)]=np.round(v,4).tolist()
            if o: out[who]=o; print(s,who,{k:(len(v),'max wrist/ankle %.0f mm, elbow %.0f mm'%(1000*max(np.linalg.norm(x[:3]) for x in v.values()),1000*max(np.linalg.norm(x[3:]) for x in v.values()))) for k,v in o.items()},flush=True)
        json.dump(out,open(f'push/{s}.json','w'))
