from clip import *
u=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
for ev,a,f in (('shotput','S02','20250125_01'),('javelin','S03','20250125_06'),('discus','S00','20250125_01'),('running','S09',None),('sprint','S04','20250126_10')):
    if f is None: f=sorted(glob.glob(D+ev+f'/{a}/*'))[0].split('/')[-1][:-4]
    x=load(ev,a,f); g=lambda i:x[:,i]; lat=u(g(53)-g(68)); up=u((g(53)+g(68))/2-(g(41)+g(40))/2); up=u(up-lat*(up*lat).sum(1,keepdims=True)); C=np.stack([np.cross(lat,up),lat,up],-1)
    fw=u(g(48)-g(49)); le=g(51)-g(50); le=u(le-fw*(le*fw).sum(1,keepdims=True)); hu=np.cross(fw,le); top=u(g(52)-g(47)); r=np.linspace(0,len(x)-1,14).astype(int); L=lambda v:np.einsum('nji,nj->ni',C,v)
    nod=lambda v:np.degrees(np.arctan2(L(v)[:,0],L(v)[:,2])); ang=np.degrees(np.arccos((hu*up).sum(1))); print(ev,a,f,'\n head nod against chest (nasion frame)',nod(hu)[r].round().astype(int),'\n head nod (ear to top)               ',nod(top)[r].round().astype(int),'\n total ',ang[r].round().astype(int),'\n chest lean',np.degrees(np.arcsin(-C[:,2,0]))[r].round().astype(int),' head pitch in the world (nasion frame)',np.degrees(np.arcsin(-fw[:,2]))[r].round().astype(int))
