"""recorded hurdle clearances: directions of trunk, arms, legs over the way of the hips from the top of the flight; lead leg = left (mirrored if needed)"""
from cyc import *
def one(x):
    hp=(x[:,6]+x[:,7])/2; k=int(hp[:,2].argmax()); vv=hp[min(len(x)-1,k+12)]-hp[max(0,k-12)]; vv[2]=0; af=((x[:,[10,11]]-hp[:,None])@(vv/np.linalg.norm(vv)))[max(0,k-3):k+3].mean(0); lead=int(af[1]>af[0]); y=mirror(x) if lead else x.copy()
    hp=(y[:,6]+y[:,7])/2; v=hp[min(len(y)-1,k+12),:2]-hp[max(0,k-12),:2]; h=np.arctan2(v[1],v[0]); c,s=np.cos(-h),np.sin(-h); y=y@np.array([[c,-s,0],[s,c,0],[0,0,1]]).T; hp=(y[:,6]+y[:,7])/2; return y,hp[:,0]-hp[k,0],hp[:,2],k,lead
if __name__=='__main__':
    G=np.arange(-1.9,2.31,.1); T={}
    for a,v in refs(('hurdle',),1).items():
        A=[]
        for f,x,_ in v:
            y,d,z,k,l=one(x); 
            if z[k]-np.median(z)<.17 or d[0]>-1.95 or d[-1]<2.35: continue
            q=segs(y); o=np.maximum.accumulate(d); A.append((np.stack([np.stack([np.interp(G,o,q[:,i,c]) for c in range(3)],1) for i in range(11)],1),l,z[k],np.linalg.norm(np.diff(y[:,0,:2],axis=0),axis=1).mean()*60))
        if A: T[a]=A; print(a,'clearances',len(A),'lead right',sum(z[1] for z in A),'hip top %.2f'%np.mean([z[2] for z in A]),'speed %.1f'%np.mean([z[3] for z in A]))
    # spread inside an athlete and between athletes
    M={a:np.mean([z[0] for z in A],0) for a,A in T.items()}; M={a:m/np.linalg.norm(m,axis=-1,keepdims=True) for a,m in M.items()}; ang=lambda p,q:np.degrees(np.arccos(np.clip((p*q).sum(-1),-1,1)))
    for a,A in T.items(): print(a,'own spread',np.mean([ang(z[0],M[a]) for z in A],(0,1)).round().astype(int))
    K=list(M); print('between athletes'); [print(' ',a,b,ang(M[a],M[b]).mean(0).round().astype(int)) for i,a in enumerate(K) for b in K[i+1:]]; print(NM); pickle.dump((G,M),open(X+'mp/hclip.pkl','wb'))
