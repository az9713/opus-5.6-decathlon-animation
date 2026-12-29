"""For each world-class athlete: best picture of our movement (inside its window) and best camera; what is left is technique error."""
import pickle,sys,numpy as np
X='/tmp/decathlon_work/'; R=pickle.load(open(X+'mp/refs.pkl','rb'))
W={'s01 1_set':(50,74),'s01 2_first_push':(76,94),'s01 3_first_step':(78,102),'s01 4_drive_front':(82,112),'s01 6_flight':(110,200),
's02 2_flight':(137,178),'s02 4_reach':(165,192),'s02 5_reach_front':(165,192),'s02 6_sand':(180,212),
's03 1_neck':(60,116),'s03 3_power':(102,117),'s03 6_release':(112,124),
's04 1_kerr_curve':(60,118),'s04 3_barshim_toeoff':(122,138),'s04 5_kerr_silesia':(130,152),'s04 6_kerr_paris_cover':(142,172),'s04 7_barshim_243':(145,175),'s04 8_barshim_doha':(142,172),
's05 1_side':(10,170),'s05 2_side':(10,170),'s05 3_front':(10,170),'s05 4_finish':(10,210),'s05 5_finish':(10,210),
's06 3_olympic_side':(25,130),'s06 5_olympic_side':(25,130),'s06 7_front':(25,130),'s06 8_front':(25,130),
's07 1_windup':(30,140),'s07 2_turn':(134,162),'s07 3_turn':(134,166),'s07 4_power':(148,174),'s07 5_low':(148,174),'s07 6_power':(158,178),'s07 8_comp':(155,180),
's08 1_plant':(190,208),'s08 4_swing':(208,244),'s08 5_inverted':(238,264),'s08 6_bar':(262,292),'s08 8_fall':(262,296),
's09 1_cross':(40,94),'s09 2_impulse':(66,97),'s09 3_before_block':(84,101),'s09 4_block':(88,103),'s09 5_block':(88,103),'s09 6_bow':(92,105),'s09 8_follow':(102,124),
's10 2_side':(5,150),'s10 3_pack':(5,150),'s10 4_finish':(285,335)}
MIR={'s01','s02','s05','s06','s10'}   # which leg comes first is free
SEG=[('trunk',(0,1),(6,7)),('shoulders',(0,),(1,)),('hips',(6,),(7,)),('upper arm L',(0,),(2,)),('upper arm R',(1,),(3,)),('forearm L',(2,),(4,)),('forearm R',(3,),(5,)),('thigh L',(6,),(8,)),('thigh R',(7,),(9,)),('shin L',(8,),(10,)),('shin R',(9,),(11,))]
MP=[11,12,13,14,15,16,23,24,25,26,27,28]
LEGSWAP={'s09 6_bow'}      # seen by eye: here the detector took his left leg for the right one
HIDE={'s03 1_neck':(5,),'s08 6_bar':(11,)}      # seen by eye: the detector put this joint on the wrong spot (his wrist on his elbow; his ankle on the bar)
def segs(P): return np.stack([P[...,list(b),:].mean(-2)-P[...,list(a),:].mean(-2) for _,a,b in SEG],-2)
AZ=np.radians(np.arange(0,360,7.5)); EL=np.radians([-25,-15,-7,0,8,18,30,45]); RO=np.radians([-8,0,8])
def cams():
    o=[]
    for a in AZ:
        for e in EL:
            f=np.array((np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),-np.sin(e))); r=np.array((np.sin(a),-np.cos(a),0)); u=np.cross(r,f)
            for t in RO: o.append(np.stack((r*np.cos(t)+u*np.sin(t),-(u*np.cos(t)-r*np.sin(t)))))
    return np.array(o)          # n,2,3  (picture x right, y down)
CM=cams()
def fit(k,J,win=None):
    p,v=R[k][1]; P=p[MP]; vis=v[MP]
    vis=vis.copy()
    for j_ in HIDE.get(k,()): vis[j_]=0
    if k in LEGSWAP: P=P[[0,1,2,3,4,5,6,7,9,8,11,10]]; vis=vis[[0,1,2,3,4,5,6,7,9,8,11,10]]
    s=k[:3]; best=None
    for m in ((0,1) if s in MIR else (0,)):
        idx=[1,0,3,2,5,4,7,6,9,8,11,10] if m else range(12); Q=P[list(idx)]; vq=vis[list(idx)]; T=segs(Q); w=np.array([min(vq[list(a+b)])>.45 for _,a,b in SEG],float); w[1:3]*=.6
        if w[3:].sum()<2: continue
        a,b=win or W[k]; F=np.arange(a-1,min(b,len(J))); S=segs(J[F][:,:12]); S[:,0]*=1; Y=np.einsum('cij,fsj->cfsi',CM,S)       # cams,frames,segs,2
        num=(w[None,None,:,None]*Y*T).sum((2,3)); den=(w[None,None,:,None]*Y*Y).sum((2,3)); sc=np.maximum(num/den,1e-6); r=((w[None,None,:,None]*(Y*sc[...,None,None]-T)**2).sum((2,3))/((w[:,None]*T*T).sum()))**.5; r=np.where(np.isfinite(r),r,9); c,f=np.unravel_index(r.argmin(),r.shape)
        if best is None or r[c,f]<best[0]: best=(r[c,f],int(F[f])+1,c,m,sc[c,f],w,T,Y[c,f]*sc[c,f])
    return best
def degs(b):
    r,f,c,m,sc,w,T,Y=b; L=np.linalg.norm(T[0]) ; o={}
    for (n,_,_),wi,t,y in zip(SEG,w,T,Y):
        if wi<=0 or n in('shoulders','hips'): continue
        if min(np.linalg.norm(t),np.linalg.norm(y))<.25*L: continue      # pointing at the camera: angle says nothing
        o[n]=float(np.degrees(np.arccos(np.clip(t@y/np.linalg.norm(t)/np.linalg.norm(y),-1,1))))
    return o
if __name__=='__main__':
    JD=sys.argv[1] if len(sys.argv)>1 else 'mp/j_'; al=[]; O={}
    for k in W:
        J=np.load(X+JD+k[:3]+'.npy'); b=fit(k,J)
        if b is None: print(k,'too few visible joints'); continue
        d=degs(b); al+=d.values(); O[k]=b; print(f'{k:24s} picture {b[1]:3d}  mean {np.mean(list(d.values())):3.0f}   '+'  '.join(f'{n} {x:.0f}' for n,x in d.items() if x>18))
    a=np.array(al); print('ALL: median %.0f, 75%% %.0f, 90%% %.0f, over 30: %d of %d'%(np.median(a),np.percentile(a,75),np.percentile(a,90),(a>30).sum(),len(a))); pickle.dump(O,open(X+'mp/ground.pkl','wb'))
