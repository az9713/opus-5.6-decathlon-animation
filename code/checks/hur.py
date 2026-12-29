"""hurdle clearances in the recordings: which are true clearances, lead leg, height, speed, flight time"""
from cyc import *
def clear(x):
    "index of the clearance = highest hips, lead side"
    hp=(x[:,6]+x[:,7])/2; k=int(hp[:,2].argmax()); an=x[:,[10,11],2]; return k,hp,an
if __name__=='__main__':
    for a,v in refs(('hurdle',),1).items():
        for f,x,_ in v[::max(1,len(v)//6)]:
            k,hp,an=clear(x); vx=np.linalg.norm(np.diff(hp[:,:2],axis=0),axis=1).mean()*60; w=slice(max(0,k-14),k+15); pk=an[w].max(0); lead='LR'[int(an[w][:,1].argmax()<an[w][:,0].argmax())]
            print(a,f,len(x),'top at',k,'hip %.2f (run %.2f)'%(hp[k,2],np.median(hp[:,2])),'speed %.1f'%vx,'ankle peaks L %.2f R %.2f'%tuple(pk),'lead',lead)
