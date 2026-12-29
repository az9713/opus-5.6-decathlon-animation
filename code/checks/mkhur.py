"""mean of the recorded clearances of S18 over the phase of the flight: -1 = the trailing foot leaves, 0 = hips highest, 1 = the lead foot lands; lead leg = left -> work/mocap.npz 'hur.*'"""
from hclip import *; from clip import M,load
SW={'r':'l','l':'r'}; pair={k:(SW[k[0]]+k[1:]) for k in M if k[0] in 'rl' and SW[k[0]]+k[1:] in M}; u=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True); PH=np.linspace(-1.35,1.75,63); A={}; Q=[]
for f in sorted(glob.glob(D+'hurdle/S18/*.npy')):
    x=load('hurdle','S18',f.split('/')[-1][:-4]); _,_,_,k,lead=one(x[:,IX])
    hp=(x[:,6]+x[:,24])/2; v=hp[min(len(x)-1,k+12),:2]-hp[max(0,k-12),:2]; h=np.arctan2(v[1],v[0]); c,s=np.cos(-h),np.sin(-h); x=x@np.array([[c,-s,0],[s,c,0],[0,0,1]]).T
    if lead: g=lambda *n:x[:,[M[pair.get(i,i)] for i in n]].mean(1)*np.array([1,-1,1])
    else: g=lambda *n:x[:,[M[i] for i in n]].mean(1)
    hp=(g('lh')+g('rh'))/2; d=hp[:,0]-hp[k,0]; b=lambda p:(g(p+'b')+g(p+'5'))/2; sp=lambda p:np.linalg.norm(np.gradient(b(p),1/60.,axis=0),axis=1); 
    to=max([i for i in range(max(0,k-25),k) if sp('r')[i]<2.2 and b('r')[i,2]<.14],default=None); la=min([i for i in range(k,min(len(x),k+25)) if sp('l')[i]<2.2 and b('l')[i,2]<.14],default=None)
    if to is None or la is None: continue
    ph=np.where(d<0,d/abs(d[to]),d/d[la]); ph=np.maximum.accumulate(ph)
    if ph[0]>PH[0] or ph[-1]<PH[-1]: continue
    lat=u(g('lh')-g('rh')); lo=u(g('t10','xi')-hp); lo=u(lo-lat*(lo*lat).sum(1,keepdims=True)); O=dict(Rp=np.stack([np.cross(lat,lo),lat,lo],-1)); up=u(g('ls','rs')-g('t10','xi')); l2=np.cross(up,g('man')+g('xi')-g('c7')-g('t10')); l2=u(l2-up*(l2*up).sum(1,keepdims=True)); O['Rc']=np.stack([np.cross(l2,up),l2,up],-1); fw=u(g('nas')-g('bh')); le=g('lea')-g('rea'); le=u(le-fw*(le*fw).sum(1,keepdims=True)); n=np.radians(12); O['Rh']=np.stack([fw,le,np.cross(fw,le)],-1)@np.array([[np.cos(n),0,np.sin(n)],[0,1,0],[-np.sin(n),0,np.cos(n)]])
    for p in 'lr':
        P=p.upper(); O['ua'+P]=u(g(p+'e')-g(p+'s')); O['fa'+P]=u(g(p+'w')-g(p+'e')); O['th'+P]=u(g(p+'k')-g(p+'h')); O['sh'+P]=u(g(p+'a')-g(p+'k')); O['to'+P]=u(g(p+'t')-g(p+'he'))
    for n_,v in O.items(): w=v.reshape(len(v),-1); A.setdefault(n_,[]).append(np.stack([np.interp(PH,ph,w[:,c]) for c in range(w.shape[1])],1).reshape(len(PH),*v.shape[1:]))
    Q.append((d[to],d[la],(la-to-1)/60.,hp[k,2],180-np.degrees(np.arccos((O['thL'][la]*-O['shL'][la]).sum()))))
Q=np.array(Q); print('clearances',len(Q),'leaves %.2f m before, lands %.2f m after the top, in the air %.2f s, hip %.2f, lead knee at landing %.0f'%tuple([*Q.mean(0)[:4],180-Q.mean(0)[4]]))
Z=dict(np.load(X+'work/mocap.npz')); [Z.pop(k) for k in list(Z) if k.startswith('hur.')]; Z['hur.PH']=PH
for n_,v in A.items(): m=np.mean(v,0); Z['hur.'+n_]=m if n_[0]=='R' else u(m)
np.savez_compressed(X+'work/mocap.npz',**Z); open(X+'nine/mkall.sh','w').write('P=%spose/v/bin/python; cd %snine; $P mkclip.py && $P mkhur.py\n'%(X,X))
