"""Joint angles in the picture (same detector on the real athlete and on ours, same camera angle)."""
import os,sys,json,numpy as np,mediapipe as mp
from PIL import Image,ImageDraw
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
X='/tmp/decathlon_work/'
L=V.PoseLandmarker.create_from_options(V.PoseLandmarkerOptions(base_options=P.BaseOptions(model_asset_path=X+'mp/heavy.task'),num_poses=4,min_pose_detection_confidence=.3))
def det1(im,pick):
    r=L.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.array(im))); B=None
    for lm in r.pose_landmarks or []:
        p=np.array([(a.x*im.width,a.y*im.height) for a in lm]); v=np.array([a.visibility for a in lm]); q=p[[11,12,23,24,25,26,27,28]]; size=np.ptp(q,axis=0).max(); 
        if B is None or size>B[2]: B=(p,v,size)
    return B
def crop2(im):           # second look, zoomed on the person
    b=det1(im,0)
    if b is None: return None
    q=b[0][11:33]; lo,hi=q.min(0),q.max(0); m=(lo+hi)/2; r=(hi-lo).max()*.72+8; c=im.crop([int(m[0]-r),int(m[1]-r),int(m[0]+r),int(m[1]+r)]).resize((640,640)); d=det1(c,0)
    if d is None: return b[0],b[1]
    return d[0]*(2*r/640)+m-r,d[1]
SW=[0]+[4,5,6,1,2,3]+[8,7,10,9]+[i+1 if i%2 else i-1 for i in range(11,33)]
def det(f):
    im=Image.open(f).convert('RGB'); a=crop2(im); fl=crop2(im.transpose(Image.FLIP_LEFT_RIGHT))
    if a is None: return None
    b=None
    if fl: b=fl[0].copy(); b[:,0]=im.width-b[:,0]; b=b[SW],fl[1][SW]
    return im,a,b
N=['elbow A','elbow B','knee A','knee B','upper arm A','upper arm B','thigh A','thigh B','trunk lean']
def ang(p,v):
    a=lambda u,w:np.degrees(np.arctan2(u[0]*w[1]-u[1]*w[0],u@w)); ms=(p[11]+p[12])/2; mh=(p[23]+p[24])/2; t=mh-ms; up=np.array((0,-1.)); o=[]
    for s in (0,1): o.append((a(p[13+s]-p[11+s],p[15+s]-p[13+s]),min(v[11+s],v[13+s],v[15+s])))
    for s in (0,1): o.append((a(p[25+s]-p[23+s],p[27+s]-p[25+s]),min(v[23+s],v[25+s],v[27+s])))
    for s in (0,1): o.append((a(t,p[13+s]-p[11+s]),min(v[11+s],v[13+s])))
    for s in (0,1): o.append((a(t,p[25+s]-p[23+s]),min(v[23+s],v[25+s])))
    o.append((a(up,-t),1)); return np.array(o)
dd=lambda a,b:np.abs((a-b+180)%360-180)
def best(A,B):
    w=lambda B:np.where((A[:,1]>.45)&(B[:,1]>.45),dd(A[:,0],B[:,0]),np.nan)
    c=[w(B),w(B[[1,0,3,2,5,4,7,6,8]])]; return min(c,key=lambda x:np.nanmean(x))
if __name__=='__main__':
    D={}
    for s in sorted(os.listdir(X+'m2')):
        if s[0]!='s': continue
        for n in sorted(os.listdir(X+'m2/'+s)):
            R=X+('hj/real/' if s=='s04' else f'nine/{s}/real/')+n
            if not os.path.exists(R): continue
            a,b=det(R),det(X+f'm2/{s}/{n}')
            if a is None or b is None: print(s,n,'not detected:','real' if a is None else '','ours' if b is None else ''); continue
            D[s+' '+n[:-4]]=(a,b)
    noise=[]; M={}
    for k,(a,b) in D.items():
        A,B=ang(*a[1]),ang(*b[1]); M[k]=(A,B); e=best(A,B)
        for q in (a,b):
            if q[2]: noise+=list(best(ang(*q[1]),ang(*q[2])))
        print(f'{k:22s} mean {np.nanmean(e):4.0f}  '+' '.join(f'{n[:9]}:{x:.0f}' for n,x in zip(N,e) if x==x))
    E=np.concatenate([best(*M[k]) for k in M]); W=np.concatenate([best(M[k][0],M[j][1]) for k in M for j in M if j!=k])
    for t,q in (('detector against itself',np.array(noise)),('real against ours, same moment',E),('real against ours, wrong moment',W)): q=q[q==q]; print(f'{t:34s} median {np.median(q):.0f}  75% {np.percentile(q,75):.0f}  n {len(q)}')
    import pickle; pickle.dump({k:(np.array(a[0]),a[1],np.array(b[0]),b[1]) for k,(a,b) in D.items()},open(X+'mp/pairs.pkl','wb'))
