import numpy as np,pickle; X='/tmp/decathlon_work/'
j=lambda s:np.load(X+f'mp/j_{s}.npy')[:,:12]; a=lambda p,q,r:np.degrees(np.arccos(np.dot(p-q,r-q)/np.linalg.norm(p-q)/np.linalg.norm(r-q)))
J=j('s02')
for i in (134,135,136): t=J[i-1,8]-J[i-1,6]; print('long jump picture',i,'free thigh from horizontal %.0f'%np.degrees(np.arcsin(t[2]/np.linalg.norm(t))),'take-off knee %.0f'%a(J[i-1,7],J[i-1,9],J[i-1,11]))
J=j('s08'); R=pickle.load(open(X+'rec/s08.pkl','rb'))['L']['Hero']
for i in (202,203,204,205): d=R[i-1]['d']; print('vault picture',i,'hands apart %.2f'%np.linalg.norm(J[i-1,4]-J[i-1,5]),'top wrist height %.2f'%J[i-1,5,2],'top wrist ahead of take-off ankle %.2f'%(J[i-1,5,0]-J[i-1,10,0]),'pitch L',round(d['pitch'][0]),'plant',d['plant'])
J=j('s06'); R=pickle.load(open(X+'rec/s06.pkl','rb'))['L']['Hero']; fr=0
for i in range(30,140):
    p,q=R[i-1]['d']['plant'],R[i-2]['d']['plant']
    if p[0] is not None and q[0] is None: 
        for h in (22.86,32.0,41.14,50.28):
            if 0<R[i-1]['d']['P'][0]-h<2: print('hurdle %.1f lands picture'%h,i,'lead knee %.0f'%a(J[i-1,6],J[i-1,8],J[i-1,10]),'picture before %.0f'%a(J[i-2,6],J[i-2,8],J[i-2,10]))
