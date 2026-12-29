import pickle,numpy as np; X='/tmp/decathlon_work/'
O=pickle.load(open(X+'mp/imp_s07.pkl','rb'))
for o in O[384:860:16]:
    A=np.array(o[3],float); print('pic %.0f'%(o[0]*24+1),' '.join('%s r%.2f (%.2f,%.2f) z%.2f'%('LR'[i],np.hypot(A[i,0]-40,A[i,1]+8),A[i,0]-40,A[i,1]+8,A[i,2]) for i in (0,1)))
