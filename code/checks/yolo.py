"""second, independent pose detector (YOLO11x-pose, COCO joints) on the same pixels; the person who overlaps the first detector's person best"""
import pickle,sys,numpy as np,os; X='/tmp/decathlon_work/'; os.environ['YOLO_OFFLINE']='1'
from ultralytics import YOLO; import torch; torch.set_num_threads(4)
R=pickle.load(open(X+sys.argv[1],'rb')); m=YOLO(X+'det2/y.pt'); O={}
MP=[11,12,13,14,15,16,23,24,25,26,27,28]
for k,(a,(p,v)) in R.items():
    r=m.predict(a[...,::-1].copy(),imgsz=960,conf=.1,verbose=False)[0]
    if r.keypoints is None or len(r.keypoints)==0: continue
    K=r.keypoints.xy.cpu().numpy()[:,5:17]; C=r.keypoints.conf.cpu().numpy()[:,5:17]; q=p[MP]
    d=np.median(np.linalg.norm(K-q,axis=-1),1); i=int(d.argmin()); O[k]=(K[i],C[i])
pickle.dump(O,open(X+sys.argv[2],'wb')); print(len(R),len(O))
