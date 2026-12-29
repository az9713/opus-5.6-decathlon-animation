"""every person big enough and completely visible in the new stills -> cut-outs (no measuring here)"""
import glob,os,pickle,sys,numpy as np; X='/tmp/decathlon_work/'
from PIL import Image; from ultralytics import YOLO; import torch; torch.set_num_threads(2); part=int(sys.argv[1])
m=YOLO(X+'det2/y.pt'); O=[]
for f in sorted(glob.glob(X+'hold/s*.jpg'))[part::2]:
    im=Image.open(f).convert('RGB'); a=np.array(im); r=m.predict(a[...,::-1].copy(),imgsz=640,conf=.25,verbose=False)[0]
    if r.keypoints is None or len(r.keypoints)==0: continue
    K=r.keypoints.xy.cpu().numpy()[:,5:17]; C=r.keypoints.conf.cpu().numpy()[:,5:17]
    for i in range(len(K)):
        n=(C[i]>.5).sum(); s=np.ptp(K[i][C[i]>.5],axis=0).max() if n>3 else 0
        if n>=11 and s>.33*im.height and s>150: O.append((os.path.basename(f)[:-4],i,K[i],C[i]))
pickle.dump(O,open(X+f'hold/people{part}.pkl','wb')); print(part,len(O))
