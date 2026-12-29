"""Body test on every recorded pose. audit2.py s00 ...  joints, shoulder rise, skin, limbs through the body, jumps"""
import sys,pickle; sys.dont_write_bytecode=True; sys.path.insert(0,'.'); import numpy as np
from human import Human,SI,wsum,unit,elbows,NOW
X='/tmp/decathlon_work/'; H=Human(); V,W=H.V,H.W; ang=lambda a,b:float(np.degrees(np.arccos(np.clip(unit(a)@unit(b),-1,1))))
E=np.array(sorted({tuple(sorted((f[i],f[(i+1)%len(f)]))) for f in H.F for i in range(len(f))})); L0=np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1); ok=L0>.005; E,L0=E[ok],L0[ok]
RG={'shoulder':wsum(W,'clav.L','clav.R','scap.L','scap.R','upperarm.L','upperarm.R')+W[:,SI['chest']],'elbow+forearm':wsum(W,'forearm.L','forearm.R'),'hand':wsum(W,'hand.L','hand.R'),'hip+back':W[:,[SI[k] for k in ('pelvis','sp5','sp4','sp3','sp2','thigh.L','thigh.R')]].sum(1),'knee+foot':wsum(W,'shin.L','shin.R','foot.L','foot.R'),'neck+head':wsum(W,'neck','head')}
rg=np.array(list(RG.values())).argmax(0)[E[:,0]]; RN=list(RG)
CUT=dict(s00=(4,7),s01=(3,5,9),s02=(2,5,9),s03=(3,6),s04=(3,4.2,9),s05=(4,8),s06=(5,8),s07=(2,4,9,11),s08=(4,7,13),s09=(2,5,8),s10=(4,11,15,19),s11=())
for n in sys.argv[1:]:
    for nm,Q in pickle.load(open(__import__('os').environ.get('REC',X+'rec')+f'/{n}.pkl','rb'))['L'].items():
        bad={}; pv=[]; pr=None; vis=0; rep=lambda w,i,v:bad.setdefault(w,[]).append((i+1,v)); step=1 if nm in('Hero','Younger') else 3
        for i in range(0,len(Q),step):
            q=Q[i]
            if q is None or abs(q['J'][0][1])>30 or q['J'][0][0]<-55: pv=[]; pr=None; continue
            vis+=1; d,J=q['d'],q['J']; H.grip={'LR'[k]:g for k,g in d.get('grip',{}).items()}; H.held={'LR'[k]:g for k,g in d.get('held',{}).items()}; NOW[:]=[n,i]; H.elbow=elbows(nm); H.solve(J,d['Rp'],d['Rc']); T=H.T; P=H.skin(V,W); C=T['chest'][1]
            for k in 'LR':
                S,El,Wr=H.arm[k]; el=ang(El-S,-C[:,2]); fl=180-ang(S-El,Wr-El); ri=ang(T['scap.'+k][1][:,2],C[:,2]); u=C.T@unit(El-S); sg=1 if k=='L' else -1
                if el>120 and ri<20: rep('shoulder does not rise',i,round(ri))
                if fl>148: rep('elbow bent too far',i,round(fl))
                if -u[0]>.90: rep('upper arm too far back',i,round(ang(El-S,-C[:,2])))
                if u[1]*sg<-.62: rep('upper arm too far across the chest',i,round(float(u[1]*sg),2))
                if abs(H.twist[k])>115: rep('upper arm turned too far in its socket',i,round(H.twist[k]))
                if abs((H.ftw[k]-30*sg+180)%360-180)>95 and d.get('grip',{}).get('LR'.index(k),(0,0,0))[2]>.4: rep('forearm twisted too far',i,round(H.ftw[k]))
                wr=ang(T['hand.'+k][1][:,2],T['forearm.'+k][1][:,2]); 
                if wr>80: rep('wrist bent too far',i,round(wr))
                for nn,p in (('elbow',El),('forearm',(El+Wr)/2),('wrist',Wr),('hand',Wr-T['hand.'+k][1][:,2]*.09)):      # inside the trunk or the head?
                    x=C.T@(p-T['chest'][0]); t_=(x[0]-.0)/.095,x[1]/.135,(x[2]+.22)/.27
                    if sum(a*a for a in t_)<.8: rep(nn+' inside the trunk',i,round(sum(a*a for a in t_),2))
                    y=T['head'][1].T@(p-T['head'][0])-np.array((.02,0,.09))
                    if np.sqrt((y[0]/.095)**2+(y[1]/.075)**2+(y[2]/.12)**2)<.85: rep(nn+' inside the head',i,'')
            bk=ang(T['pelvis'][1][:,2],C[:,2]); nk=ang(T['head'][1][:,2],C[:,2]); pc=C.T@T['pelvis'][1]; tw=np.degrees(np.arctan2(pc[1,0]-pc[0,1],pc[0,0]+pc[1,1])); hy=np.degrees(np.arctan2(*(lambda m:(m[1,0]-m[0,1],m[0,0]+m[1,1]))(C.T@T['head'][1])))
            if bk>75: rep('back bent too far',i,round(bk))
            if abs(tw)>50: rep('waist twisted too far',i,round(float(tw)))
            if nk>60: rep('neck bent too far',i,round(nk))
            if abs(hy)>80: rep('head turned too far',i,round(float(hy)))
            for a,b in ((4,'L'),(8,'R')):
                h,kn,an,to=J[a:a+4]; fl=180-ang(h-kn,an-kn); 
                if fl>152: rep('knee bent too far',i,round(fl))
            r=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1)/L0
            for j,k in enumerate(RN):
                m=r[rg==j]; s_,c_=float((m>1.9).mean()*100),float((m<.30).mean()*100)
                if s_>2.5: rep(f'skin stretched: {k}',i,round(s_,1))
                if c_>4: rep(f'skin crushed: {k}',i,round(c_,1))
            if step==1:
                if any(i-3<=c*24<=i+0 for c in CUT[n]): pv=[]
                o=P-P.mean(0); pv=(pv+[o])[-3:]
                if len(pv)==3:
                    a=np.linalg.norm(pv[2]-2*pv[1]+pv[0],axis=1); pass
                R_={z:T[z][1] for z in T}
                for k_ in 'LR':
                    if H.arm[k_][1][2]<.03: rep('elbow under the ground',i,round(float(H.arm[k_][1][2]),2))
                if pr and not any(i-1<c*24<=i for c in CUT[n]):
                    for z in R_:
                        g=np.degrees(np.arccos(np.clip((np.trace(R_[z]@pr[z].T)-1)/2,-1,1)))
                        if g>(75 if z[:4] in ('foot','shin') else 70): rep('sudden turn: '+z,i,round(g))
                pr=R_
        if vis: print(f'== {n} {nm}: {vis*step} pictures, {len(bad)} findings',flush=True)
        for w,v in sorted(bad.items()): m=max(v,key=lambda x:abs(x[1]) if x[1]!='' else 0); print(f'   {w:40s}{len(v)*step:4d} pictures {v[0][0]}-{v[-1][0]}, worst {m[1]} at {m[0]}')
