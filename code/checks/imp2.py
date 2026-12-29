import pickle,numpy as np; X='/tmp/decathlon_work/'
for S in ('s03','s07','s09'):
    O=pickle.load(open(X+f'mp/imp_{S}.pkl','rb')); T=np.array([o[0] for o in O]); P=np.array([o[1] for o in O]); v=np.linalg.norm(np.diff(P,axis=0),axis=1)*96
    # print speed trace coarsely, distance hand-object
    h=np.array([np.min(np.linalg.norm(o[4]-o[1],axis=1)) if o[4] is not None else np.nan for o in O])
    print('==',S); 
    for i in range(0,len(O),12): print('%.2f(%d) z%.2f v%.1f h%.2f'%(T[i],T[i]*24+1,P[i,2],v[min(i,len(v)-1)],h[i]),end=' | ')
    print()
