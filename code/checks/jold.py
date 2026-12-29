import pickle,numpy as np,glob; X='/tmp/decathlon_work/'
for f in sorted(glob.glob(X+'rec_old/*.pkl')):
    n=f[-7:-4]; Q=pickle.load(open(f,'rb'))['L']; Q=Q.get('Hero') or Q['Younger']; O=np.full((len(Q),13,3),np.nan)
    for i,q in enumerate(Q):
        if q is not None: J=np.array(q['J'],float); O[i]=J[[12,15,13,16,14,17,4,8,5,9,6,10,3]]
    np.save(X+f'mp/jo_{n}.npy',O); print(n,O.shape,'upper arm %.3f forearm %.3f thigh %.3f'%(np.nanmean(np.linalg.norm(O[:,0]-O[:,2],axis=1)),np.nanmean(np.linalg.norm(O[:,2]-O[:,4],axis=1)),np.nanmean(np.linalg.norm(O[:,6]-O[:,8],axis=1))))
