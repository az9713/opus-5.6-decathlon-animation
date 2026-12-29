"""foam surface per picture and how deep hands/forearms/feet/shins/head lie under it (joint based) : matrec.py s04 s08"""
import os; X='/tmp/decathlon_work/'; os.makedirs(X+'mrec',exist_ok=True); os.environ['REC']=X+'mrec'
src=open(X+'nine/rec.py').read(); src=src.replace("film.Athlete=A;","""LOG=[]; CUR=[None]; _dt=film.dent_top
def dent_top(x,y,l,w,h):
    pr=_dt(x,y,l,w,h)
    def press(cx,cy,dep,sx,sy): CUR[0]=(x,y,l,w,h,cx,cy,dep,sx,sy); return pr(cx,cy,dep,sx,sy)
    return press
film.dent_top=dent_top
film.Athlete=A;""").replace("f(i/24); c=","CUR[0]=None; f(i/24); LOG.append(CUR[0]); c=").replace("pickle.dump(dict(L=L,","pickle.dump(LOG,open(X+n+'.foam','wb')); LOG=[]; pickle.dump(dict(L=L,")
exec(compile(src,'matrec','exec'))
import numpy as np; n1=lambda a:a/(np.linalg.norm(a)+1e-9)
for s in ARG:
    F=pickle.load(open(X+f'{s}.foam','rb')); Q=pickle.load(open(X+f'{s}.pkl','rb'))['L']['Hero']; O={}; pr=None
    for i,(m,q) in enumerate(zip(F,Q)):
        if q is None: continue
        pr=m or pr
        if pr is None: continue
        x,y,l,w,h,cx,cy,dep,sx,sy=pr; J=np.array(q['J'],float)
        for k,c,r in (('L elbow',13,.035),('R elbow',16,.035),('L wrist',14,.025),('R wrist',17,.025),('L knee',5,.05),('R knee',9,.05),('L ankle',6,.04),('R ankle',10,.04)):
            p=J[c]; 
            if abs(p[0]-x)>l/2-.1 or abs(p[1]-y)>w/2-.1: continue
            z=h-dep*np.exp(-(((p[0]-cx)/sx)**2+((p[1]-cy)/sy)**2)); d=(z-(p[2]-r))*100
            if d>2*r*100: O.setdefault(k,[]).append((i+1,d,2*r*100))
    print('==',s,'joints completely under the foam surface')
    for k,v in O.items(): m=max(v,key=lambda q:q[1]); print(f'  {k}: {len(v)} pictures {v[0][0]}-{v[-1][0]}, underside {m[1]:.0f} cm under the surface at {m[0]} (limb {m[2]:.0f} cm thick)')
