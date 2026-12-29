import pickle,numpy as np,re; X='/tmp/decathlon_work/'
src=open(X+'work/film.py').read(); FY=float(re.search(r'\bFY\s*=\s*(-?[\d.]+)',src).group(1))
for S,a,b,Rr in (('s03',3.05,5.99,1.0675),('s07',4.05,8.95,1.25),('s09',2.05,4.95,None)):
    O=pickle.load(open(X+f'mp/imp_{S}.pkl','rb')); T=np.array([o[0] for o in O]); P=np.array([o[1] for o in O]); H=np.array([np.min(np.linalg.norm(o[4]-o[1],axis=1)) if o[4] is not None else 9 for o in O])
    w=(T>a)&(T<b); fl=np.where(w&(H>.3))[0]; k0=fl[0]; fl=fl[(T[fl]<T[k0]+.7)]
    t=T[fl]-T[k0]; cz=np.polyfit(t,P[fl,2],2); vx=np.polyfit(t,P[fl,0],1)[0]; vy=np.polyfit(t,P[fl,1],1)[0]; r=np.sqrt(-2*cz[0]/9.81); res=np.abs(np.polyval(cz,t)-P[fl,2]).max()
    k=k0
    while H[k]>H[w&(T<T[k0]-.1)].max()+.005: k-=1
    vh=np.linalg.norm(P[k]-P[k-1])*96/r; vz=cz[1]/r; dt=(T[k]-T[k0])/r; vz0=vz-9.81*dt; vh2=np.hypot(vx,vy)/r; before=(P[k]-P[k-1])*96/r; aft=np.array([vx/r,vy/r,vz0])
    print(S,'released picture %.1f'%(T[k]*24+1),'height %.2f m'%P[k,2],'playback %.2f x real'%r,'| flight: speed %.1f m/s, angle %.0f deg, sideways %.1f deg, off a parabola %.1f cm'%(np.hypot(vh2,vz0),np.degrees(np.arctan2(vz0,vh2)),np.degrees(np.arctan2(vy,vx)),res*100),'| just before in the hand %.1f m/s, direction change %.0f deg'%(vh,np.degrees(np.arccos(before@aft/np.linalg.norm(before)/np.linalg.norm(aft)))))
    if S=='s09': ax=O[k][2]; print('   javelin points up %.0f deg (axis) at release'%np.degrees(np.arcsin(abs(ax[2]))))
    A=np.array([o[3] for o in O],float); Xc=float(re.search(r'def '+S+r'\(.*?\bX\s*=\s*([\d.]+)',src,re.S).group(1))
    if Rr: d=np.hypot(A[...,0]-Xc,A[...,1]-FY); I=w[:,None]&(A[...,2]<.13); print('   ring radius',Rr,'| farthest ankle on the ground',np.round([d[I[:,i],i].max() for i in (0,1)],2))
    for i in (0,1):
        v=np.linalg.norm(np.diff(A[:,i,:2],axis=0),axis=1)*96/r; g=w[1:]&(A[1:,i,2]<A[w,i,2].min()+.012); print('   foot','LR'[i],'flat on the ground %d steps, slides: median %.2f, 95%% %.2f m/s'%(g.sum(),np.median(v[g]),np.percentile(v[g],95)))
