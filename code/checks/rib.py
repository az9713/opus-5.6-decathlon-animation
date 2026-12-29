from clip import *
u=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
def tw(A,B): C=np.einsum('nji,njk->nik',A,B); return np.degrees(np.arctan2(C[:,1,0]-C[:,0,1],C[:,0,0]+C[:,1,1]))
def fr(x,lat,up): up=u(up); lat=u(lat-up*(lat*up).sum(1,keepdims=True)); return np.stack([np.cross(lat,up),lat,up],-1)
for ev,a,f in (('discus','S00','20250125_01'),('discus','S02','20250125_08'),('javelin','S03','20250125_06'),('shotput','S00','20250125_01'),('sprint','S04','20250126_10')):
    x,k,*_=info(ev,a,f); g=lambda i:x[:,i]; hp=(g(6)+g(24))/2; low=(g(41)+g(40))/2; PV=fr(x,g(24)-g(6),low-hp); SH=fr(x,g(53)-g(68),(g(53)+g(68))/2-low)
    fw=(g(44)+g(40))/2-(g(46)+g(41))/2; up=(g(44)+g(46))/2-low; up=u(up); fw=u(fw-up*(fw*up).sum(1,keepdims=True)); RB=np.stack([fw,np.cross(up,fw),up],-1); AS=fr(x,g(22)-g(4),low-hp)
    r=np.arange(max(0,k-90),min(len(x)-1,k+40),10); print(ev,a,f,'\n  shoulder line vs hips',tw(PV,SH)[r].round().astype(int),'\n  ribs vs hips         ',tw(PV,RB)[r].round().astype(int),'\n  hip joints vs front pelvis bones',tw(PV,AS)[r].round().astype(int))
z=np.load(X+'work/mocap.npz'); D3=np.array((np.cos(np.radians(33)),0,np.sin(np.radians(33)))); k=int(z['jav.k0'])
for q in range(-60,6,6): f,p,fa=[z['jav.'+n][k+q] for n in ('fiR','paR','faR')]; n0=u(p-D3*(p@D3)); F0=np.cross(n0,-D3); F=F0*np.cos(np.radians(48))-D3*np.sin(np.radians(48)); print(q,'fingers to javelin axis %.0f'%np.degrees(np.arccos(f@D3)),'| palm vs across-javelin %.0f'%np.degrees(np.arccos(p@n0)),'| wrist bend with new grip %.0f'%np.degrees(np.arccos(F@fa)),'turned from the recorded hand %.0f'%np.degrees(np.arccos(F@f)))
