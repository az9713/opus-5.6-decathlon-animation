// THE LAST CHANCE - 100 m scene. A complete path tracer in one file: no libraries, no 3D software, no AI video.
// One source, two builds:
//   ordinary processor:  g++ -O3 -march=native -ffast-math -fopenmp -Wno-narrowing sprint.cpp -o sprint
//   NVIDIA GPU:          nvcc -O3 -arch=sm_75 -x cu -std=c++17 --use_fast_math -Xcompiler "-O3 -march=native -ffast-math -fopenmp -Wno-narrowing" sprint.cpp -o sprint
// Run:   ./sprint OUT_DIR FIRST_FRAME LAST_FRAME WIDTH HEIGHT SAMPLES
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <string>
#include <algorithm>
#include <chrono>
#include <omp.h>
using std::vector;
#ifdef __CUDACC__
#define HD __host__ __device__
#else
#define HD
static inline float min(float a,float b){return a<b?a:b;} static inline float max(float a,float b){return a>b?a:b;}
#endif
HD static inline int imin(int a,int b){return a<b?a:b;} HD static inline int imax(int a,int b){return a>b?a:b;}
typedef float F; const F PI=3.14159265f, INF=1e9f;
// ------------------------------------------------------------------ 1. small maths kit
struct V{F x,y,z; HD V(F a=0):x(a),y(a),z(a){} HD V(F a,F b,F c):x(a),y(b),z(c){}};
HD static inline V operator+(V a,V b){return V(a.x+b.x,a.y+b.y,a.z+b.z);} HD static inline V operator-(V a,V b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}
HD static inline V operator*(V a,V b){return V(a.x*b.x,a.y*b.y,a.z*b.z);} HD static inline V operator*(V a,F s){return V(a.x*s,a.y*s,a.z*s);} HD static inline V operator*(F s,V a){return a*s;}
HD static inline V operator/(V a,V b){return V(a.x/b.x,a.y/b.y,a.z/b.z);} HD static inline V operator-(V a){return V(-a.x,-a.y,-a.z);} HD static inline V& operator+=(V&a,V b){a=a+b;return a;}
HD static inline F dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} HD static inline F len(V a){return sqrtf(dot(a,a));} HD static inline V norm(V a){return a*(1/len(a));}
HD static inline V cross(V a,V b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
HD static inline F cl(F x,F a=0,F b=1){return x<a?a:x>b?b:x;} HD static inline F mix(F a,F b,F t){return a+(b-a)*t;} HD static inline V mix(V a,V b,F t){return a+(b-a)*t;}
HD static inline F sm(F t,F a,F b){F u=cl((t-a)/(b-a));return u*u*(3-2*u);} HD static inline F rad(F d){return d*PI/180;}
HD static inline uint32_t hs(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
HD static inline F h2(int a,int b,int c=0){return (hs(a*73856093u^hs(b*19349663u^hs(c+77))) >>8)*(1.f/16777216);}
HD static F noise(F x,F y){int i=floorf(x),j=floorf(y);F u=x-i,v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);return mix(mix(h2(i,j),h2(i+1,j),u),mix(h2(i,j+1),h2(i+1,j+1),u),v);}
struct Rng{uint32_t s; HD F f(){s=s*747796405u+2891336453u;uint32_t w=((s>>((s>>28)+4))^s)*277803737u;w=(w>>22)^w;return (w>>8)*(1.f/16777216);}};
// ------------------------------------------------------------------ 2. bodies as smooth distance fields
enum{SKIN,KIT,HAIR,EYE,BROW,LIP,MOUTH,SHOE,SOLE,TAPE};
HD static inline F smin(F a,F b,F k){F h=max(k-fabsf(a-b),0.f)/k;return min(a,b)-h*h*k*.25f;}
struct Cone{V a,ba;F r1,r2,l2,rr,a2,il2; HD void set(V A,V B,F R1,F R2){a=A;ba=B-A;r1=R1;r2=R2;l2=dot(ba,ba);rr=r1-r2;a2=l2-rr*rr;il2=1/l2;}
  HD inline F d(V p)const{V pa=p-a;F y=dot(pa,ba),z=y-l2;V q=pa*l2-ba*y;F x2=dot(q,q),y2=y*y*l2,z2=z*z*l2,k=(rr>0?1:-1)*rr*rr*x2;
    if((z>0?1:-1)*a2*z2>k)return sqrtf(x2+z2)*il2-r2; if((y>0?1:-1)*a2*y2<k)return sqrtf(x2+y2)*il2-r1; return (sqrtf(x2*a2*il2)+y*rr)*il2-r1;}};
struct Ell{V c,r; HD inline F d(V p)const{V q=p-c;V a=q/r,b=a/r;F k0=len(a);return k0*(k0-1)/max(len(b),1e-6f);}};
struct Look{V skin,kit,trim,hair;bool hero;F bulk;};
struct Limb{Cone c[6];Cone so,foot,sole;V bc;F br;int n;};
struct Man{
  V P,up,siP,siC,hc,hf,hu,hs; Limb leg[2],arm[2]; Cone neck,trap[2],yoke; Ell tor[7]; V tc; F blink,open; Look L; V lo,hi; V kneeL,shinL;
  // the head, in its own space: x forward, y left, z up
  HD F head(V p,int*m)const{
    F ay=fabsf(p.y); V q(p.x,ay,p.z);
    F d=Ell{V(-.010,0,.030),V(.100,.079,.098)}.d(p);
    d=smin(d,Ell{V(.022,0,-.036),V(.074,.060,.082)}.d(p),.035f);
    d=smin(d,len(p-V(.066,0,-.097-.012f*open))-.021f,.032f);                       // chin
    d=smin(d,len(q-V(.050,.040,-.024))-.026f,.03f);                                  // cheekbone
    Cone brow; brow.set(V(.086,.008,.026),V(.070,.046,.027),.0125,.010);
    d=smin(d,brow.d(q),.016f);
    if(!m){F far=min(d,Ell{V(-.012,0,.040),V(.108,.089,.103)}.d(p)-.004f); if(far>.045f)return far-.022f;}
    F sock=len(q-V(.098,.031,.004))-.017f; d=-smin(-d,sock,.014f);                    // eye socket
    Cone n1; n1.set(V(.090,0,.016),V(.1115,0,-.026),.0075,.0118);
    d=smin(d,n1.d(p),.012f); d=smin(d,len(q-V(.0985,.0115,-.029))-.0082f,.007f);
    Cone jw; jw.set(V(.0,.058,-.052),V(.056,.022,-.098),.014,.016);
    d=smin(d,jw.d(q),.026f);
    F ear=Ell{V(-.006,.082,-.004),V(.017,.0085,.029)}.d(q); d=smin(d,ear,.007f); d=max(d,-(len(q-V(.0,.0925,-.002))-.0085f));
    // mouth
    F w=.024f; F hol=Ell{V(.094,0,-.063-.006f*open),V(.022,w,.0022f+.0125f*open)}.d(p); int id=SKIN;
    Cone lu,lo2; lu.set(V(.0875,0,-.0585+.002f*open),V(.080,.021,-.0625),.0058,.0028); lo2.set(V(.0865,0,-.0675-.017f*open),V(.079,.020,-.0645-.006f*open),.0066,.0028);
    F lip=min(lu.d(q),lo2.d(q)); if(m&&lip<d+.0002f)id=LIP; d=smin(d,lip,.006f); if(-hol>d){d=-hol;if(m)id=MOUTH;}
    if(open>.3f){F t=Ell{V(.077,0,-.0585),V(.012,.018,.0055)}.d(p);if(t<d){d=t;id=EYE+100;}}
    // eyes and lids
    V e(.0775,.0315,.0035); F ed=len(q-e)-.0135f; if(ed<d){d=ed;id=EYE;}
    F lid=max(len(q-e)-.0150f,-(p.z-(.0035f+mix(.0040f,-.012f,blink))+(q.y-.0315f)*.22f)); if(lid<d){d=lid;id=SKIN;}
    F lid2=max(len(q-e)-.0147f,p.z+.0035f); if(lid2<d){d=lid2;id=SKIN;}
    Cone bw; F fr=L.hero?.0018f:0; bw.set(V(.0985,.0125,.0245-fr),V(.0805,.049,.032),.0042,.0022); F bd=bw.d(q); if(bd<d){d=bd;id=BROW;}
    // hair
    F cut=(p.x-.080f)*.70f-(p.z-.070f)*.714f; F hd;
    if(L.hero){ F a=atan2f(p.y,p.z+.05f); F s=noise(a*17+p.x*8,p.x*22+3); F s2=noise(a*46,p.x*16+9);
      hd=Ell{V(-.012,0,.040),V(.108,.089,.103)}.d(p)-.013f*s*s-.0035f*s2; cut+=.020f*(noise(p.y*95,2.5f)-.55f); hd=-smin(-hd,-cut,.008f)*.62f; }
    else hd=max(Ell{V(-.012,0,.034),V(.103,.0835,.099)}.d(p)-.001f*noise(p.y*400,p.x*400),cut)*.85f;
    if(hd<d){d=hd;id=HAIR;}
    if(m)*m=id; return d;}
  HD inline V hl(V p)const{V q=p-hc;return V(dot(q,hf),dot(q,hs),dot(q,hu));}
  HD inline V bl(V p)const{V q=p-P;F z=dot(q,up);V s=norm(mix(siP,siC,sm(z,.02f,.42f)));return V(dot(q,cross(s,up)),dot(q,s),z);} // the trunk twists between hips and shoulders
  HD F map(V p,int*m)const{
    F sk=INF,kt=INF,ot=INF; int om=SHOE; F b;
    b=len(p-tc)-.40f; if(b>.12f) sk=b; else { V q=bl(p); q.y=q.y;
      F t=tor[0].d(q); for(int i=1;i<3;i++)t=smin(t,tor[i].d(q),.07f); V qa(q.x,fabsf(q.y),q.z); t=smin(t,tor[3].d(qa),.03f); t=smin(t,tor[4].d(qa),.04f); t=smin(t,yoke.d(qa),.05f);
      F wr=t>.03f?0:.0016f*sinf(q.z*85+q.y*30+4*sinf(q.y*22))*sm(q.z,.32f,.05f); kt=t-.004f+wr; 
      F tr=min(trap[0].d(qa),INF); sk=smin(neck.d(p),tr,.04f); sk=smin(sk,t+.006f,.03f);
      // neckline and armholes of the vest
      F nl=len(V(q.x*.8f-.05f,q.y,q.z-.535f))-.095f; kt=max(kt,-nl); F ah=len(V(q.x*.75f,fabsf(q.y)-.235f,q.z-.44f))-.085f; kt=max(kt,-ah); }
    for(int i=0;i<2;i++){const Limb&l=leg[i]; b=len(p-l.bc)-l.br; if(b>.1f){sk=min(sk,b);continue;}
      F d=l.c[0].d(p); for(int j=1;j<l.n;j++)d=smin(d,l.c[j].d(p),.028f); sk=smin(sk,d,.02f); kt=smin(kt,l.so.d(p),.035f);
      F f=smin(l.foot.d(p),l.sole.d(p),.012f); if(f<ot){ot=f;om=l.sole.d(p)<l.foot.d(p)-.004f?SOLE:SHOE;} }
    for(int i=0;i<2;i++){const Limb&l=arm[i]; b=len(p-l.bc)-l.br; if(b>.1f){sk=min(sk,b);continue;}
      F d=l.c[0].d(p); for(int j=1;j<l.n;j++)d=smin(d,l.c[j].d(p),.018f); sk=smin(sk,d,.018f);}
    b=len(p-hc)-.155f; int hm=SKIN; if(b>.06f)sk=min(sk,b); else {F h=head(hl(p),m?&hm:0); if(hm==SKIN||!m)sk=smin(sk,h,.012f); else {if(h<sk&&h<kt){if(m)*m=hm;return h;}}}
    F d=min(sk,min(kt,ot)); if(m)*m=d==ot?om:d==kt?KIT:SKIN; return d;}
};
// 18 joints from the Blender skeleton: hips, neck base, head forward, head up, then hip-knee-ankle-ball and shoulder-elbow-wrist for left and right
struct Pose{V j[18];F open,blink;};
static Pose pmix(const Pose&a,const Pose&b,F u){Pose r;for(int i=0;i<18;i++)r.j[i]=mix(a.j[i],b.j[i],u);r.open=mix(a.open,b.open,u);r.blink=mix(a.blink,b.blink,u);return r;}
static V perp(V v,V ax,V def){V q=v-ax*dot(v,ax);F l=len(q);if(l<.012f){q=q+(def-ax*dot(def,ax))*(.012f-l)*4;l=len(q);}return l>1e-6f?q*(1/l):def;}
static void build(Man&m,const Pose&d,const Look*L){ const V*J=d.j; F B=L->bulk; V P=J[0]; m.L=*L; m.P=P; m.up=norm(J[1]-P); m.siP=norm(J[4]-J[8]); m.siC=norm(J[12]-J[15]); m.hu=norm(J[3]); m.hf=norm(J[2]-m.hu*dot(J[2],m.hu)); m.hs=cross(m.hu,m.hf); m.blink=d.blink; m.open=d.open; V fwP=cross(m.siP,m.up);
  m.tor[0]=Ell{V(.0,0,.345),V(.112*B,.165*B,.185)}; m.tor[1]=Ell{V(.004,0,.13),V(.088*B,.124*B,.17)}; m.tor[2]=Ell{V(-.005,0,-.01),V(.105*B,.142*B,.115)};
  m.tor[3]=Ell{V(.072*B,.070,.385),V(.046,.080,.060)}; m.tor[4]=Ell{V(-.062,.066,-.045),V(.075,.080,.085)};
  m.yoke.set(V(-.012,.0,.475),V(-.012,.15,.458),.066,.062); m.trap[0].set(V(-.02,.03,.565),V(-.014,.150,.488),.045,.050);
  V top=J[1],nk=top+(m.up+m.hu)*.045f; m.neck.set(top-m.up*.04f,nk+m.hu*.03f,.060*B,.055*B); m.hc=nk+m.hu*.098f+m.hf*.022f; m.tc=P+m.up*.25f;
  for(int i=0;i<2;i++){ const V*q=J+4+4*i; Limb&g=m.leg[i]; V hip=q[0],kn=q[1],an=q[2],ba=q[3],a=norm(kn-hip),b=norm(an-kn),bend=kn-(hip+an)*.5f; V kf=perp(bend,a,fwP),sf=perp(bend,b,fwP);
    g.c[0].set(hip,kn,.084*B,.052); g.c[1].set(hip+a*.12f+kf*.022f,hip+a*.33f+kf*.018f,.069*B,.052); g.c[2].set(kn-a*.025f+kf*.010f,kn+b*.03f+sf*.008f,.049,.045);
    g.c[3].set(kn,an,.047,.031); g.c[4].set(kn+b*.07f-sf*.022f,kn+b*.20f-sf*.014f,.046*B,.031); g.c[5].set(an-b*.02f,an+b*.02f,.033,.035); g.n=6; g.so.set(hip-a*.02f,hip+a*.215f+kf*.006f,.101*B,.093*B);
    V e=norm(ba-an),mm=norm(cross(m.siP,e)),fd=e*.918f-mm*.396f,fn=e*.396f+mm*.918f;
    g.foot.set(an-fd*.035f+fn*.028f,an+fd*.135f+fn*.045f,.040,.028); g.sole.set(an-fd*.045f+fn*.052f,an+fd*.165f+fn*.056f,.021,.017);
    g.bc=(hip+kn+an)*(1/3.f); g.br=max(len(hip-g.bc),max(len(kn-g.bc),len(an-g.bc)+.17f))+.10f; if(!i){m.kneeL=kn;m.shinL=b;}
    const V*w=J+12+3*i; Limb&r=m.arm[i]; V sh=w[0],el=w[1],wr=w[2],ua=norm(el-sh),fa=norm(wr-el),bf=perp(fa,ua,fwP);
    r.c[0].set(sh,el,.054*B,.036); r.c[1].set(sh-ua*.012f,sh+ua*.055f,.062*B,.051); r.c[2].set(sh+ua*.13f+bf*.014f,sh+ua*.22f+bf*.010f,.039*B,.033); r.c[3].set(el,wr,.038,.025); r.c[4].set(el+fa*.03f,el+fa*.12f,.042*B,.035);
    r.c[5].set(wr+fa*.045f,wr+fa*.085f+bf*.012f,.036,.032); r.n=6; V hd=wr+fa*.12f; r.bc=(sh+el+hd)*(1/3.f); r.br=max(len(sh-r.bc),max(len(el-r.bc),len(hd-r.bc)))+.075f; }
  m.lo=V(INF);m.hi=V(-INF); auto ex=[&](V c,F r){m.lo=V(min(m.lo.x,c.x-r),min(m.lo.y,c.y-r),min(m.lo.z,c.z-r));m.hi=V(max(m.hi.x,c.x+r),max(m.hi.y,c.y+r),max(m.hi.z,c.z+r));};
  ex(m.hc,.15);ex(P,.19);ex(P+m.up*.42f,.22); for(int i=0;i<2;i++)for(int j=0;j<6;j++){ex(m.leg[i].c[j].a+m.leg[i].c[j].ba,.115);ex(m.arm[i].c[j].a+m.arm[i].c[j].ba,.09);} for(int i=0;i<2;i++)ex(m.leg[i].sole.a+m.leg[i].sole.ba,.05);}
// ------------------------------------------------------------------ 3. the sequence made in Blender
// Blender decides every movement and the camera; sprint.py --export writes them, this reads them.
const int NT=8,NM=8; const F T1=3.f,T2=7.f; static F FPS=24,T3=10;
static Look LK[NM]={{V(.50,.315,.235),V(.012,.035,.15),V(.95,.62,.12),V(.80,.60,.27),true,1.f},
 {V(.10,.048,.028),V(.42,.02,.025),V(.8),V(.012,.01,.009),false,1.04},{V(.46,.285,.205),V(.62,.40,.04),V(.05),V(.05,.028,.016),false,.98},{V(.22,.11,.065),V(.015,.24,.09),V(.8),V(.012,.01,.009),false,1.02},
 {V(.36,.20,.12),V(.62,.62,.64),V(.5,.03,.03),V(.02,.014,.01),false,.97},{V(.075,.036,.022),V(.26,.045,.34),V(.8,.7,.2),V(.01),false,1.03},{V(.55,.34,.23),V(.02,.30,.36),V(.8),V(.16,.08,.035),false,1.},{V(.26,.14,.085),V(.72,.20,.02),V(.05),V(.012,.01,.009),false,1.01}};
struct Cam{V o,r,u,f;F foc,fd,lens;}; struct Conf{V c,n,t;V col;};
struct Snap{Man m[NM];Cam cam;F t;Conf cf[420];int ncf;};
const int TS=16,MAXT=16384,MAXI=600000;
struct World{Snap S[NT];V CC[6],LD[4],LC[4];int SHOT,W,H,fr,spp,tw;int off[MAXT+1],idx[MAXI];}; // everything one frame needs, copied to the GPU in one go
static World*G_host=new World;
#ifdef __CUDACC__
__constant__ World*G_dev;
#endif
#ifdef __CUDA_ARCH__
#define G (*G_dev)
#else
#define G (*G_host)
#endif
static const V CC0[6]={V(.42,.075,.065),V(.52,.50,.46),V(.07,.12,.33),V(.52,.37,.10),V(.17,.17,.20),V(.07,.24,.13)};
struct Key{int shot;V o,f;F lens,fd,stop;Pose m[NM];}; static vector<Key> KEY;
static bool load(const char*fn){FILE*f=fopen(fn,"r");if(!f)return false;int n,k;F fps;if(fscanf(f,"%d %d %f",&n,&k,&fps)!=3||k!=NM)return false;FPS=fps;T3=n/fps;KEY.resize(n);
  auto R=[&](F*x,int c){for(int i=0;i<c;i++)if(fscanf(f,"%f",x+i)!=1)return false;return true;}; bool ok=true;
  for(auto&q:KEY){F s;ok&=R(&s,1);q.shot=(int)s;ok&=R(&q.o.x,3)&&R(&q.f.x,3)&&R(&q.lens,1)&&R(&q.fd,1)&&R(&q.stop,1);for(int i=0;i<NM;i++)ok&=R((F*)&q.m[i],sizeof(Pose)/sizeof(F));}fclose(f);return ok;}
static void snap(Snap&s,F t){ s.t=t; F x=t*FPS; int i=imin((int)floorf(x+1e-3f),(int)KEY.size()-1),j=i+1; F u=x-i; if(j>=(int)KEY.size()||KEY[j].shot!=KEY[i].shot){j=i;i=i-1;u+=1;} const Key&a=KEY[i],&b=KEY[j];
  for(int k=0;k<NM;k++)build(s.m[k],pmix(a.m[k],b.m[k],u),&LK[k]);
  s.ncf=0; if(G.SHOT==2){F q=t-T2; s.ncf=420; for(int i=0;i<420;i++){Conf&f=s.cf[i];F p=h2(i,1)*6.28f,fall=.55f+.7f*h2(i,2); f.c=V(100+16*h2(i,3)+.25f*sinf(q*2+p),-4.5f+11*h2(i,4)+.2f*cosf(q*1.7f+p),.6f+9.5f*h2(i,5)-fall*q); if(f.c.z<.012f)f.c.z=.012f; F a=q*(4+4*h2(i,6))+p,b=q*3+p*2; f.n=f.c.z<.02f?V(0,0,1):V(cosf(a)*cosf(b),sinf(a)*cosf(b),sinf(b)); f.t=norm(cross(f.n,V(.3,.8,.5))); f.col=G.CC[i%6]; } }
  Cam&k=s.cam; k.o=mix(a.o,b.o,u); k.f=norm(mix(a.f,b.f,u)); k.r=norm(cross(k.f,V(0,0,1))); k.u=cross(k.r,k.f); k.lens=mix(a.lens,b.lens,u); k.fd=mix(a.fd,b.fd,u)-.09f; k.foc=.06f/b.stop; }
// ------------------------------------------------------------------ 4. the stadium (exact ray intersections)
struct Hit{F t=INF;V n,alb,em;F ro=1,f0=.04,gz=1;int sk=0;bool crowd=false;};
HD static inline V sky(V d){F z=max(d.z,0.f);return mix(V(.016,.021,.040),V(.002,.0035,.010),powf(z,.45f));}
HD static bool ellHit(V o,V d,V c,V r,F&t,V&n){V a=(o-c)/r,b=d/r;F A=dot(b,b),B=dot(a,b),C=dot(a,a)-1,D=B*B-A*C;if(D<0)return false;F q=(-B-sqrtf(D))/A;if(q<1e-3f||q>=t)return false;t=q;n=norm((a+b*q)/r);return true;}
// stand: u runs along the seats, v away from the track
HD static void stand(V o,V d,F u0,F u1,F v0,int rows,F tm,int seed,Hit&h){ const F DV=.85f,DZ=.55f,Z0=1.15f; if(d.y<=1e-5f)return; 
  F tb=(v0-.45f-o.y)/d.y; if(tb>0&&tb<h.t){V p=o+d*tb; if(p.x>u0&&p.x<u1&&p.z>0&&p.z<Z0){h.t=tb;h.n=V(0,-1,0);h.crowd=true;h.ro=.35;
      if(p.z>.12f&&p.z<1.02f){F s=p.x*.11f-tm*.9f+seed; F w=.5f+.5f*sinf(s*2.1f)*sinf(s*.63f+1); F bar=sm(fabsf(fmodf(p.x*.16f+p.z*.10f-tm*.55f+900,1.f)-.5f),.30f,.33f); h.alb=V(.02); h.em=mix(V(.015,.07,.36),V(.02,.30,.50),w)*(.8f+.4f*w)+V(1.0,.62,.16)*bar*.75f;} else h.alb=V(.05);return;} }
  
  // skip rows the ray passes above
  F rel=(o.z-(Z0-.55f)-2.f)-(o.y-v0)*DZ/DV, rd=d.z-d.y*DZ/DV; int st=0; if(rd<0){F t=-rel/rd; if(t>0)st=imax(0,(int)floorf((o.y+d.y*t-v0)/DV)-1);} else if(rel>0)return;
  for(int r=st;r<rows;r++){ F v=v0+r*DV,z=Z0-.2f+r*DZ; F t0=(v-.45f-o.y)/d.y,t1=(v+.40f-o.y)/d.y; if(t0>h.t)return; t0=max(t0,0.f); F xa=o.x+d.x*t0,xb=o.x+d.x*t1; F za=o.z+d.z*t0, zb=o.z+d.z*t1; if(xa<u0-2&&xb<u0-2)return; if(xa>u1+2&&xb>u1+2)return; if(min(za,zb)>z+1.75f)continue;
    int ka=floorf(min(xa,xb)/.62f-.6f),kb=ceilf(max(xa,xb)/.62f+.6f); if(kb-ka>14)kb=ka+14; F best=h.t; 
    for(int k=ka;k<=kb;k++){ if(k*.62f<u0||k*.62f>u1)continue; if((k+4000)%28<2)continue; if(h2(k,r,seed)<.05f)continue; F e=h2(k,r,seed+1),ph=e*6.28f; F jy=.10f*max(0.f,sinf(tm*(7+3*e)+ph))*(G.SHOT==0?.12f:1.f); F x=k*.62f+(h2(k,r,seed+2)-.5f)*.16f+.03f*sinf(tm*3+ph); V col=G.CC[int(h2(k,r,seed+3)*5.99f)]; if(h2(k,r,seed+6)<.35f)col=V(.12+.1f*e); V n;F t=best;
      V sk=mix(V(.50,.30,.20),V(.12,.06,.035),h2(k,r,seed+4)); F bz=z+jy+(G.SHOT==0?-.05f:.22f);
      if(ellHit(o,d,V(x,v,bz+.40f),V(.165,.13,.37),t,n)|ellHit(o,d,V(x,v,bz+.63f),V(.225,.115,.115),t,n)){best=h.t=t;h.n=n;h.alb=col*.8f;h.em=V(0);h.crowd=true;h.ro=1;h.f0=0;}
      if(ellHit(o,d,V(x,v-.02f,bz+.90f),V(.092,.10,.125),t,n)){best=h.t=t;h.n=n;h.alb=n.z>.35f?V(.03,.02,.015):sk;h.em=V(0);h.crowd=true;h.ro=1;h.f0=0;}
      if(G.SHOT&&e>.35f){for(int a=-1;a<=1;a+=2){F sw=.05f*sinf(tm*9+ph+a);if(ellHit(o,d,V(x+a*(.23f)+sw,v-.04f,bz+.93f),V(.045,.05,.27),t,n)){best=h.t=t;h.n=n;h.alb=e>.7f?sk:col*.8f;h.em=V(0);h.crowd=true;h.ro=1;h.f0=0;}}}
      if(G.SHOT&&h2(k*7+r*131,int(tm*9)+seed)>.9988f){F tt=INF;V q;if(ellHit(o,d,V(x,v-.2f,bz+.85f),V(.13),tt,q)&&tt<best+.5f){h.t=tt;h.n=q;h.alb=V(0);h.em=V(9,10,12);h.crowd=true;best=tt;}} }
    if(h.t<t1)return; if(d.z<0){F tz=(z-o.z)/d.z; if(tz>t0&&tz<t1&&tz<h.t){F xx=o.x+d.x*tz; if(xx>u0&&xx<u1){h.t=tz;h.n=V(0,0,1);h.alb=V(.10,.10,.115);h.em=V(0);h.crowd=true;h.ro=1;h.f0=0;return;}}}
    zb=o.z+d.z*t1; if(zb<z+DZ){F xx=o.x+d.x*t1;if(xx>u0&&xx<u1&&t1<h.t){h.t=t1;h.n=V(0,-1,0);h.alb=V(.08,.08,.095);h.em=V(0);h.crowd=true;h.ro=1;h.f0=0;return;}} } }
HD static inline bool ok(F x){uint32_t u;memcpy(&u,&x,4);return ((u>>23)&255)!=255&&!(u>>31&&(u<<1));} // rejects NaN, infinity and negative light, even with -ffast-math
HD static V ground(V p){ F n=noise(p.x*3,p.y*3),g=h2(floorf(p.x*140),floorf(p.y*140)); if(p.y>-6.1f&&p.y<6.75f){ V c=V(.255,.052,.030)*(.72f+.35f*n+.28f*(g-.5f)); F y=p.y+4.27f; F l=fabsf(y-1.22f*roundf(y/1.22f)); bool in=y>-.1f&&y<11.1f; if(in&&l<.027f)c=V(.70)*(.85f+.2f*g); if(in&&fabsf(p.x-.62f)<.028f)c=V(.72); if(in&&fabsf(p.x-100)<.03f)c=V(.72); return c;}
  F st=fmodf(floorf(p.x/5)+1000,2.f); return V(.022,.085,.020)*(.7f+.4f*n+.25f*st+.5f*(g-.5f)); }
static const V LD0[4]={norm(V(.45,-.62,.62)),norm(V(-.60,.60,.55)),norm(V(.70,.55,.55)),norm(V(-.45,-.60,.75))}; static const V LC0[4]={V(1.0,.92,.80)*2.5f,V(.70,.84,1.0)*3.3f,V(1.,.93,.84)*1.0f,V(.85,.9,1.)*.7f};
HD static bool boxHit(V o,V i,V lo,V hi,F&a,F&b){V p=(lo-o)*i,q=(hi-o)*i;a=max(max(min(p.x,q.x),min(p.y,q.y)),max(min(p.z,q.z),a));b=min(min(max(p.x,q.x),max(p.y,q.y)),min(max(p.z,q.z),b));return a<b;}
HD static inline V inv(V d){auto f=[](F x){return fabsf(x)<1e-7f?(x<0?-1e7f:1e7f):1/x;};return V(f(d.x),f(d.y),f(d.z));}
HD static int march(const Snap&s,V o,V d,F&tm,bool any,F px){ V i=inv(d);int who=-1,id[NM],c=0;F A[NM]; for(int k=0;k<NM;k++){F a=1e-3f,b=tm; if(!boxHit(o,i,s.m[k].lo,s.m[k].hi,a,b))continue; int j=c++; while(j&&A[j-1]>a){A[j]=A[j-1];id[j]=id[j-1];j--;} A[j]=a;id[j]=k;}
  for(int z=0;z<c;z++){int k=id[z];F a=A[z],b=tm; if(a>tm)break; boxHit(o,i,s.m[k].lo,s.m[k].hi,a,b); F t=a; for(int n=0;n<110&&t<b;n++){F q=s.m[k].map(o+d*t,0); if(q<max(.0004f,t*px)){ if(any)return k; tm=t;who=k;break;} t+=q*.93f;}} return who; }
HD static void skinMat(const Snap&s,int k,V p,F t,Hit&h){ const Man&m=s.m[k];const Look&L=m.L; int id=SKIN; m.map(p,&id); F e=max(.0005f,t*.00035f); V n(0); for(int i=0;i<4;i++){V u(i==0||i==3?1:-1,i==1||i==3?1:-1,i==2||i==3?1:-1); n+=u*m.map(p+u*e,0);} h.n=norm(n); h.em=V(0); h.crowd=false; h.gz=1; h.sk=0; h.f0=.035; V q=m.hl(p),b=m.bl(p);
  switch(id){ case SKIN:{ V c=L.skin; h.sk=1; h.ro=.42f; if(len(q)<.17f){ F jaw=sm(q.z,-.030f,-.060f)*sm(q.x,-.015f,.03f)*sm(q.z,-.135f,-.11f); F sp=noise(q.y*900,q.z*900); if(L.hero)c=mix(c,c*V(.52,.50,.52),jaw*(.35f+.4f*sp)); F ch=expf(-dot(V(q.x-.07f,fabsf(q.y)-.043f,q.z+.03f),V(q.x-.07f,fabsf(q.y)-.043f,q.z+.03f))/.0006f); c=mix(c,c*V(1.25,.78,.74),ch*.6f); F un=expf(-(powf(fabsf(q.y)-.031f,2)*900+powf(q.z+.014f,2)*9000)); c=c*(1-.22f*un*(q.x>.05f)); h.ro=.36f+.12f*sp; }
      if(L.hero){ F kd=dot(p-m.kneeL,m.shinL); V r=p-m.kneeL-m.shinL*kd; if(len(r)<.085f&&kd>-.075f&&kd<.085f){F w=fmodf((kd+.3f)*30+atan2f(r.y,r.x)*.6f+9,1.f);c=V(.70,.62,.48)*(.82f+.25f*sm(w,0,.25f));h.sk=0;h.ro=.9;} } h.alb=c; }break;
    case KIT:{ V c=L.kit; h.ro=.62f; if(b.z>-.09f){ F pip=fabsf(fabsf(b.y)-(.118f+.05f*sm(b.z,.1f,.4f))); if(pip<.009f&&b.z<.38f)c=L.trim; if(L.hero&&fabsf(b.y)<.085f&&b.z>.17f&&b.z<.315f){ c=V(.80); F X=b.y*(b.x>0?1:-1),Z=b.z-.2425f; bool one=fabsf(X-.033f*-1.f)<.0085f&&fabsf(Z)<.044f; F ox=max(fabsf(X-.024f)-.010f,0.f),oz=max(fabsf(Z)-.026f,0.f),od=fabsf(sqrtf(ox*ox+oz*oz)-.0125f); if(one||(od<.0075f))c=V(.02); if(fabsf(Z)>.0635f)c=L.trim; } if(b.z<.045f&&b.z>.020f)c=c*.55f; } h.alb=c*(.93f+.14f*h2(p.x*900,p.y*900,p.z*900)); }break;
    case HAIR:{ F a=atan2f(q.y,q.z+.05f); F st=noise(a*60,q.x*18+5); h.alb=L.hero?mix(V(.16,.085,.035),L.hair,sm(st+(q.z-.09f)*3,.10f,.62f)):L.hair; h.ro=.38;h.f0=.05;}break;
    case EYE:{ V e(.0775,q.y>0?.0315f:-.0315f,.0035); V g=norm(q-e); F c=dot(g,norm(V(1,q.y>0?-.05f:.05f,-.02f))); h.alb=c>.968f?V(.006):c>.865f?V(.085,.04,.018)*(.7f+.6f*(1-c)*7):c>.845f?V(.02):V(.62,.58,.55); h.ro=.06;h.f0=.05;}break;
    case BROW:h.alb=V(.045,.026,.014);h.ro=.7;break; case LIP:h.alb=L.skin*V(.78,.46,.44);h.ro=.32;h.sk=1;break; case MOUTH:h.alb=V(.05,.012,.012);h.ro=.4;break; case EYE+100:h.alb=V(.72,.69,.62);h.ro=.15;break;
    case SHOE:h.alb=L.hero?V(.88,.50,.05):mix(L.kit,V(.7),.5f);h.ro=.45;break; case SOLE:h.alb=V(.72);h.ro=.5;break; } }
HD static Hit trace(const Snap&s,V o,V d,int dep){ Hit h; 
  if(d.z<0){F t=-o.z/d.z;V p=o+d*t;if(t>1e-3f){h.t=t;h.n=V(0,0,1);h.alb=ground(p);bool tr=p.y>-6.1f&&p.y<6.75f;h.ro=tr?.50f+.20f*noise(p.x*1.1f,p.y*1.1f):.9f;h.f0=tr?.022f:.0f;h.gz=.10f;}}
  stand(o,d,-60,165,13.2f,32,s.t,1,h); {Hit g;g.t=h.t;stand(V(o.y,o.x,o.z),V(d.y,d.x,d.z),-70,60,167,30,s.t,9,g);if(g.t<h.t){h=g;h.n=V(g.n.y,g.n.x,g.n.z);}}
  if(d.y>0){ F t=(26.f-o.y)/d.y; V p=o+d*t; if(t<h.t&&p.x>-62&&p.x<170&&p.z>23.5f&&p.z<26.6f){ h.t=t;h.n=V(0,-1,0);h.alb=V(.02);h.em=V(0);h.crowd=true;h.f0=0; F u=fmodf(p.x+620,13.f); if(u<8.5f&&p.z<26.2f&&p.z>23.9f){F a=fmodf(u,.85f)-.425f,b=fmodf(p.z-23.9f,.767f)-.383f;F q=a*a+b*b; h.em=V(1,.95,.86)*(q<.105f?(dep?14.f:42.f):.5f);} }
    if(d.z>0){ F t2=(24.2f+.0f*o.y-o.z)/d.z; V r=o+d*t2; if(t2<h.t&&r.x>-62&&r.x<170&&r.y>26&&r.y<48){h.t=t2;h.n=V(0,0,-1);h.alb=V(.05);h.em=V(0);h.crowd=true;h.f0=0;} } }
  if(d.x>0){ F t=(176.f-o.x)/d.x; V p=o+d*t; if(t<h.t&&p.y>-72&&p.y<62&&p.z>26&&p.z<29){h.t=t;h.n=V(-1,0,0);h.alb=V(.02);h.em=V(0);h.crowd=true;h.f0=0;F u=fmodf(p.y+720,15.f);if(u<9&&p.z<28.6f&&p.z>26.3f){F a=fmodf(u,.9f)-.45f,b=fmodf(p.z-26.3f,.767f)-.383f;h.em=V(1,.95,.86)*(a*a+b*b<.11f?(dep?14.f:42.f):.5f);}} }
  F t=h.t; int k=march(s,o,d,t,false,.00025f); if(k>=0){h.t=t;skinMat(s,k,o+d*t,t,h);} return h; }
// ------------------------------------------------------------------ 5. light transport
HD static void basis(V n,V&a,V&b){a=norm(fabsf(n.z)<.9f?cross(n,V(0,0,1)):cross(n,V(1,0,0)));b=cross(n,a);}
HD static V brdf(const Hit&h,V n,V v,V l){ F nl=dot(n,l),nv=max(dot(n,v),.03f); V df=h.sk?V(cl((nl+.30f)/1.30f),cl((nl+.12f)/1.12f),cl((nl+.06f)/1.06f)):V(max(nl,0.f)); V o=h.alb*df*(1/PI); if(nl>0&&h.f0>0){V H=norm(v+l);F a=h.ro*h.ro,a2=a*a,nh=max(dot(n,H),0.f),q=nh*nh*(a2-1)+1,D=a2/(PI*q*q),k=a*.5f,Gm=1/((nl*(1-k)+k)*(nv*(1-k)+k)),Fr=h.f0+(1-h.f0)*h.gz*powf(1-max(dot(v,H),0.f),5);o+=V(min(D*Gm*Fr*.25f*nl,12.f));} return o*PI; }
template<int dep> HD static V shade(const Snap&s,V o,V d,Rng&g,F lu=-1){ Hit h=trace(s,o,d,dep); F fog=1-expf(-min(h.t,260.f)*.0032f); V fc=V(.040,.050,.072)*(.55f+.7f*powf(max(0.f,d.y*.6f+d.x*.3f+.2f),2)); if(h.t>=INF)return sky(d)+fc*.55f; V p=o+d*h.t,n=h.n; if(!h.crowd&&dot(n,d)>0)n=norm(n-d*(dot(n,d)*1.02f)); V v=-d,L=h.em;
  if(h.crowd){ F sp=.34f; for(int i=0;i<4;i++)L+=h.alb*G.LC[i]*(max(0.f,dot(n,G.LD[i])*.75f+.25f)*sp*.6f); L+=h.alb*V(.10,.12,.17); return L*(1-fog)+fc*fog; }
  if constexpr(dep>=1){ for(int i=0;i<4;i++)L+=h.alb*G.LC[i]*(max(0.f,dot(n,G.LD[i]))*.62f); return L+h.alb*V(.12,.13,.17); } else {
  // direct light: pick one of four floodlight banks
  const F pr[4]={.36,.36,.16,.12}; F u=lu>=0?lu:g.f();int i=0;while(i<3&&u>pr[i]){u-=pr[i];i++;} V a,b;basis(G.LD[i],a,b);F r=.045f*sqrtf(g.f()),th=6.2832f*g.f(); V l=norm(G.LD[i]+a*(r*cosf(th))+b*(r*sinf(th)));
  F nl=dot(n,l); if(nl>(h.sk?-.28f:0.f)){V po=p+n*(.003f+h.t*.0004f);F tm=14; V c=brdf(h,n,v,l); if(march(s,po+(nl<0?l*.05f+n*.02f:V(0)),l,tm,true,.0004f)<0)L+=c*G.LC[i]*(1/pr[i]);}
  // one bounce of indirect light, diffuse or mirror-like
  F fr=h.f0>0?h.f0+(max(1-h.ro,h.f0)-h.f0)*(h.gz<1?.35f:1.f)*powf(1-max(dot(n,v),0.f),5):0; F ps=h.f0>0?cl(fr*1.5f,.12f,.6f):0; basis(n,a,b); V po=p+n*(.004f+h.t*.0004f);
  if(g.f()<ps){ F e=g.f(),al=h.ro*h.ro,c=sqrtf((1-e)/(1+(al*al-1)*e)),sn=sqrtf(max(0.f,1-c*c));th=6.2832f*g.f();V H=a*(sn*cosf(th))+b*(sn*sinf(th))+n*c;V w=d-H*(2*dot(d,H)); if(dot(w,n)>0){V q=shade<1>(s,po,norm(w),g);q=V(min(q.x,2.5f),min(q.y,2.5f),min(q.z,2.5f));L+=q*(fr/ps);} }
  else { F e=g.f(),q=sqrtf(e);th=6.2832f*g.f();V w=a*(q*cosf(th))+b*(q*sinf(th))+n*sqrtf(1-e);V c=shade<1>(s,po,w,g);c=V(min(c.x,3.f),min(c.y,3.f),min(c.z,3.f));L+=h.alb*c*(1/(1-ps)); }
  return L*(1-fog)+fc*fog; } }
// ------------------------------------------------------------------ 6. film: camera sampling, bloom, grade
HD static inline F fract(F z){return z-floorf(z);}
HD static V pixel(int x,int y){ const int W=G.W,H=G.H,fr=G.fr,spp=G.spp;
    Rng g{hs(x+y*W+fr*7919u)}; V c(0); F wt=0,m1=0,m2=0; int nn=0; int ti=y/TS*G.tw+x/TS; F h_[5];for(int i=0;i<5;i++)h_[i]=g.f(); const F al[5]={.881271f,.776648f,.684442f,.603185f,.531574f};
    #define lds(k,i) fract((k)*al[i]+h_[i])
    for(int k=0;k<spp;k++){ const Snap&s=G.S[imin(NT-1,(int)(lds(k,0)*NT))]; const Cam&m=s.cam;  F X=((x+lds(k,3))/W-.5f)*2.39f/m.lens, Y=(.5f-(y+lds(k,4))/H)*2.39f*H/W/m.lens; V d=m.f+m.r*X+m.u*Y; F r=m.foc*sqrtf(lds(k,1)),th=6.2832f*lds(k,2); V lo=m.r*(r*cosf(th))+m.u*(r*sinf(th)); V fp=m.o+d*m.fd; V o=m.o+lo; V D=norm(fp-o);
      V q; F ct=INF;const Conf*ch=0; for(int c2=G.off[ti];c2<G.off[ti+1];c2++){const Conf&f=s.cf[G.idx[c2]];F dn=dot(D,f.n);if(fabsf(dn)<1e-4f)continue;F u=dot(f.c-o,f.n)/dn;if(u<.2f||u>ct)continue;V e=o+D*u-f.c;F a=dot(e,f.t),b=dot(e,cross(f.n,f.t));if(fabsf(a)<.028f&&fabsf(b)<.017f){ct=u;ch=&f;}}
      if(ch){F mt=ct;if(march(s,o,D,mt,false,.0005f)>=0)ch=0;} if(ch){V n=dot(ch->n,D)>0?-ch->n:ch->n;q=ch->col*.25f;for(int i=0;i<4;i++)q+=ch->col*G.LC[i]*(fabsf(dot(n,G.LD[i]))*.5f);} else q=shade<0>(s,o,D,g,fmodf(k*.618034f+h2(y,x,fr+9),1.f));
      if(!(ok(q.x)&&ok(q.y)&&ok(q.z)))continue; F lm=max(q.x,max(q.y,q.z)); F w=1/(1+lm*.12f); c+=q*w; wt+=w; F ly=min(1.2f,(q.x+q.y*2+q.z)*.25f); m1+=ly;m2+=ly*ly;nn++; if(nn>=24&&!(nn&7)){F a=m1/nn,va=max(0.f,m2/nn-a*a)/nn;if(sqrtf(va)<.010f+.020f*a)break;} } return c*(1/max(wt,1e-6f)); }
#ifdef __CUDACC__
__global__ void kernel(V*out,int y0,int rows){int x=blockIdx.x*blockDim.x+threadIdx.x,y=y0+blockIdx.y*blockDim.y+threadIdx.y; if(x<G.W&&y<G.H&&y<y0+rows)out[y*G.W+x]=pixel(x,y);}
static void die(cudaError_t e){if(e!=cudaSuccess){printf("GPU error: %s\n",cudaGetErrorString(e));exit(2);}}
static void trace_image(vector<V>&im){ static World*D=0; static V*o=0; static size_t cap=0; int W=G.W,H=G.H;
  if(!D){cudaDeviceProp p;die(cudaGetDeviceProperties(&p,0));printf("GPU: %s\n",p.name);die(cudaMalloc(&D,sizeof(World)));die(cudaMemcpyToSymbol(G_dev,&D,sizeof(D)));}
  if(cap<im.size()){if(o)cudaFree(o);cap=im.size();die(cudaMalloc(&o,cap*sizeof(V)));}
  die(cudaMemcpy(D,G_host,sizeof(World),cudaMemcpyHostToDevice)); const int B=128; for(int y=0;y<H;y+=B)kernel<<<dim3((W+7)/8,B/8),dim3(8,8)>>>(o,y,B); die(cudaDeviceSynchronize()); die(cudaMemcpy(im.data(),o,im.size()*sizeof(V),cudaMemcpyDeviceToHost)); }
#else
static void trace_image(vector<V>&im){ const int W=G.W,H=G.H;
  #pragma omp parallel for schedule(dynamic,2)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++)im[y*W+x]=pixel(x,y); }
#endif
static void render(int fr,int W,int H,int spp,const char*out){ F t=(fr-1)/FPS; if((W+15)/16*((H+15)/16)>MAXT){puts("picture too large");exit(1);} const int SHOT=G.SHOT=KEY[fr-1].shot; G.W=W;G.H=H;G.fr=fr;G.spp=spp;G.tw=(W+15)/16; for(int i=0;i<6;i++)G.CC[i]=CC0[i]; for(int i=0;i<4;i++){G.LD[i]=LD0[i];G.LC[i]=LC0[i];} F shut=SHOT==1?.42f:.45f; for(int i=0;i<NT;i++)snap(G.S[i],t+(i+.5f)/NT/FPS*shut);
  vector<V> im(W*H); int tw=(W+TS-1)/TS,thh=(H+TS-1)/TS; vector<vector<int>> tl(tw*thh);
  for(int j=0;j<NT;j++){const Snap&s=G.S[j];const Cam&c=s.cam;for(size_t i=0;i<(size_t)s.ncf;i++){V q=s.cf[i].c-c.o;F z=dot(q,c.f);if(z<.4f)continue;F sx=(dot(q,c.r)/z*c.lens/2.39f+.5f)*W, sy=(.5f-dot(q,c.u)/z*c.lens/2.39f*W/H)*H; F R=(.06f+c.foc*fabsf(z-c.fd)/c.fd)/z*c.lens/2.39f*W+2; for(int y=imax(0,(int)((sy-R)/TS));y<=imin(thh-1,(int)((sy+R)/TS))&&sy+R>0;y++)for(int x=imax(0,(int)((sx-R)/TS));x<=imin(tw-1,(int)((sx+R)/TS))&&sx+R>0;x++){auto&v=tl[y*tw+x];if(v.empty()||v.back()!=(int)i)if(std::find(v.begin(),v.end(),(int)i)==v.end())v.push_back(i);}}}
  int cnt=0; for(size_t i=0;i<tl.size();i++){G.off[i]=cnt;for(int v:tl[i])if(cnt<MAXI)G.idx[cnt++]=v;} G.off[tl.size()]=cnt; trace_image(im);
  // edge-aware clean-up on the residual noise
  vector<V> tmp(W*H);
  #pragma omp parallel for
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){V lo(INF),hi(-INF),c=im[y*W+x];for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)if(i||j){V q=im[imin(H-1,imax(0,y+j))*W+imin(W-1,imax(0,x+i))];lo=V(min(lo.x,q.x),min(lo.y,q.y),min(lo.z,q.z));hi=V(max(hi.x,q.x),max(hi.y,q.y),max(hi.z,q.z));}tmp[y*W+x]=V(cl(c.x,lo.x,hi.x),cl(c.y,lo.y,hi.y),cl(c.z,lo.z,hi.z));}
  im.swap(tmp); for(int it=0;it<2;it++){int st=1<<it;
  #pragma omp parallel for
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){V c=im[y*W+x];V a(0);F w=0;F lc=(c.x+c.y+c.z)/3; F sg=(.030f+.075f*lc)*(it?.6f:1.f); for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){int X=imin(W-1,imax(0,x+i*st)),Y=imin(H-1,imax(0,y+j*st));V q=im[Y*W+X];V e=q-c;F k=expf(-dot(e,e)/(2*sg*sg*3))*(i?(j?.4f:.65f):(j?.65f:1.f));a+=q*k;w+=k;}tmp[y*W+x]=a*(1/w);} im.swap(tmp);}
  // bloom: blurred copies of the bright parts
  int bw=W/4,bh=H/4; vector<V> bl(bw*bh),b2(bw*bh),sum(bw*bh); for(int y=0;y<bh;y++)for(int x=0;x<bw;x++){V a(0);for(int j=0;j<4;j++)for(int i=0;i<4;i++){V q=im[(y*4+j)*W+x*4+i];F l=max(q.x,max(q.y,q.z));a+=q*(max(0.f,l-1.3f)/(l+1e-3f));}bl[y*bw+x]=a*(1/16.f);}
  F sc=W/960.f; F sgs[3]={2.2f*sc,7*sc,22*sc},wg[3]={.10,.07,.06}; for(int k=0;k<3;k++){int R=imin(200,(int)(sgs[k]*2.6f));vector<F> gk(R+1);F z=0;for(int i=0;i<=R;i++){gk[i]=expf(-i*i/(2*sgs[k]*sgs[k]));z+=i?2*gk[i]:gk[i];}
    #pragma omp parallel for
    for(int y=0;y<bh;y++)for(int x=0;x<bw;x++){V a(0);for(int i=-R;i<=R;i++){int X=x+i;if(X>=0&&X<bw)a+=bl[y*bw+X]*gk[abs(i)];}b2[y*bw+x]=a*(1/z);}
    #pragma omp parallel for
    for(int y=0;y<bh;y++)for(int x=0;x<bw;x++){V a(0);for(int i=-R;i<=R;i++){int Y=y+i;if(Y>=0&&Y<bh)a+=b2[Y*bw+x]*gk[abs(i)];}sum[y*bw+x]+=a*(wg[k]/z);} }
  vector<unsigned char> px(W*H*3); F ex=SHOT==0?1.0f:SHOT==1?.92f:.95f; F fade=sm(t,0,.5f)*(1-sm(t,T3-.55f,T3-.08f));
  #pragma omp parallel for
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){V c=im[y*W+x];F u=(x+.5f)/4-.5f,v=(y+.5f)/4-.5f;int i=cl(floorf(u),0,bw-2),j=cl(floorf(v),0,bh-2);F a=cl(u-i),b=cl(v-j);c+=mix(mix(sum[j*bw+i],sum[j*bw+i+1],a),mix(sum[(j+1)*bw+i],sum[(j+1)*bw+i+1],a),b); F vx=(x+.5f)/W-.5f,vy=(y+.5f)/H-.5f; c=c*(ex*fade*(1-.75f*(vx*vx+vy*vy*.6f)));
    F l=c.x*.21f+c.y*.72f+c.z*.07f; c=mix(V(l),c,1.10f); c=c*mix(V(.88,.98,1.14),V(1.05,1.0,.94),sm(l,.02f,.5f)); F gr=(h2(x,y,fr*31)-.5f)*.012f; F ch[3]={c.x,c.y,c.z}; for(int k=0;k<3;k++){F q=max(0.f,ch[k])*.72f; q=(q*(2.51f*q+.03f))/(q*(2.43f*q+.59f)+.14f); q=powf(cl(q),1/2.2f)+gr*fade; px[(y*W+x)*3+k]=cl(q)*255+.5f;} }
  char nm[512];snprintf(nm,512,"%s/%04d.ppm",out,fr);FILE*f=fopen(nm,"wb");fprintf(f,"P6\n%d %d\n255\n",W,H);fwrite(px.data(),1,px.size(),f);fclose(f); }
int main(int n,char**a){ if(n<7){puts("sprint OUT_DIR FIRST LAST WIDTH HEIGHT SAMPLES [STEP]");return 1;} if(!load("../sequence.txt")){puts("cannot read ../sequence.txt - run: python sprint.py --export sequence.txt");return 1;} int A=atoi(a[2]),B=atoi(a[3]),st=n>7?atoi(a[7]):1; for(int f=A;f<=B;f+=st){auto t=std::chrono::steady_clock::now();render(f,atoi(a[4]),atoi(a[5]),atoi(a[6]),a[1]);printf("frame %d  %.1f s\n",f,std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count());fflush(stdout);} }
