"""recorded throws -> work/mocap.npz (feet locked while they are on the ground)"""
from clip import *
OUT={}; NOD=np.radians(12)      # the head markers read 12 degrees too high (runners who look straight ahead)
def make(name,ev,a,f,rot=0.,turnat=(0,0)):
    x,k,s,V,h,c,leg=info(ev,a,f); r=np.radians(rot); R=np.array([[np.cos(r),-np.sin(r),0],[np.sin(r),np.cos(r),0],[0,0,1]]); x=(x-np.array([*turnat,0]))@R.T; n=len(x); g=lambda *q:x[:,[M[i] for i in q]].mean(1); sc=.90/(leg[0]+leg[1]); u=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True); O=dict(k0=k,scale=sc,hip=(g('lh')+g('rh'))/2*sc)
    lat=u(g('lh')-g('rh')); lo=(g('t10','xi')-(g('lh')+g('rh'))/2); lo=u(lo-lat*(lo*lat).sum(1,keepdims=True)); O['Rp']=np.stack([np.cross(lat,lo),lat,lo],-1)
    up=u(g('ls','rs')-g('t10','xi')); f2=(g('man')+g('xi')-g('c7')-g('t10')); l2=np.cross(up,f2); l2=u(l2-up*(l2*up).sum(1,keepdims=True)); O['Rc']=np.stack([np.cross(l2,up),l2,up],-1)
    fw=u(g('nas')-g('bh')); le=g('lea')-g('rea'); le=u(le-fw*(le*fw).sum(1,keepdims=True)); O['Rh']=np.stack([fw,le,np.cross(fw,le)],-1)@np.array([[np.cos(NOD),0,np.sin(NOD)],[0,1,0],[-np.sin(NOD),0,np.cos(NOD)]])
    for i,q in enumerate('LR'):
        p=q.lower(); O['ua'+q]=u(g(p+'e')-g(p+'s')); fa=u(g(p+'w')-g(p+'e')); ua=O['ua'+q]; cs=(ua*fa).sum(1); per=u(fa-ua*cs[:,None]); FX=np.minimum(np.arccos(np.clip(cs,-1,1)),np.radians(146)); O['fa'+q]=ua*np.cos(FX)[:,None]+per*np.sin(FX)[:,None]; kp=(g('r2') if p=='r' else g('l2')); lp=g(p+'5h'); fi=u((kp+lp)/2-g(p+'w')); th=kp-lp; O['fi'+q]=fi; O['pa'+q]=u(np.cross(fi,th))*(-1 if q=='R' else 1)
        H,K,A=g(p+'h'),g(p+'k'),g(p+'a'); e=(K-(H+A)/2); w=u(A-H); O['kn'+q]=e-w*(e*w).sum(1,keepdims=True)
        ball=(g(p+'b')+g(p+'5'))/2*sc; v=g(p+'t')-g(p+'he'); yaw=np.unwrap(np.arctan2(v[:,1],v[:,0])); hz=np.hypot(v[:,0],v[:,1]); pit=np.degrees(np.arctan2(-v[:,2],np.maximum(hz,.02)))
        on=np.zeros(n,bool); 
        for a_,b_ in c[q]: on[a_:b_+1]=True
        base=np.median(ball[on,2]); pf=np.percentile(pit[on],20); pit=np.maximum(pit-pf,-25); z=np.maximum(0,ball[:,2]-base); t=np.arange(n); off=np.zeros((n,2)); lock=ball[:,:2].copy()
        for a_,b_ in c[q]: lock[a_:b_+1]=np.median(ball[a_:b_+1,:2],0)
        for m in range(2): d_=lock[:,m]-ball[:,m]; off[:,m]=np.interp(t,t[on],d_[on])                # the correction fades from one foothold to the next
        z=z*np.where(on,0,1); z=np.where(on,0,z*np.clip(np.minimum(np.abs(t-np.interp(t,t,np.where(on,t,-99))),99)/1,0,1)); O['bx'+q]=ball[:,:2]+off; O['yaw'+q]=yaw; O['pit'+q]=np.where(on,np.maximum(pit,0),pit); O['li'+q]=z; O['on'+q]=on
        if i==0: zl=np.median(g(p+'a')[on,2])*sc
        O['anz'+q]=np.median(g(p+'a')[on&(pit<8),2]) *sc if (on&(pit<8)).any() else zl
    O['hip'][:,2]+=.074-min(O['anzL'],O['anzR'])
    for n_,v in O.items(): OUT[name+'.'+n_]=v
    print(name,ev,a,f,'release',k,'scale %.2f'%sc,'hip at release',O['hip'][k].round(2),'feet at release L',O['bxL'][k].round(2),'R',O['bxR'][k].round(2),'hand speed %.1f'%(s*sc),'dir',(V@R.T).round(1),'ankle height',round(O['anzL'],3),round(O['anzR'],3))
make('disc','discus','S00','20250125_01',-14,(.435,.03)); make('jav','javelin','S03','20250125_06'); make('jav2','javelin','S03','20250125_12')
for a,f in (('S02','01'),('S02','03')): make('shot'+a+f,'shotput',a,'20250125_'+f)
np.savez_compressed(X+'work/mocap.npz',**OUT)
