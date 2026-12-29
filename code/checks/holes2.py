"""holes.py sNN[:a:b] : from the film camera, does any line of sight reach the INSIDE of the body surface first (= a visible hole)? every 6th picture"""
def x_n(l,dr,p,Q): import numpy as np; l=np.array(l); dr=np.array(dr); t=(p-l)@dr; c=l+dr*t; return 'back wall',(Q.T@(l-p)).round(3).tolist(),'ray direction',(Q.T@dr).round(2).tolist(),'closest to hip centre',(Q.T@(c-p)).round(3).tolist()
import bpy,sys,os; A_=sys.argv[1:]; PL=eval(os.environ.get('PLUG','None')); src=open('/tmp/decathlon_work/nine/skinpen.py').read().split('for z in SC:')[0]; sys.argv=['x','1']; exec(src)
FA=[tuple(f) for f in Fc]; fs=np.array([a[f[0]] for f in FA])
PS=np.array([(np.sin(t)*np.cos(p),np.sin(t)*np.sin(p),np.cos(t)) for t in np.linspace(.001,np.pi-.001,9) for p in np.linspace(0,2*np.pi,16,endpoint=False)]); PF=[(i*16+j,(i+1)*16+j,(i+1)*16+(j+1)%16,i*16+(j+1)%16) for i in range(8) for j in range(16)]; TOT={}
for z in A_:
    s,*r=z.split(':'); R=pickle.load(open(X+f'rec/{s}.pkl','rb')); L=R['L']; Q=L.get('Hero') or L['Younger']; n=0; bad={}
    for i in range(int(r[0])-1 if r else 3,int(r[1]) if r else len(Q),6):
        q=Q[i]
        if q is None: continue
        d,J=q['d'],q['J']; H.grip={'LR'[k]:g for k,g in d.get('grip',{}).items()}; H.held={'LR'[k]:g for k,g in d.get('held',{}).items()}; NOW[:]=[s,i]; H.elbow=elbows('Hero'); H.solve(J,d['Rp'],d['Rc']); V=H.skin(handed(d),W); V=V[0] if isinstance(V,tuple) else V
        M,_=R['cam'][i]; o=np.array(M)[:3,3]; p_,Q_,_=H.T['pelvis']; PV=(p_+(PS*np.array(PL[1])+np.array(PL[0]))@Q_.T) if PL else np.zeros((0,3)); B=BVHTree.FromPolygons(V.tolist()+PV.tolist(),FA+([tuple(v+len(V) for v in f) for f in PF] if PL else [])); n+=1
        rt,up,bk=np.array(M)[:3,0],np.array(M)[:3,1],np.array(M)[:3,2]; rel=V-o; dep=-(rel@bk); u=(rel@rt)/dep; v=(rel@up)/dep
        if dep.min()<.05: continue
        for x in np.linspace(u.min(),u.max(),110):
            for y in np.linspace(v.min(),v.max(),110):
                dr=Vector((rt*x+up*y-bk).tolist()).normalized(); l,nm,ix,_=B.ray_cast(Vector(o.tolist()),dr)
                if l is not None and ix>=len(FA): TOT.setdefault(s,{}).setdefault(i+1,0); TOT[s][i+1]+=1
                elif l is not None and nm.dot(dr)>.02 and SEG[fs[ix]] not in ('head','neck3'): bad.setdefault(i+1,{}); g=SEG[fs[ix]]; (print('PT',s,i+1,x_n(l,dr,p_,Q_)) if g in ('sp5','pelvis') else None); bad[i+1][g]=bad[i+1].get(g,0)+1
    print(s,n,'rays | sp5/pelvis inside:',sum(v.get('sp5',0)+v.get('pelvis',0)+v.get('sp4',0) for v in bad.values()),'| plug visible:',TOT.get(s,{}),flush=True)
