"""Soundtrack of THE LAST CHANCE, made only with numbers (no samples, no paid service). python sound_film.py out.wav
Tempo 120: one bar = 2 seconds, so the music turns exactly on the whole-second cuts."""
import numpy as np, sys, wave
R=48000; SEC=dict(s00=10,s01=13,s02=12,s03=11,s04=13,s05=12,s06=12,s07=13,s08=16,s09=11,s10=24,s11=5); T0={}; a=0
for k,v in SEC.items(): T0[k]=a; a+=v
END=a+3; N=int(END*R); rng=np.random.default_rng(7); t=np.arange(N)/R; mix=np.zeros((N,2)); sm=lambda x,a,b:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
def band(x,lo,hi,soft=.35):
    n=len(x); f=np.fft.rfftfreq(n,1/R)+1e-6; H=1/(1+(lo/f)**(2/soft*1.4))/(1+(f/hi)**(2/soft*1.4)); return np.fft.irfft(np.fft.rfft(x)*H,n)
def put(x,at,g=1.,pan=0.):
    i=int(at*R); 
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; mix[i:i+len(x),0]+=x*g*np.cos((pan+1)*np.pi/4); mix[i:i+len(x),1]+=x*g*np.sin((pan+1)*np.pi/4)
def env(points): p=np.array(points,float); return np.interp(t,p[:,0],p[:,1])
nz=lambda s:rng.standard_normal(int(s*R))
# ---- crowd: a bed that breathes, and roars at the great moments
bed=np.stack([band(rng.standard_normal(N),180,1500)+.5*band(rng.standard_normal(N),600,2800) for _ in (0,1)],1); wob=1+.25*band(rng.standard_normal(N),.05,1.2)/.004*0
q=T0; lev=env([(0,.05),(3.2,.10),(4,.05),(9.5,.03),(10,.02),(12.8,.02),(13,.05),(13.3,.22),(19,.30),(20.2,.55),(22.5,.40),(23,.04),(25,.05),(28,.16),(30.6,.18),(31.6,.42),(33.4,.55),(35,.12),(35.2,.02),(38,.03),(40,.16),(41.2,.05),(46,.04),(46.2,.015),(49,.015),(51,.05),(53.1,.06),(54.6,.40),(57,.50),(59,.22),(63,.30),(67,.34),(69,.24),(71,.16),(76,.24),(77.2,.12),(79,.05),(83,.03),(84.2,.07),(87,.02),(90,.05),(91,.30),(92,.34),(94,.42),(96,.05),(96.3,.012),(100,.02),(101.5,.10),(103,.03),(104,.06),(106.4,.12),(109,.55),(111.6,.42),(112,.04),(114,.03),(117,.24),(120,.40),(121,.55),(123,.20),(127,.18),(133,.30),(134.5,.55),(138,.50),(142,.36),(146,.46),(149,.42),(152,.25),(155,0)])
mix+=bed/np.abs(bed).std()*lev[:,None]*.20
def roar(at,g=1.,L=3.2):
    n=int(L*R); u=np.arange(n)/R; x=np.zeros(n)
    for _ in range(46):
        f=rng.uniform(190,520)*(1+.12*np.sin(2*np.pi*rng.uniform(.3,1.1)*u+rng.uniform(0,6))); ph=np.cumsum(f)/R*2*np.pi; v=sum(np.sin(ph*k)/k**1.1*np.exp(-((f*k-rng.uniform(700,1200))/900)**2) for k in range(1,7)); d=rng.uniform(0,.5); x+=v*sm(u,d,d+.35)*np.exp(-np.maximum(0,u-d-.5)/rng.uniform(.5,1.4))
    put(x/np.abs(x).max(),at,.16*g,-.3); put(np.roll(x,900)/np.abs(x).max(),at,.16*g,.3)
for s_,g_ in ((13.1,.5),(20,1),(31.5,.9),(33.2,.8),(40,.5),(54.6,1),(91.2,.7),(94,.6),(109,1.1),(120.8,1),(134.3,1.2),(145,.8),(148,.7)): roar(s_,g_)
# ---- rain and breath
rn=np.stack([band(rng.standard_normal(N),900,9000) for _ in (0,1)],1); mix+=rn/rn.std()*(env([(0,.0),(.4,.05),(9.6,.05),(10,0),(155,0)]))[:,None]
def breath(at,g=.05,L=.55): u=np.arange(int(L*R))/R; put(band(nz(L)[:len(u)],500,2600)*np.sin(np.pi*u/L)**1.5,at,g*2.2)
for s_ in (10.4,11.6,12.4,23.3,24.4,35.4,36.7,46.4,47.7,59+4.2,63.9,64.6,65.3,67.9,68.6,69.2,69.8,70.3,79.4,80.4,81.4,85.2,86.2,94.1,97,98.6,112.4,113.4,123.4,124,124.7,125.4,126.2,138.6,139.4,140.2,141,142.4,143.4): breath(s_)
# ---- feet, impacts
def thud(at,f=70,g=.4,L=.35,click=.3,pan=0): u=np.arange(int(L*R))/R; put(np.sin(2*np.pi*(f*u+f*.5*.05*(1-np.exp(-u/.05))))*np.exp(-u/(L*.22))+click*band(nz(L)[:len(u)],700,5000)*np.exp(-u/.012),at,g,pan)
def steps(a,b,rate,g=.10,r1=None):
    s_=a; i=0
    while s_<b: r=rate+((r1 or rate)-rate)*(s_-a)/(b-a); thud(s_,rng.uniform(75,95),g*rng.uniform(.8,1.1),.12,.55,.12*(-1)**i); s_+=1/r; i+=1
FEET={'s00': [0.2, 0.45, 0.71, 0.97, 1.23, 1.48, 1.74, 1.99, 2.24, 2.5, 2.77, 3.02, 3.28, 3.53, 3.78], 's01': [3.48, 3.71, 4.0, 4.21, 4.41, 4.61, 4.81, 5.17, 5.4, 5.62, 5.84, 6.07, 6.28, 6.51, 6.74, 6.95, 7.17, 7.4, 7.62, 7.84, 8.07, 8.28, 8.51, 8.74, 8.95, 9.17, 9.4, 9.62, 9.85, 10.07, 10.32, 10.57, 10.84, 11.13, 11.44, 11.7, 12.07, 12.46, 12.87], 's02': [2.16, 2.38, 2.61, 2.83, 3.07, 3.29, 3.53, 3.74, 3.98, 4.2, 4.43, 4.66, 4.88, 5.32], 's04': [3.11, 3.4, 3.69, 3.98, 4.48], 's05': [0.19, 0.45, 0.7, 0.95, 1.2, 1.45, 1.71, 1.96, 2.22, 2.47, 2.73, 2.98, 3.23, 3.48, 3.73, 4.21, 4.49, 4.78, 5.06, 5.34, 5.62, 5.9, 6.18, 6.46, 6.74, 7.02, 7.31, 7.58, 7.86, 8.23, 8.52, 8.83, 9.16, 9.38, 9.77], 's06': [0.06, 0.28, 0.79, 0.94, 1.2, 1.43, 1.95, 2.07, 2.33, 2.57, 3.08, 3.22, 3.49, 3.71, 4.24, 4.36, 4.62, 4.86, 5.07, 5.23, 5.57, 5.86, 6.49, 6.71, 6.95, 7.2, 7.47, 7.78], 's08': [7.11, 7.35, 7.6, 7.85, 8.09, 8.37], 's09': [2.27, 2.67, 2.98, 3.4, 3.88, 4.77], 's10': [0.22, 0.52, 0.81, 1.1, 1.4, 1.69, 1.98, 2.28, 2.57, 2.86, 3.16, 3.45, 3.75, 4.22, 4.51, 4.8, 5.09, 5.38, 5.67, 5.96, 6.25, 6.54, 6.83, 7.12, 7.41, 7.71, 8.0, 8.29, 8.58, 8.87, 9.16, 9.45, 9.74, 10.03, 10.32, 10.61, 10.9, 11.22, 11.5, 11.78, 12.07, 12.36, 12.65, 12.96, 13.28, 13.62, 13.99, 14.35, 14.7, 15.41]}      # measured from the animation: when each foot of the hero touches the ground
[thud(T0[k]+q,rng.uniform(75,95),{'s00':.10,'s04':.13,'s10':.12,'s06':.14}.get(k,.15)*rng.uniform(.85,1.1),.12,.55,.12*(-1)**j) for k,v in FEET.items() for j,q in enumerate(v)]
u=np.arange(int(.5*R))/R; put(band(nz(.5)[:len(u)],200,7000)*np.exp(-u/.035),13.1,1.3); put(band(nz(1.6),200,2500)*np.exp(-np.arange(int(1.6*R))/R/.35),13.12,.25)   # start gun
thud(28.38,60,.5); put(band(nz(.9),500,6000)*np.exp(-np.arange(int(.9*R))/R/.18),30.77,.7); thud(30.77,48,.5)                                                                   # sand
thud(42.3,38,.9,.7); thud(41.0,60,.5)                                                                                                                                     # shot lands
def ring_(at,f,g,L=1.6,parts=(1,2.76,5.4,8.9)): u=np.arange(int(L*R))/R; put(sum(np.sin(2*np.pi*f*p*u)*np.exp(-u*(3+2.2*p))/p for p in parts),at,g)
ring_(52.95,310,.10); thud(54.11,42,.6,.6,.1); thud(77.31,90,.8,.4,1.); ring_(77.31,420,.22,.9); thud(77.50,70,.5); ring_(100.0,260,.25); thud(101.4,40,.7,.6,.1); ring_(101.6,240,.22); thud(104.5,80,.6,.3,.8); thud(109.05,40,.7,.6,.1); thud(69.33,50,.4); thud(139.05,45,.5,.5,.1); thud(120.1,75,.25)
def whoosh(at,L,g,lo=300,hi=1800): n=int(L*R); u=np.arange(n)/n; put(band(nz(L)[:n],lo,hi)*np.sin(np.pi*u)**2,at,g)
whoosh(39.76,.5,.7); whoosh(51,1.8,.25); whoosh(88.4,.7,.5); whoosh(89.2,.7,.6); whoosh(89.85,.8,.9); whoosh(106.5,2.2,.3); whoosh(115.9,.6,.9); whoosh(117,3,.35,600,3000); whoosh(28.5,2.2,.25)
# ---- score
hz=lambda m:440*2**((m-69)/12); music=np.zeros((N,2))
def add(x,at,g,pan=0):
    i=int(at*R); x=x[:max(0,N-i)]; music[i:i+len(x),0]+=x*g*np.cos((pan+1)*np.pi/4); music[i:i+len(x),1]+=x*g*np.sin((pan+1)*np.pi/4)
def piano(m,at,g=.12,L=3.): u=np.arange(int(L*R))/R; f=hz(m); add(sum(np.sin(2*np.pi*f*k*np.sqrt(1+.0004*k*k)*u)*np.exp(-u*(.9+.55*k+f/900))/k**1.25 for k in range(1,9))*np.minimum(1,u/.004),at,g,(m-64)/40)
def strings(ms,at,L,g=.05,bright=1400):
    n=int((L+1.2)*R); u=np.arange(n)/R; x=np.zeros(n)
    for m in ms:
        for dt in (-.07,.0,.08): f=hz(m+dt*.9)*(1+.0022*np.sin(2*np.pi*5.1*u+m)); p=(np.cumsum(f)/R+rng.random())%1; x+=2*p-1
    x=band(x,60,bright,.6)*sm(u,0,min(.7,L*.4))*(1-sm(u,L,L+1.1)); add(x,at,g,-.25); add(np.roll(x,700),at,g,.25)
def bass(m,at,g=.16,L=.24): u=np.arange(int(L*R))/R; f=hz(m); add((np.sin(2*np.pi*f*u)+.5*np.sin(4*np.pi*f*u)+.25*np.sin(6*np.pi*f*u))*np.exp(-u/.11)*np.minimum(1,u/.004),at,g)
def drum(at,g=.4,f=58): u=np.arange(int(.7*R))/R; add((np.sin(2*np.pi*(f*u+3.2*(1-np.exp(-u/.03))))*np.exp(-u/.17)+.10*nz(.7)[:len(u)]*np.exp(-u/.02)),at,g)
Dm,Bb,F_,C_,Gm,A_,D_,G_,Bm=[(50,57,62,65),(46,58,62,65),(53,57,60,65),(48,55,60,64),(43,58,62,67),(45,57,61,64),(50,57,62,66),(43,59,62,67),(47,59,62,66)]
#          start end  energy chords (one per bar)
PLAN=[(0,10,0,[Dm,Bb,Gm,A_,Dm]),(10,13,.1,[Dm,Dm]),(13,23,.9,[Dm,Bb,F_,C_,Dm]),(23,25,.1,[Bb]),(25,35,.75,[Dm,Bb,F_,C_,F_]),(35,38,.1,[Gm,Gm]),(38,41,.5,[Dm,A_]),(41,46,0,[Gm,Dm,A_]),(46,49,.1,[Dm,Dm]),(49,54,.45,[Bb,C_,Dm]),(54,59,.8,[Bb,F_,C_]),(59,67,.95,[Dm,Bb,Gm,A_]),(67,71,.05,[Dm,Bb]),(71,77,.9,[Dm,Gm,A_]),(77,83,0,[Gm,Dm,A_]),(83,87,.05,[Gm,Dm]),(87,92,.5,[Bb,C_,Dm]),(92,96,.1,[Bb,F_]),(96,100,0,[Dm,Gm]),(100,103,.05,[A_,A_]),(103,109,.7,[Bb,C_,Dm]),(109,112,1,[F_,C_]),(112,114,.1,[Dm]),(114,123,.95,[Dm,Bb,F_,C_,F_]),(123,127,.6,[Gm,A_]),(127,134,.95,[Bm,G_,D_,A_]),(134,138,1,[D_,G_]),(138,142,.15,[Bm,G_]),(142,147,.35,[D_,G_,A_]),(147,155,.3,[G_,D_,D_,D_])]
for a,b,e,ch in PLAN:
    n=len(ch); L=(b-a)/n
    for i,c in enumerate(ch):
        s_=a+i*2 if n*2>=b-a else a+i*L; 
        if s_>=b: break
        L_=min(2,b-s_); strings(c[1:],s_,L_,.012+.020*e,900+1500*e); strings([c[0]-12+12*(c[0]<46)],s_,L_,.020+.014*e,420)
        if e<.4:
            for j,m in enumerate((c[1],c[2],c[3],c[2]+12) if e<.08 else (c[3],)): 
                if j*.5<L_: piano(m+12 if e<.08 else m,s_+j*.5,.085 if e<.08 else .06)
        else:
            for j in range(int(L_*4)): bass(c[0]-12 if c[0]>=46 else c[0],s_+j*.25,.10+.10*e,.22)
            for j in range(int(L_*4)): piano((c[1],c[3],c[2],c[3]+0,c[1]+12,c[3],c[2],c[3])[j%8]+12,s_+j*.25,.030+.022*e,1.1)
            for j,g_ in ((0,1),(.75,.5),(1,.8),(1.5,.45),(1.75,.55)):
                if j<L_: drum(s_+j,.30*e*g_,58 if j in(0,1) else 74)
for at,ms in ((134,(62,66,69,74)),(135,(74,)),(135.5,(76,)),(136,(78,)),(137,(76,)),(142,(66,69)),(143,(69,)),(144,(74,)),(145,(76,)),(146,(73,)),(147,(74,78)),(149,(81,)),(151,(74,66,62)),(4,(74,)),(5,(72,)),(6,(69,)),(7,(70,)),(8,(65,)),(9,(64,))):
    for m in ms: piano(m,at,.13,4)
n=int(2.4*R); ir=rng.standard_normal((n,2))*np.exp(-np.arange(n)/R/.55)[:,None]; m2=2**int(np.ceil(np.log2(N+n)))
rev=lambda x:np.stack([band(np.fft.irfft(np.fft.rfft(x[:,c],m2)*np.fft.rfft(ir[:,c],m2),m2)[:N],180,5200) for c in (0,1)],1)
w=rev(music); w*=music.std()/w.std(); w2=rev(mix); w2*=mix.std()/w2.std(); out=mix+.25*w2+(music+.45*w)*.95; out*=(sm(t,0,.3)*(1-sm(t,END-2.5,END)))[:,None]; out=np.tanh(out/np.percentile(np.abs(out),99.7)*.8)*.92
with wave.open(sys.argv[1],'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(R); f.writeframes((out*32767).astype('<i2').tobytes())
print('seconds',END,'peak',round(float(np.abs(out).max()),3),'rms by 10 s',[round(float(out[i*10*R:(i+1)*10*R].std()),3) for i in range(int(END//10))])
