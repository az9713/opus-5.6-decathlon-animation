"""3D test. Our joints vs. 3D motion recordings of real athletes (AthleticsPose, Suzuki et al. 2025, CC BY-NC-SA). Only the heading (turn about the vertical) is free."""
import numpy as np,glob,os,pickle,sys
X='/tmp/decathlon_work/'; D=X+'ds/d/data/AthleticsPoseDataset/raw_markers_in_world/'
IX=[53,68,58,73,62,77,24,6,27,9,33,15]                     # shL shR elL elR wrL wrR hipL hipR knL knR anL anR
SEG=[('trunk',(0,1),(6,7)),('shoulders',(0,),(1,)),('hips',(6,),(7,)),('upper arm L',(0,),(2,)),('upper arm R',(1,),(3,)),('forearm L',(2,),(4,)),('forearm R',(3,),(5,)),('thigh L',(6,),(8,)),('thigh R',(7,),(9,)),('shin L',(8,),(10,)),('shin R',(9,),(11,))]
NM=[s[0] for s in SEG]; Wt=np.array([1.5,.7,.5]+[1]*8,np.float32); MJ=[1,0,3,2,5,4,7,6,9,8,11,10]
def segs(P):
    S=np.stack([P[...,list(b),:].mean(-2)-P[...,list(a),:].mean(-2) for _,a,b in SEG],-2); return (S/np.linalg.norm(S,axis=-1,keepdims=True)).astype(np.float32)
def mirror(P): Q=P[...,MJ,:].copy(); Q[...,1]*=-1; return Q
def near(A,B,ch=256):
    """A n,11,3 ; B m,11,3 -> index of nearest and per limb angles, best heading"""
    I=np.zeros(len(A),int); G=np.zeros((len(A),11),np.float32); Bx,By,Bz=B[...,0],B[...,1],B[...,2]; w=Wt
    for k in range(0,len(A),ch):
        a=A[k:k+ch]; c=(a[...,0]*w)@Bx.T+(a[...,1]*w)@By.T; s=(a[...,0]*w)@By.T-(a[...,1]*w)@Bx.T; z=(a[...,2]*w)@Bz.T; j=(np.hypot(c,s)+z).argmax(1); I[k:k+ch]=j; r=np.arange(len(a)); t=np.arctan2(s[r,j],c[r,j]); b=B[j]; ct,st=np.cos(t)[:,None],np.sin(t)[:,None]
        cs=(a[...,0]*ct-a[...,1]*st)*b[...,0]+(a[...,0]*st+a[...,1]*ct)*b[...,1]+a[...,2]*b[...,2]; G[k:k+ch]=np.degrees(np.arccos(np.clip(cs,-1,1)))
    return I,G
USED=('hurdle/S18/','shotput/S02/20250125_01','discus/S00/20250125_01','javelin/S03/20250125_06') if __import__('os').environ.get('HOLD') else ()      # recordings that drive the film are never used to judge it
def refs(ev,step=2):
    O={}
    for e in ev:
        for f in sorted(glob.glob(D+e+'/*/*.npy')):
            if any(z in f for z in USED): continue
            x=np.load(f)[:,IX]/1000.; a=f.split('/')[-2]; O.setdefault(a,[]).append((os.path.basename(f)[:-4],x[::step],e))
    return O
EV={'s01':(('sd','sprint'),(70,240),1),'s05':(('sprint','running'),(10,190),1),'s06':(('hurdle','sprint'),(25,138),1),'s10':(('running',),(5,268),1),'s03':(('shotput',),(104,145),0),'s07':(('discus',),(97,190),0),'s09':(('javelin',),(49,120),0)}
if __name__=='__main__':
    for s,(ev,win,mir) in EV.items():
        R=refs(ev,1); n={a:sum(len(x) for _,x,_ in v) for a,v in R.items()}; print(s,ev,'athletes',len(R),'poses',sum(n.values()))
    for ev in ('shotput','discus','javelin'):
        for a,v in refs((ev,),1).items():
            for f,x,_ in v[:3]:
                sp=np.linalg.norm(np.diff(x[:,[4,5]],axis=0),axis=-1).max(0); t=segs(x)[:,1]; h=np.unwrap(np.arctan2(t[:,1],t[:,0])); print(ev,a,f,len(x),'fastest wrist','LR'[int(sp[1]>sp[0])],'step per picture L %.3f R %.3f'%tuple(sp),'shoulder line turns %.0f deg'%np.degrees(h[-1]-h[0]))
    import json
