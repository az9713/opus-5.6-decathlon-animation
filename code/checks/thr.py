"""facts of every recorded throw: release time, speed, direction, footwork, throwing hand"""
from mo import *
for ev in ('shotput','discus','javelin'):
    for a,v in refs((ev,),1).items():
        for f,_,_ in v[::1 if ev!='javelin' else 3]:
            x=np.load(D+f'{ev}/{a}/{f}.npy')/1000; h=x[:,81]; V=np.gradient(h,1/60.,axis=0); sp=np.linalg.norm(V,axis=1); k=int(sp.argmax()); hp=x[:,0]; toe=x[:,[37,19]]; hel=x[:,[36,18]]
            t=x[:,[53,68]]; b=t[:,0]-t[:,1]; yaw=np.degrees(np.unwrap(np.arctan2(b[:,1],b[:,0])))
            jump=np.linalg.norm(np.diff(x,axis=0),axis=-1).max()
            print(ev,a,f,len(x),'release',k,'hand speed %.1f dir (%.1f %.1f %.1f) hand height %.2f'%(sp[k],*V[k],h[k,2]),'hip path (%.1f %.1f)->(%.1f %.1f)'%(*hp[max(0,k-90),:2],*hp[k,:2]),'turn 1.5 s before %.0f'%(yaw[k]-yaw[max(0,k-90)]),'start %.0f'%(yaw[k]-yaw[0]),'stature %.2f'%np.percentile(x[:,52,2],95),'largest jump %.2f'%jump)
