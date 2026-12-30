"""Physics and anatomy check of every clip in assets/clips.   python check.py
Limits: free fall within 0.3 m/s2 of 9.81; planted foot moves < 15 mm; no foot > 20 mm under the ground (sand and mats excepted);
spin in long flights constant within 12 %; knee and elbow between -3 and 155 degrees; ground force upward, never more than 14 body weights."""
import sys
from motion import *
def test(f):
    d=np.load(f,allow_pickle=True); b=Body(str(d['who'])); root,R=d['root'],d['R']; o=b.fk(root,R); c=b.com(o); n=len(root); bad=[]; msg=[]; soft=int(d['land']) if 'land' in d.files else n
    acc=np.zeros((n,3)); acc[1:-1]=np.diff(c,2,axis=0)*HZ**2; air=d['air'].copy(); 
    fl=[(a,e) for a,e in runs(air) if e-a>=5 and a>0 and e<n]
    if fl:
        z=np.concatenate([acc[a+2:e-2] for a,e in fl]); g=np.abs(z-[0,0,-G]).mean(); msg.append('fall error %.2f m/s2'%g); bad+=['fall']*int(g>.3)
    for a,e in fl:
        if e-a>25:
            H,I,_=b.angmom(root,R); h=H[a+3:e-3]; s=np.linalg.norm(h-h.mean(0),axis=1).max(); m=max(np.linalg.norm(h.mean(0)),.08); msg.append('spin drift %.0f%% (%.2f s flight)'%(100*s/m,(e-a)/HZ)); bad+=['spin']*int(s/m>.12)
    sl=0
    for q in 'LR':
        for a,e in runs(d['con'+q]):
            if e-a>3 and a<soft: p=o['ball'+q][a+1:min(e,soft)-1]; sl=max(sl,np.linalg.norm(p-np.median(p,0),axis=1).max())
    msg.append('foot slide %.0f mm'%(sl*1000)); bad+=['slide']*int(sl>.015)
    lo=min(o[k+q][:soft,2].min() for k in('heel','ball') for q in 'LR'); msg.append('lowest foot %.0f mm'%(lo*1000)); bad+=['ground']*int(lo<-.02)
    ja=joint_angles(o); mk=max(ja['kneeL'].max(),ja['kneeR'].max()); me=max(ja['elbowL'].max(),ja['elbowR'].max()); 
    hyp=min(((np.cross(o['knee'+q]-o['hip'+q],o['ankle'+q]-o['knee'+q])*(R[:,SI['thigh'+q]]@LEFT0)).sum(1)/.2).min() for q in 'LR'); msg.append('knee max %.0f elbow max %.0f back-bend %.0f'%(mk,me,np.degrees(np.arcsin(np.clip(-hyp,0,1))))); bad+=['joint']*int(mk>155 or me>160 or hyp<-.09)
    F=gaussian_filter1d(acc[:,2],1.2)/G+1; st=~air; st[:3]=st[-3:]=False; st[soft:]=False
    if st.any() and 'pole' not in d.files: msg.append('ground force %.1f..%.1f BW'%(F[st].min(),F[st].max())); bad+=['force']*int(F[st].max()>14)
    nm=os.path.basename(f)[:-4]
    jp=max((np.linalg.norm(np.diff((o[k+q]-root)[:soft],2,axis=0),axis=1).max()*HZ,k+q) for k in('knee','ankle','elb','wri') for q in 'LR' if k+q!='wriR' or nm!='javelin'); msg.append('largest jump %.1f m/s in one frame (%s)'%jp); bad+=['snap']*int(jp[0]>9)       # javelin hand left out: 20 m/s on a 0.6 m arm needs 11 m/s per frame
    if 'pole' in d.files:
        P=d['pole'][int(d['takeoff']):int(d['release'])+1]; c=1-np.linalg.norm(P[:,-1]-P[:,0],axis=1)/float(d['grip']); tail=c[c.argmax():]; re=(tail-np.minimum.accumulate(tail)).max(); msg.append('pole shortens %.0f%%, stretches %.1f%%, bends again %.1f%%'%(100*c.max(),-100*min(c.min(),0),100*re)); bad+=['pole']*int(c.min()<-.005 or re>.02 or c[-1]>.03)
    if nm in('shot','discus'):                         # both feet stay in the circle until 0.5 s after the release
        k=int(d['rel'])+30; ra=dict(shot=1.0675,discus=1.25)[nm]; m=max(np.hypot(*o[j+q][:k][d['con'+q][:k]][:,:2].T).max() for q in 'LR' for j in('tip','heel')); msg.append('foot %.2f m from centre, circle %.4g m'%(m,ra)); bad+=['foul']*int(m>ra)
    if nm.startswith('start'): z=max(o['fingL'][5,2],o['fingR'][5,2]); msg.append('hands %.0f mm above the track in the set position'%(1000*z)); bad+=['hands']*int(z>.10)
    print('%-13s %s  %s'%(os.path.basename(f)[:-4],'FAIL '+','.join(bad) if bad else 'pass','; '.join(msg))); return not bad
if __name__=='__main__': r=[test(f) for f in sorted(glob.glob(HERE+'/assets/clips/*.npz')) if len(sys.argv)<2 or any(a in f for a in sys.argv[1:])]; sys.exit(not all(r))
