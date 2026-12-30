"""Frames + captions + synthetic sound -> decathlon.mp4.    python film.py <frames folder> [out.mp4]
Every number on screen is read from the motion clips.  Every sound is computed here; there is no recording."""
import sys,os,subprocess,shutil,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
HERE=os.path.dirname(os.path.abspath(__file__)); FR=sys.argv[1]; OUT=sys.argv[2] if len(sys.argv)>2 else HERE+'/decathlon.mp4'; FPS=24; W,H=1920,804; SR=48000; G=9.81; FFMPEG=shutil.which('ffmpeg') or os.path.expanduser('~/AppData/Local/Microsoft/WinGet/Links/ffmpeg.exe')
D=lambda n:np.load(f'{HERE}/assets/clips/{n}.npz',allow_pickle=True); spd=lambda n:float(D(n)['speed'])
def javelin_mark(arc=5.65):
    "the mark is where the point first touches the ground, measured towards the centre of the 8 m arc"
    d=D('javelin'); g=np.array([0,0,-(G-float(d['lift']))])
    for t in np.arange(0,4,.001):
        v=d['vrel']+g*t; p=d['prel']+d['vrel']*t+.5*g*t*t+.98*v/np.linalg.norm(v)
        if p[2]<0: return np.hypot(p[0]-(arc-8),p[1])-8
ring=lambda n,r:np.hypot(*D(n)['land_at'][:2])-r; rel=lambda n:'Release %.1f m/s at %.0f°'%(np.linalg.norm(D(n)['vrel']),np.degrees(np.arctan2(D(n)['vrel'][2],np.hypot(*D(n)['vrel'][:2])))); fl=lambda n:(int(D(n)['land'])-int(D(n)['takeoff']))/60
lj,hj,pv=D('longjump'),D('highjump'),D('polevault')
# shot: (event number, name, line, clip, clip time at film time 0, speed)
S=dict(title=None,start=(1,'100 METRES','Hands behind the line. Feet on the blocks.','start_hero',None,1),sprint=(1,'100 METRES','Top speed %.2f m/s'%spd('sprint_hero'),'sprint_hero',.35,1),finish100=(1,'100 METRES','','sprint_hero',3.,1),
 lj=(2,'LONG JUMP','%.2f m'%lj['mark'],'longjump',.35,1),lj_slow=(2,'LONG JUMP','Take-off %.1f m/s. Flight %.2f s.'%(np.linalg.norm(lj['v1']),fl('longjump')),'longjump',2.02,.3),
 shot=(3,'SHOT PUT','%.2f m'%ring('shot',1.0675),'shot',0.,1),shot_fly=(3,'SHOT PUT',rel('shot'),'shot',1.38,1),
 hj=(4,'HIGH JUMP','%.2f m'%hj['bar'],'highjump',.45,1),hj_slow=(4,'HIGH JUMP','Centre of mass rises to %.2f m'%hj['com'][:,2].max(),'highjump',1.80,.28),
 m400=(5,'400 METRES','Speed %.2f m/s'%spd('m400_hero'),'m400_hero',.8,1),
 hurdles=(6,'110 METRES HURDLES','Bar height 1.067 m. Hurdle spacing 9.14 m.','hurdles_hero',.42,1),hurdles_slow=(6,'110 METRES HURDLES','Average speed %.2f m/s'%spd('hurdles_hero'),'hurdles_hero',1.62,.35),
 discus=(7,'DISCUS THROW','%.2f m'%ring('discus',1.25),'discus',.35,1),discus_fly=(7,'DISCUS THROW',rel('discus'),'discus',2.2,1),
 pv=(8,'POLE VAULT','%.2f m'%pv['bar'],'polevault',.30,1),pv_slow=(8,'POLE VAULT','Centre of mass rises to %.2f m'%pv['com'][:,2].max(),'polevault',2.72,.32),
 jav=(9,'JAVELIN THROW','%.2f m'%javelin_mark(),'javelin',.05,1),jav_fly=(9,'JAVELIN THROW',rel('javelin'),'javelin',1.95,1),
 m1500=(10,'1500 METRES','Speed %.2f m/s'%spd('m1500_hero'),'m1500_hero',.5,1),m1500_fin=(10,'1500 METRES','','m1500_hero',1.4,.6),end=None)
frames={s:sorted(f for f in os.listdir(FR) if f.startswith(s+'_') and f[len(s)+1:-4].isdigit()) for s in S}
PRE='--preview' in sys.argv                              # small film of the shots that are complete now
if PRE: new=max((f for v in frames.values() for f in v),key=lambda f:os.path.getmtime(f'{FR}/{f}')); frames={s:f for s,f in frames.items() if len(f)>40 and new not in f or s in('title','end')}
for s,f in frames.items(): assert f and int(f[-1][len(s)+1:-4])==len(f)-1,'missing frames in '+s
for s,k in dict(lj=80,hj=80,start=65).items(): frames[s]=frames[s][:k]      # cut before the athlete rests without movement, or passes too near the camera
# ------------------------------------------------------------------ captions
F=lambda z,w='Bold':(lambda f:(f.set_variation_by_name(w),f)[1])(ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf',z)); FB,FN,FS,FT=F(54),F(34,'SemiLight'),F(26,'SemiBold'),F(150)
sm=lambda x,a,b:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
def text(d,xy,s,f,a,fill=(255,255,255),anchor='ls'): d.text((xy[0]+2,xy[1]+2),s,font=f,fill=(0,0,0,int(150*a)),anchor=anchor); d.text(xy,s,font=f,fill=(*fill,int(255*a)),anchor=anchor)
def draw(im,s,i,n):
    t=i/FPS; T=n/FPS; L=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(L); dark=0.
    if s=='title': a=sm(t,.7,1.5)*(1-sm(t,T-.5,T)); text(d,(W//2,H//2+20),'DECATHLON',FT,a,anchor='ms'); text(d,(W//2,H//2+80),'TEN EVENTS  ·  ONE ATHLETE',FN,a,(255,205,110),'ms'); dark=max(1-sm(t,0,.8),.30*a)
    elif s=='end':
        a=sm(t,.5,1.2)*(1-sm(t,T-.6,T)); text(d,(W//2,300),'DECATHLON',F(84),a,anchor='ms')
        for k,l in enumerate(['Running and throwing motion: this work uses AthleticsPose Dataset (CC BY-NC-SA 4.0)','by Suzuki et al. (https://arxiv.org/abs/2507.12905). The motion was changed. Non-commercial use only.','Human models: MakeHuman (CC0). Pictures: Blender. Sound: computed.','Jumps and vault: authored poses, flight path solved with Newton\'s laws.']): text(d,(W//2,380+46*k),l,F(27,'Regular'),a,anchor='ms')
        dark=max(.62*a,sm(t,T-.7,T-.05))
    else:
        k,name,line,_,_,v=S[s]; a=sm(t,.15,.5)*(1-sm(t,T-.35,T-.05)); x=70; d.rectangle((x,H-128,x+6,H-52),fill=(255,190,70,int(255*a))); text(d,(x+26,H-88),name,FB,a); text(d,(W-70,H-60),'%d / 10'%k,FN,a,(255,205,110),'rs')
        if line: text(d,(x+28,H-50),line,FN,a)
        if v<1: d.rounded_rectangle((W-356,44,W-52,92),10,fill=(10,18,40,int(190*a))); text(d,(W-70,78),'SLOW MOTION  %.2f×'%v,FS,a,(255,205,110),'rs')
    im=im.convert('RGB')
    if dark: im=Image.blend(im,Image.new('RGB',im.size),dark)
    return Image.alpha_composite(im.convert('RGBA'),L).convert('RGB')
# ------------------------------------------------------------------ sound
rn=np.random.default_rng(3); bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x); N=lambda s:rn.normal(0,1,int(s*SR))
total=sum(map(len,frames.values()))/FPS; A=np.zeros((int((total+1)*SR),2)); n=len(A); tt=np.arange(n)/SR
def add(x,t,g=1.,pan=0.):
    i=int(t*SR); x=x[:max(0,n-i)]
    if i>=0: A[i:i+len(x),0]+=x*g*(1-pan)**.5; A[i:i+len(x),1]+=x*g*(1+pan)**.5
def env(x,at,de): t=np.arange(len(x))/SR; return x*np.minimum(1,t/at)*np.exp(-t/de)
def hit(f,de,noise,lo,hi,dur=.5): t=np.arange(int(dur*SR))/SR; return env(np.sin(2*np.pi*f*t*(1+.6*np.exp(-t/.02))),.001,de)+noise*env(bp(rn.normal(0,1,len(t)),lo,hi),.001,de*.5)
def cheer(t,g,de=1.6): t0=max(0,t-.15); x=N(4.); y=sum(bp(x if k else N(4.),f*.82,f*1.2)*a for k,(f,a) in enumerate(((520,1.),(950,.8),(1700,.45),(2700,.25)))); q=np.arange(len(y))/SR; add(y*np.minimum(1,q/.45)**1.5*np.exp(-np.maximum(0,q-.6)/de),t0,4*g,rn.uniform(-.2,.2))
bed=np.stack([sum(bp(rn.normal(0,1,n),f*.75,f*1.3)*a*(1+.35*np.interp(tt,np.arange(0,total+3,.7),rn.normal(0,1,len(np.arange(0,total+3,.7))))) for f,a in((300,.8),(560,1.),(1050,.6),(2100,.25))) for _ in(0,1)],1); A+=bed*.11
for _ in range(int(total*22)): add(env(bp(N(.05),900,3800),.0006,.008),rn.uniform(0,total),rn.uniform(.04,.16),rn.uniform(-.8,.8))      # hand claps
def first(c): return [a for a in range(1,len(c)) if c[a] and not c[a-1]]
t0=0.; ev=[]
for s,fs in frames.items():
    T=len(fs)/FPS
    if S[s]:
        k,name,line,clip,c0,v=S[s]; d=D(clip); film=(lambda c:1.5+c-.18) if s=='start' else (lambda c:(c-c0)/v); soft=int(d['land']) if 'land' in d.files else 10**9
        def at(c,x,g,pan=0.,tail=0.):                   # c = clip time of the event
            t=film(c)
            if -.02<=t<T-.02: add(x,t0+t,g,pan); ev.append((s,round(t,2)))
        near=.10 if 'fly' in s else .5
        for q in 'LR':
            for a in first(d['con'+q]):
                if a<soft and not(clip=='polevault' and a>int(d['takeoff'])): at(a/60,hit(95 if v==1 else 60,.035 if v==1 else .08,.7,300,2600),near*.42,-.15 if q=='L' else .15)
        if s=='start': add(env(bp(N(1.6),200,7000),.0004,.05)+.25*env(bp(N(1.6),150,1800),.03,.45),t0+1.5-.13,1.1); cheer(t0+1.7,.05)   # gun 0.13 s before the first movement
        if clip=='longjump': at(soft/60,env(bp(N(.9),700,6500),.004,.16)+hit(70,.07,.3,200,900,.9),.55); cheer(t0+film(soft/60),.10*(v==1))
        if clip in('highjump','polevault'): at(soft/60,hit(52,.12,.35,80,500,.8),.9); cheer(t0+film(soft/60-.35),.12*(v==1))
        if clip=='polevault': at(int(d['takeoff'])/60-.05,hit(180,.05,.8,500,3000),.5)
        if clip in('shot','discus','javelin'):
            r=int(d['rel'])/60; 
            if 'fly' in s: at(r+float(d['T'])-(.12 if clip=='javelin' else 0),dict(shot=hit(48,.10,.5,80,700),discus=hit(75,.06,.7,150,1500),javelin=hit(110,.05,.9,300,2500))[clip],1.0); cheer(t0+film(r+float(d['T'])),.12)
            else: at(r-.05,env(bp(N(.35),350,2200),.05,.07),.22)
        if s in('finish100','m1500_fin','m400','hurdles'): cheer(t0+.4,.09,2.5)
    else: cheer(t0+1.,.07,2.)
    t0+=T
A*=(np.minimum(1,tt/.8)*np.clip((total-tt)/1.2,0,1))[:,None]; A=np.tanh(A/np.percentile(np.abs(A),99.9)*1.1)*.8; wav=FR+'/sound.wav'; wavfile.write(wav,SR,(A*32767).astype(np.int16))
if '--sound' in sys.argv: sys.exit()
# ------------------------------------------------------------------ film
p=subprocess.Popen([FFMPEG,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',wav,'-c:v','libx264',*(['-vf','scale=1280:-2','-crf','23','-preset','veryfast'] if PRE else ['-crf','17','-preset','medium']),'-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','-metadata','title=Decathlon','-metadata','comment=Motion: AthleticsPose Dataset (CC BY-NC-SA 4.0), Suzuki et al., arXiv 2507.12905. Non-commercial. Human models: MakeHuman (CC0).',OUT],stdin=subprocess.PIPE)
pool=ThreadPoolExecutor(4)
for s,fs in frames.items():
    for k in range(0,len(fs),24):                       # 24 frames at a time on 4 threads
        for b in pool.map(lambda i:draw(Image.open(f'{FR}/{fs[i]}'),s,i,len(fs)).resize((W,H)).tobytes(),range(k,min(k+24,len(fs)))): p.stdin.write(b)
p.stdin.close(); assert p.wait()==0; print('%s  %.1f s, %d frames, %.0f MB, %d timed sounds'%(OUT,total,sum(map(len,frames.values())),os.path.getsize(OUT)/1e6,len(ev))); [print(s,v[2]) for s,v in S.items() if v]
