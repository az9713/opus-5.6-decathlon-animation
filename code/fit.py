"""Elbows for a whole shot at once: fit.py s00 ...  Reads the recorded poses (rec/), writes elbows/<scene>.json. Cost of every elbow position = joint limits + body in the way; the cheapest smooth path wins."""
import sys,json,pickle,os; import numpy as np; import human; from human import Human,unit
REC=os.environ.get('REC','rec'); CUT=dict(s00=(4,7),s01=(3,5,9),s02=(2,5,9),s03=(3,6),s04=(3,4.2,9),s05=(4,8),s06=(5,8),s07=(2,4,9,11),s08=(4,7,13),s09=(2,5,8),s10=(4,11,15,19),s11=())
H=Human(); H.want=True; os.makedirs('elbows',exist_ok=True)
# where top athletes carry the elbow (chest frame: forward, left, up): scene, side -> pictures, direction, weight
LIKE={('s03','R'):[(1,115,(.1,-.85,-.5),40.)],('s09','R'):[(50,99,(0,-.35,-1),2.)]}
def like(n,nm,k,i,dr):
    c=0
    for a,b,v,w in LIKE.get((n,k),[]) if nm=='Hero' else []:
        r=min(1,max(0,(i-a+3)/6),max(0,(b-i)/6)) if a>1 else min(1,max(0,(b-i)/6)); c=c+w*r*(1-dr@unit(np.array(v)))
    return c
for n in sys.argv[1:]:
    out={}
    for nm,Q in pickle.load(open(f'{REC}/{n}.pkl','rb'))['L'].items():
        R={k:[None]*len(Q) for k in 'LR'}; shots=[]; cur=[]
        for i,q in enumerate(Q):
            if i and any(i-1<c*24<=i for c in CUT[n]): shots.append(cur); cur=[]
            if q is None or abs(q['J'][0][1])>30 or q['J'][0][0]<-55: continue
            d=q['d']; H.now=(n,i); H.grip={'LR'[k]:g for k,g in d.get('grip',{}).items()}; H.held={'LR'[k]:g for k,g in d.get('held',{}).items()}; H.cand={}; H.solve(q['J'],d['Rp'],d['Rc']); ms=d.get('meas',(0,0)); cur.append((i,{k:(v[0]+like(n,nm,k,i,v[1])+80*max(0,ms['LR'.index(k)])*(1-v[1]@v[1][15]),*v[1:]) for k,v in H.cand.items()}))
        shots.append(cur)
        for sh in shots:
            for k in 'LR':
                if not sh: continue
                co=[c[k][0] for _,c in sh]; dr=[c[k][1] for _,c in sh]; tot=co[0]; bk=[]
                for a in range(1,len(sh)):
                    gap=sh[a][0]-sh[a-1][0]; an=np.degrees(np.arccos(np.clip(dr[a-1]@dr[a].T,-1,1)))/gap; t=tot[:,None]+(an/14)**2*.5+np.maximum(0,an-40)**2/40; j=t.argmin(0); bk.append(j); tot=t.min(0)+co[a]
                p=[int(tot.argmin())]
                for j in bk[::-1]: p.append(int(j[p[-1]]))
                p=p[::-1]; V=np.array([dr[a][p[a]] for a in range(len(sh))])
                for _ in range(3): W=V.copy(); W[1:-1]=.5*V[1:-1]+.25*(V[:-2]+V[2:]); V=np.array([unit(w) for w in W])
                for a,(i,_) in enumerate(sh): R[k][i]=np.round(V[a],4).tolist()
        out[nm]=R
    json.dump(out,open(f'elbows/{n}.json','w'))
