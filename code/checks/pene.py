"""pene.py : EVERY picture: (a) limbs passing through each other (tapered capsules), (b) upper arm behind the trunk beyond what real athletes reach"""
import pickle,numpy as np,sys,os,glob; X='/tmp/decathlon_work/'; n1=lambda a:a/(np.linalg.norm(a)+1e-9)
def parts(J):
    P={'trunk':(J[0],J[0]*.12+J[1]*.88,.10,.10),'head':(J[1]+n1(J[3])*.10,J[1]+n1(J[3])*.20,.08,.08)}
    for k,c in (('L',4),('R',8)): P[k+' thigh']=(J[c],J[c+1],.075,.052); P[k+' shin']=(J[c+1],J[c+2],.050,.035); P[k+' foot']=(J[c+2],J[c+3],.035,.03)
    for k,c in (('L',12),('R',15)): w=J[c+2]; P[k+' upper arm']=(J[c],J[c+1],.045,.038); P[k+' forearm']=(J[c+1],w,.038,.026); P[k+' hand']=(w,w+n1(w-J[c+1])*.09,.022,.018)
    return P
g=np.linspace(0,1,13)
def deep(a,b):
    p=a[0]+(a[1]-a[0])*g[:,None]; q=b[0]+(b[1]-b[0])*g[:,None]; ra=a[2]+(a[3]-a[2])*g; rb=b[2]+(b[3]-b[2])*g; return float((ra[:,None]+rb[None]-np.linalg.norm(p[:,None]-q[None],axis=-1)).max())
PA=[(k+x,z) for k in 'LR' for x in (' hand',' forearm') for z in ('L thigh','L shin','L foot','R thigh','R shin','R foot','trunk','head')]+[('L hand','R forearm'),('R hand','L forearm'),('L forearm','R forearm'),('L shin','R shin'),('L foot','R shin'),('R foot','L shin'),('L foot','R foot'),('L thigh','R shin'),('R thigh','L shin')]
def ext(J):
    up=n1(J[1]-J[0]); r=n1(J[15]-J[12]); f=n1(np.cross(up,r)); o=[]
    for a,b in ((12,13),(15,16)): u=n1(J[b]-J[a]); o.append((np.degrees(np.arctan2(-(u@f),-(u@up))),np.degrees(np.arcsin(min(1,abs(u@r))))))
    return o
if __name__=='__main__':
    for s in sys.argv[1:]:
        for who,Q in pickle.load(open(X+f'rec/{s}.pkl','rb'))['L'].items():
            O={}
            for i,q in enumerate(Q):
                if q is None: continue
                J=np.array(q['J'],float); P=parts(J)
                for a,b in PA:
                    d=deep(P[a],P[b])*100
                    if d>2.5: O.setdefault(a+' in '+b,[]).append((i+1,d))
                if who=='Hero':
                    for k,(e,l) in zip('LR',ext(J)):
                        if 65<e<170 and l<50: O.setdefault(k+' upper arm behind trunk, deg',[]).append((i+1,e))
            for k,v in O.items(): m=max(v,key=lambda z:z[1]); print(f'{s} {who:7s} {k:32s} {len(v):4d} pictures {v[0][0]}-{v[-1][0]}, worst {m[1]:.0f} at {m[0]}')
