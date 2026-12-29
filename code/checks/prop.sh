X=/tmp/decathlon_work; n=$1; export PROP=$2 RG=452,503 OMP_NUM_THREADS=1 REC=$X/pr/$n/rec; rm -rf $X/pr/$n; mkdir -p $X/pr/$n/rec; cp -r $X/work $X/pr/$n/w; cd $X/pr/$n/w; rm -f push/s10.json
$X/bv/bin/python $X/nine/recpart.py s10 2>&1 | grep -E "Error|line"; $X/bv/bin/python fit.py s10 >/dev/null 2>&1
$X/bv/bin/python - <<'P' 2>/dev/null | grep "^R"
import bpy,sys,pickle,os; sys.path.insert(0,'.'); import numpy as np, human; from human import *; H=Human(); Q=pickle.load(open(os.environ['REC']+'/s10.pkl','rb'))['L']['Hero']; o=[]; ang=lambda a,b:np.degrees(np.arccos(np.clip(a@b/np.linalg.norm(a)/np.linalg.norm(b),-1,1)))
for i,q in enumerate(Q):
    if q is None: continue
    d,J=q['d'],q['J']; H.grip={'LR'[k]:g for k,g in d.get('grip',{}).items()}; H.held={'LR'[k]:g for k,g in d.get('held',{}).items()}; NOW[:]=['s10',i]; H.elbow=elbows('Hero'); H.solve(J,d['Rp'],d['Rc']); S,E,W=[np.array(v) for v in H.arm['L']]; C=H.T['chest'][1]; u=C.T@unit(E-S); hd=H.T['hand.L'][1]; o.append((i+1,round(np.degrees(np.arctan2(-u[0],-u[2]))),round(180-ang(S-E,W-E)),round(ang(hd[:,2],E-W)),round(ang(hd[:,1],np.array([0,0,1.]))),round(E[2]*100),round(W[2]*100)))
print('R',os.environ['PROP'],'pic, behind trunk, elbow bend, wrist bend, palm tilt from flat, elbow cm, wrist cm',[x for x in o if x[0] in (458,461,464,467,471,476,481,486,491)])
P
