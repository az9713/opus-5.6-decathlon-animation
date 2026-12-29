// Soundtrack for the 100 m scene, made only with maths: breathing, heartbeat, gun, footsteps, crowd.
// Build: g++ -O2 sound.cpp -o sound      Run: ./sound out.wav      Footsteps are read from ../sequence.txt so they match the picture.
#include <cmath>
#include <cstdio>
#include <cstdint>
#include <vector>
#include <algorithm>
using namespace std; const int SR=48000; const double T=10,PI=3.14159265;
static uint32_t S=1; static double rn(){S=S*1664525u+1013904223u;return S/2147483648.0-1;}
struct BP{double l=0,b=0;double op(double x,double f,double q){double k=2*sin(PI*min(f,SR/6.5)/SR);l+=k*b;double h=x-l-q*b;b+=k*h;return b;}}; // band-pass filter
static double sm(double t,double a,double b){double u=min(1.,max(0.,(t-a)/(b-a)));return u*u*(3-2*u);}
int main(int n,char**a){ int N=SR*T; vector<double> L(N),R(N); auto add=[&](int i,double v,double pan){if(i>=0&&i<N){L[i]+=v*(1-pan)*.7;R[i]+=v*(1+pan)*.7;}};
  // crowd: many slowly wandering noise bands = voices; hush before the gun, roar in the race, peak at the arms going up
  for(int v=0;v<26;v++){BP f,g;double pan=rn()*.9,base=260+pow((v+1)/26.,1.6)*2100,ph=rn()*9,sp=.35+.3*fabs(rn());for(int i=0;i<N;i++){double t=i/(double)SR;double lv=.022+.42*sm(t,3.05,3.9)+.18*sm(t,5.5,7)+.55*sm(t,7.2,8.1)-.25*sm(t,9,10);double wob=.65+.35*sin(t*2*PI*sp*3+ph+2*sin(t*1.7+ph));double x=rn();double y=f.op(x,base*(1+.10*sin(t*2*PI*sp+ph))*(1+.12*sm(t,7.2,8.1)),.16)*.6+g.op(x,base*2.3,.35)*.18;add(i,y*lv*wob*.19,pan);}}
  // heartbeat, quickening
  for(double t=.25,d=.82;t<3;t+=d,d*=.90)for(int k=0;k<2;k++){int s=(t+k*.20)*SR;for(int i=0;i<SR*.22;i++){double u=i/(double)SR;add(s+i,sin(2*PI*(46*u+18*(1-exp(-u*26))/26))*exp(-u*21)*min(1.,u*300)*(k?.42:.62),0);}}
  // breath in / out, on the same clock as the chest movement
  {BP f,g;for(int i=0;i<SR*3;i++){double t=i/(double)SR,s=sin(t*4.4),e=pow(fabs(cos(t*4.4)),1.6);double x=rn();add(i,(f.op(x,s>0?1500:900,.5)+g.op(x,s>0?3200:2100,.7)*.5)*e*.050*(1-sm(t,2.75,2.95)),0);}}
  // starting gun at 3.0 s, with stadium echoes
  for(int e=0;e<5;e++){BP f;int s=(3.0+e*.17+(e>1)*.07)*SR;double g=e?.24*pow(.55,e-1):1;for(int i=0;i<SR*.6;i++){double u=i/(double)SR;double x=rn()*exp(-u*(e?16:34));add(s+i,g*(e?f.op(x,900,.8):x*.75+.6*sin(2*PI*72*u)*exp(-u*15)),e?(e%2?.6:-.6):0);}}
  // footfalls: when the ball of the hero's foot stops on the track
  if(FILE*q=fopen("../sequence.txt","r")){int fr,m;double fps;if(fscanf(q,"%d %d %lf",&fr,&m,&fps)==3){vector<double> px[2],pz[2];for(int i=0;i<fr;i++){vector<double> w(10+56*m);for(auto&x:w)if(fscanf(q,"%lf",&x)!=1)return 1;for(int l=0;l<2;l++){px[l].push_back(w[10+3*(7+4*l)]);pz[l].push_back(w[10+3*(7+4*l)+2]);}}
    int steps=0;for(int l=0;l<2;l++)for(int i=73;i<fr;i++){bool down=pz[l][i]<.04,was=pz[l][i-1]<.04;if(down&&!was){steps++;int s=(i-.5)/fps*SR;BP f;double g=i<168?.55:.42;for(int k=0;k<SR*.09;k++){double u=k/(double)SR;add(s+k,g*(f.op(rn(),1900,.6)*exp(-u*70)*.5+sin(2*PI*95*u)*exp(-u*48)*.5),l?.12:-.12);}}}printf("%d footsteps\n",steps);}fclose(q);}
  double pk=0;for(int i=0;i<N;i++){double t=i/(double)SR,f=sm(t,0,.3)*(1-sm(t,T-.55,T-.03));L[i]=tanh(L[i]*1.5*f);R[i]=tanh(R[i]*1.5*f);pk=max(pk,max(fabs(L[i]),fabs(R[i])));}
  FILE*f=fopen(n>1?a[1]:"out.wav","wb");uint32_t d=N*4,x;uint16_t h;fwrite("RIFF",1,4,f);x=36+d;fwrite(&x,4,1,f);fwrite("WAVEfmt ",1,8,f);x=16;fwrite(&x,4,1,f);h=1;fwrite(&h,2,1,f);h=2;fwrite(&h,2,1,f);x=SR;fwrite(&x,4,1,f);x=SR*4;fwrite(&x,4,1,f);h=4;fwrite(&h,2,1,f);h=16;fwrite(&h,2,1,f);fwrite("data",1,4,f);fwrite(&d,4,1,f);
  for(int i=0;i<N;i++){int16_t s[2]={(int16_t)(L[i]/pk*29000),(int16_t)(R[i]/pk*29000)};fwrite(s,2,2,f);}fclose(f); }
