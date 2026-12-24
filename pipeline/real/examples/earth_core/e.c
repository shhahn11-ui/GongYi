// tunnel through the Earth: relief-mapped shaft, unit = shaft radius, s = down
#include <math.h>
#include <string.h>
#include <stdlib.h>
#include <stdint.h>
typedef float F;typedef unsigned char u8;typedef struct{F x,y,z;}V;
#define PI2 6.2831853f
static inline V v3(F a,F b,F c){V r={a,b,c};return r;}
static inline V ad(V a,V b){return v3(a.x+b.x,a.y+b.y,a.z+b.z);}static inline V sb(V a,V b){return v3(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V mu(V a,F k){return v3(a.x*k,a.y*k,a.z*k);}static inline V mm(V a,V b){return v3(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline F dt(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline V nm(V a){return mu(a,1/sqrtf(dt(a,a)+1e-20f));}
static inline V mad(V a,V d,F t){return v3(a.x+d.x*t,a.y+d.y*t,a.z+d.z*t);}static inline V mixv(V a,V b,F t){return ad(mu(a,1-t),mu(b,t));}
static inline V refl(V d,V n){return mad(d,n,-2*dt(d,n));}
static inline F cl(F x,F a,F b){return x<a?a:x>b?b:x;}static inline F ss(F a,F b,F x){F t=cl((x-a)/(b-a),0,1);return t*t*(3-2*t);}
static inline F mn(F a,F b){return a<b?a:b;}static inline F mx(F a,F b){return a>b?a:b;}
static inline uint32_t hh(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static inline F h3(int i,int j,int k){return hh((uint32_t)i*73856093u^(uint32_t)j*19349663u^(uint32_t)k*83492791u)*(1.f/4294967296.f);}
static F n3(V p){F fx=floorf(p.x),fy=floorf(p.y),fz=floorf(p.z);int i=fx,j=fy,k=fz;F x=p.x-fx,y=p.y-fy,z=p.z-fz;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);
#define Q(a,b,c) h3(i+a,j+b,k+c)
 return ((Q(0,0,0)*(1-x)+Q(1,0,0)*x)*(1-y)+(Q(0,1,0)*(1-x)+Q(1,1,0)*x)*y)*(1-z)+((Q(0,0,1)*(1-x)+Q(1,0,1)*x)*(1-y)+(Q(0,1,1)*(1-x)+Q(1,1,1)*x)*y)*z;}
#define NL 9
#define NM 7
#define TW 4096
#define SM 79.f
#define RB 8.f
typedef struct{const u8*m[NM];int H;F amp;int su;F sv;F end;int mat;}Ly; // mat 0 rock 1 gem 2 molten 3 metal
static Ly L[NL];
void setl(int i,const u8*d,int H,F amp,int su,F sv,F end,int mat){L[i].H=H;L[i].amp=amp;L[i].su=su;L[i].sv=sv;L[i].end=end;L[i].mat=mat;size_t o=0;for(int k=0;k<NM;k++){L[i].m[k]=d+o;o+=(size_t)(H>>k)*(TW>>k)*8;}}
#define NT 1024
#define TS 8.f
static F TR[NT],TK[NT];static V TA[NT],TG[NT];static F TF[NT];
void settab(const F*r,const F*k,const F*a,const F*g,const F*f){for(int i=0;i<NT;i++){TR[i]=r[i];TK[i]=k[i];TA[i]=v3(a[3*i],a[3*i+1],a[3*i+2]);TG[i]=v3(g[3*i],g[3*i+1],g[3*i+2]);TF[i]=f[i];}}
static inline F fo(F s){return s>SM?2*SM-s:s;}
static inline F lt(const F*T,F s){F x=cl(s*TS,0,NT-1.01f);int i=x;x-=i;return T[i]*(1-x)+T[i+1]*x;}
static inline V lv(const V*T,F s){F x=cl(s*TS,0,NT-1.01f);int i=x;x-=i;return mixv(T[i],T[i+1],x);}
static V CAM,LP;static F TM,LI,SUNK,FL1,FL2,FW;static V LC;
static inline F Rin(F fs){F a=9-(SM-fs)*(SM-fs);return mx(1.f,a>0?sqrtf(a):0);}
// smooth thermal colour of the walls
static inline F at2(F y,F x){F ax=fabsf(x),ay=fabsf(y),a=mn(ax,ay)/(mx(ax,ay)+1e-12f),s=a*a,r=((-.0464964749f*s+.15931422f)*s-.327622764f)*s*a+a;if(ay>ax)r=1.57079637f-r;if(x<0)r=3.14159274f-r;return y<0?-r:r;}
static inline F tapH(const Ly*l,F u,F v,int k){int w=TW>>k,h=l->H>>k;F sc=1.f/(1<<k);u=u*sc-.5f;v=v*sc-.5f;F fu=floorf(u),fv=floorf(v);int i=(int)fu&(w-1),j=(int)fv%h;if(j<0)j+=h;u-=fu;v-=fv;int i1=(i+1)&(w-1),j1=j+1==h?0:j+1;
 const u8*a=l->m[k]+((size_t)j*w)*8,*b=l->m[k]+((size_t)j1*w)*8;
#define HH(p,i) (F)(*(const uint16_t*)((p)+(size_t)(i)*8))
 return ((HH(a,i)*(1-u)+HH(a,i1)*u)*(1-v)+(HH(b,i)*(1-u)+HH(b,i1)*u)*v)*(1.f/65535);}
static inline void tapC(const Ly*l,F u,F v,int k,F*o){int w=TW>>k,h=l->H>>k;F sc=1.f/(1<<k);u=u*sc-.5f;v=v*sc-.5f;F fu=floorf(u),fv=floorf(v);int i=(int)fu&(w-1),j=(int)fv%h;if(j<0)j+=h;u-=fu;v-=fv;int i1=(i+1)&(w-1),j1=j+1==h?0:j+1;
 const u8*a=l->m[k]+(size_t)j*w*8+2,*b=l->m[k]+(size_t)j1*w*8+2;i*=8;i1*=8;F A=(1-u)*(1-v),B=u*(1-v),C=(1-u)*v,D=u*v;for(int m=0;m<6;m++)o[m]=(a[i+m]*A+a[i1+m]*B+b[i+m]*C+b[i1+m]*D)*(1.f/255);}
static inline void uv(const Ly*l,F th,F fs,F*u,F*v){*u=th*(TW/PI2)*l->su;*v=fs*(TW/PI2)*l->sv;}
static inline F jag(F th,F e){return .16f*sinf(th*3+e)+.10f*sinf(th*7+e*2.3f)+.05f*sinf(th*17+e*3.1f);}
static inline int pick(F th,F fs,int in,F*w){ // layer and blend to next
 int i=0;if(in){*w=0;return 8;}while(i<NL-2&&fs>L[i].end+.6f)i++;*w=0;if(i<NL-2){F e=L[i].end+jag(th,L[i].end);*w=ss(-.10f,.10f,fs-e);}return i;}
static inline F Hs(F th,F fs,F s,int in,int k){F w,u,v;int i=pick(th,fs,in,&w);F h=0;(void)s;
 if(L[i].mat==2){uv(L+i,th+TM*.03f,fs+TM*.55f,&u,&v);F a=tapH(L+i,u,v,k);uv(L+i,th*1.f-TM*.02f+2,fs*1.3f-TM*.3f,&u,&v);return (a*.6f+.4f*tapH(L+i,u,v,k))*L[i].amp*(1-w);}
 if(w<1){uv(L+i,th,fs,&u,&v);h+=(1-w)*L[i].amp*tapH(L+i,u,v,k);}
 if(w>0&&L[i+1].mat!=2){uv(L+i+1,th,fs,&u,&v);h+=w*L[i+1].amp*tapH(L+i+1,u,v,k);}return h;}
static F AMX=.57f;
static inline F Rs(F fs,int in){return in?Rin(fs):lt(TR,fs);}
typedef struct{V al;F gl,ao,em;int mat;F gem;}Mt;
static V ecol(F e,int mat,F fs){e=cl(e,0,1);if(mat==2){F a=e*e;return mu(v3(1.f,.085f+.50f*a*e,.008f+.16f*a*a),.05f+3.4f*a*a);}if(mat==3)return mu(v3(1.f,.36f+.20f*e,.07f+.10f*e),3.6f*e*e);F k=ss(41.5f,47.5f,fs);return mu(v3(1.f,.20f+.18f*e,.03f+.05f*e),e*e*7*k);}
static Mt mat(F th,F fs,int in,int k,F ju,F jv){F w,u,v,c[6];int i=pick(th,fs,in,&w);Mt m;memset(&m,0,sizeof m);F W[2]={1-w,w};F bw=-1;
 for(int q=0;q<2;q++){if(W[q]<=.002f)continue;const Ly*l=L+i+q;if(l->mat==2){uv(l,th+TM*.03f,fs+TM*.55f,&u,&v);tapC(l,u+ju,v+jv,k,c);F e=c[5];uv(l,th-TM*.02f+2,fs*1.3f-TM*.3f,&u,&v);F d[6];tapC(l,u,v,k,d);c[5]=e*.6f+d[5]*.4f;c[4]=1;}else{uv(l,th,fs,&u,&v);tapC(l,u+ju,v+jv,k,c);}
  m.al=ad(m.al,mu(v3(c[0]*c[0],c[1]*c[1],c[2]*c[2]),W[q]));m.gl+=c[3]*W[q];m.ao+=c[4]*W[q];m.em+=c[5]*W[q];if(l->mat==1)m.gem+=W[q]*ss(.62f,.80f,c[3]);if(W[q]>bw){bw=W[q];m.mat=l->mat;}if(l->mat==1&&q==0){F y=.3f*m.al.x+.6f*m.al.y+.1f*m.al.z;m.al=mixv(m.al,v3(y,y,y),.13f);}if(l->mat==3)m.al=mu(m.al,1-.55f*W[q]);}
 return m;}
static V light(V p,F fs){V d=sb(LP,p);F r2=dt(d,d);return ad(mu(LC,LI/(.5f+r2)),ad(lv(TA,fs),mu(lv(TG,fs),.35f)));}
// what a reflected / refracted ray sees: plain cylinder wall
static V env(V p,V d,int in,int k){F r2=p.x*p.x+p.y*p.y,a=d.x*d.x+d.y*d.y+1e-9f,b=p.x*d.x+p.y*d.y;F fs=fo(p.z),R=Rs(cl(fs,.05f,SM),in)*.97f;F t=(-b+sqrtf(mx(0,b*b-a*(r2-R*R))))/a;F far=0;if(t>9*R){far=1-9*R/t;t=9*R;}
 V q=mad(p,d,t);F f2=fo(q.z);V o;if(q.z<0){V s=nm(d);F su=mx(0,dt(s,v3(-.45f,-.40f,-.80f)));o=mu(v3(.5f,.75f,1.15f),1.2f);o=ad(o,mu(v3(1,.85f,.6f),6*powf(su,40)));return mu(o,SUNK);}
 int in2=in&&fabsf(q.z-SM)<RB-.1f;Mt m=mat(at2(q.y,q.x),f2,in2,k,0,0);o=ad(mm(m.al,light(q,f2)),ecol(m.em,m.mat,f2));F sg=d.z>0?1:-1;V g=lv(TG,cl(fo(p.z+sg*8*R),0,SM));return mixv(o,mu(g,d.z>0?1.1f:.35f),far*.9f);}
static inline F ggx(F nh,F r){F a=r*r;a*=a;F d=nh*nh*(a-1)+1;return a/(3.1416f*d*d+1e-7f);}
typedef struct{V c;F z;}Hit;
static V shade(V p,V d,V n,Mt m,F fs,int in,F sh,F z,int k,F th,F gR){
 V v=mu(d,-1);F nv=mx(.03f,dt(n,v));V l=sb(LP,p);F r2=dt(l,l);l=mu(l,1/sqrtf(r2));V Li=mu(LC,LI/(.5f+r2)*sh);F nl=mx(0,dt(n,l));V h=nm(ad(l,v));F nh=mx(0,dt(n,h));F ro=cl(1-m.gl,.10f,.95f);
 V A=lv(TA,fs),G=lv(TG,fs);F up=n.z*.5f+.5f;V amb=mu(ad(A,mu(G,.15f+.85f*up*up)),m.ao);V sun=v3(0,0,0),sp=v3(0,0,0);
 if(SUNK>0&&fs<4){V sd=v3(-.402f,-.42f,-.814f);sd=nm(sd);F tt=p.z/-sd.z;F qx=p.x+sd.x*tt,qy=p.y+sd.y*tt;F lit=ss(1.0f,.93f,sqrtf(qx*qx+qy*qy));F s1=mx(0,dt(n,sd))*lit*SUNK;sun=mu(v3(5.6f,4.7f,3.5f),s1);V h2=nm(ad(sd,v));sp=mu(v3(5.6f,4.7f,3.5f),lit*SUNK*mx(0,dt(n,sd))*ggx(mx(0,dt(n,h2)),ro)*.04f);}
 V o;F F0=.04f;
 if(m.mat==2){F fr=.25f+.75f*powf(1-nv,4);o=ecol(m.em,2,fs);o=mu(o,.75f+.5f*nv);V e=env(p,refl(d,n),in,3);o=ad(o,mu(e,.35f*fr));o=ad(o,mm(v3(1,.8f,.6f),mu(Li,ggx(nh,.25f)*nl*.15f)));return o;}
 if(m.mat==3){V F_=mixv(m.al,v3(1,1,1),powf(1-nv,5));V e=env(p,refl(d,n),in,2);o=mm(F_,ad(mu(e,.95f*m.ao+.05f),mu(Li,nl*(ggx(nh,.28f)*.30f+.25f))));o=ad(o,mu(mm(m.al,amb),.35f));return ad(o,ecol(m.em,3,fs));}
 V dif=ad(mu(Li,nl*(.35f+.65f*m.ao)),ad(amb,sun));o=ad(mm(m.al,dif),sp);
 {F sg=ggx(nh,ro)*.25f/(mx(nv,.2f))*nl*F0;o=ad(o,mu(Li,sg*3));F fr=(F0+(1-F0)*powf(1-nv,5))*m.gl;if(fr>.012f)o=ad(o,mu(env(p,refl(d,n),in,4),fr*m.ao));}
 if(m.gem>0){ // translucent crystal: refraction to an inner facet, internal reflection, absorption
  F eta=1/1.7f,c1=nv,c2=sqrtf(mx(0,1-eta*eta*(1-c1*c1)));V rd=nm(ad(mu(d,eta),mu(n,eta*c1-c2)));V q=mad(p,rd,.13f);F t2=at2(q.y,q.x);F f2=fo(q.z);F e_=.03f;int kk=k<3?3:k;
  (void)t2;(void)e_;(void)kk;(void)gR;int qa=(int)floorf(n.x*5+.5f),qb=(int)floorf(n.y*5+.5f),qc=(int)floorf(n.z*5+.5f);V n2=nm(ad(mu(n,-.9f),mu(v3(h3(qa,qb,qc)-.5f,h3(qb,qc,qa+9)-.5f,h3(qc,qa,qb+5)-.5f),1.5f)));V r2_=refl(rd,n2);
  V e1=env(q,r2_,in,2);V e2=env(q,nm(ad(rd,mu(n2,-.5f))),in,3);V tint=v3(powf(m.al.x+.02f,.55f),powf(m.al.y+.02f,.55f),powf(m.al.z+.02f,.55f));F dia=ss(.45f,.7f,mn(m.al.x,mn(m.al.y,m.al.z)));F spk;{V a=mad(mu(r2_,2.6f),q,.9f);V b_=mad(mu(rd,3.4f),n2,1.7f);F h1=h3(floorf(a.x),floorf(a.y),floorf(a.z)),h2=h3(floorf(b_.x+7),floorf(b_.y),floorf(b_.z));spk=.10f+1.5f*h1*h1*h1+1.1f*h2*h2*h2*h2;F cl_=n3(mu(q,9)),cr_=fabsf(n3(mad(mu(q,5),rd,2))-.5f);spk*=.55f+.9f*cl_;spk+=.9f*ss(.035f,.0f,cr_)*cl_;spk=spk*(1-dia)+dia*(.03f+.70f*spk*spk);}
  tint=mm(tint,mixv(v3(1,1,1),tint,1.3f*(1-spk*.4f)));V tr=mu(mm(tint,ad(mu(e1,1.5f),mu(e2,.8f))),spk*1.25f);
  V l2=sb(LP,q);F rr=dt(l2,l2);F g2=mx(0,dt(nm(l2),r2_));tr=ad(tr,mm(tint,mu(LC,LI/(.5f+rr)*(powf(g2,24)*2.6f+.17f*spk))));tr=ad(tr,mm(tint,mu(ad(A,G),.62f*spk)));
  F f0=.09f,fr=f0+(1-f0)*powf(1-nv,5);V rf=env(p,refl(d,n),in,2);F hs=ggx(nh,.16f)*nl;V g=ad(mu(tr,(1-fr)*(.35f+.65f*m.ao)),ad(mu(rf,fr),mu(Li,hs*.16f)));o=mixv(o,g,m.gem*.94f);}
 return ad(o,ecol(m.em*(m.mat==0),0,fs));}
static inline int lod(F t,F R){F fp=t*FW/R*(TW/PI2);int k=0;while(fp>1.35f&&k<NM-1){fp*=.5f;k++;}return k;}
// march shaft; returns t or -1
static F march(V o,V d,F t,F tm,int*in,int*kk){F a=0;V p;F pd=1,pt=t*.85f;for(int i=0;i<260;i++){p=mad(o,d,t);if(t>tm)return -1;F fs=fo(p.z);if(fs<0){return -2;}int I=*in;if(I&&fabsf(p.z-SM)>=RB-.06f){*in=I=0;}
  F r=sqrtf(p.x*p.x+p.y*p.y)+1e-6f,R=Rs(fs,I),K=I?(fabsf(SM-fs)<3.3f?1.2f:0):lt(TK,fs);F vr=(p.x*d.x+p.y*d.y)/r;F g=R-AMX*mn(R,I?1:2.2f)-r;F base=mx(vr,0)+K*fabsf(d.z)+1e-3f;
  if(g>.02f){F st,Q=R-AMX*mn(R,I?1:2.2f);F aa=d.x*d.x+d.y*d.y+1e-9f,bb=p.x*d.x+p.y*d.y;if(K>0){st=g/(sqrtf(aa)+K*fabsf(d.z)+1e-3f);}else{st=(-bb+sqrtf(mx(0,bb*bb-aa*(r*r-Q*Q))))/aa+.004f;F lim=3.f/(fabsf(d.z)+.01f);st=mn(st,lim);}pt=t;pd=1;t+=mx(st,.004f);continue;}
  int k=lod(t,R);F sc=mn(R,I?1:2.2f);F D=R-sc*Hs(at2(p.y,p.x),fs,p.z,I,k)-r;
  if(D<.0005f*(1+t)){if(D<0){F lo=pt,hi=t,dl=pd,dh=D;for(int j=0;j<6;j++){F q=lo+(hi-lo)*cl(dl/(dl-dh),.1f,.9f);p=mad(o,d,q);fs=fo(p.z);r=sqrtf(p.x*p.x+p.y*p.y);F e=Rs(fs,I)-sc*Hs(at2(p.y,p.x),fs,p.z,I,k)-r;if(e>0){lo=q;dl=e;}else{hi=q;dh=e;}}t=(lo+hi)*.5f;}*kk=k;return t;}
  pt=t;pd=D;t+=mx(D/(sqrtf(d.x*d.x+d.y*d.y)+K*fabsf(d.z)+.30f+.75f*ss(9,1.5f,t)),.0012f*(1+t));}
 *kk=lod(t,1);(void)a;return t;}
static V wnorm(V p,F fs,int in,int k,F th,F wd){F R=Rs(fs,in),sc=mn(R,in?1:2.2f);F r=sqrtf(p.x*p.x+p.y*p.y)+1e-6f;const Ly*l;F w;int i=pick(th,fs,in,&w);l=L+i+(w>.5f);F du=(1<<k)*wd*PI2/TW/l->su,ds=(1<<k)*wd*PI2/TW/l->sv;
 F ht=(Hs(th+du,fs,0,in,k)-Hs(th-du,fs,0,in,k))*sc/(2*du*r),hs=(Hs(th,fs+ds,0,in,k)-Hs(th,fs-ds,0,in,k))*sc/(2*ds);F Rp=(Rs(fs+.06f,in)-Rs(fs-.06f,in))/.12f;
 if(l->mat==0&&k<=1&&wd<2){F u,v;uv(l,th,fs,&u,&v);u=u*5+17;v=v*5;F e=2;F g=.012f*sc*l->amp*650/ (2*e);ht+=(tapH(l,u+e,v,1)-tapH(l,u-e,v,1))*g*2;hs+=(tapH(l,u,v+e,1)-tapH(l,u,v-e,1))*g*2;}
 F c=cosf(th),s=sinf(th);F gs=hs-Rp;if(p.z>SM)gs=-gs;return nm(v3(-c+ht*s,-s-ht*c,-gs));}
static F shad(V p,V n,int in,int k){V l=sb(LP,p);F D=sqrtf(dt(l,l));if(D>9)return 1;l=mu(l,1/D);F s=1;F m=mn(D,1.1f);for(int i=1;i<=9;i++){F t=m*i*i/81.f;V q=mad(mad(p,n,.014f+.004f*D),l,t);F fs=fo(q.z);if(fs<0)break;F r=sqrtf(q.x*q.x+q.y*q.y),R=Rs(fs,in);if(R-r>AMX*mn(R,2.2f))break;F e=R-mn(R,in?1:2.2f)*Hs(at2(q.y,q.x),fs,0,in,k)-r;s=mn(s,1+e*14/(t*4+.15f));if(s<=0)return 0;}return s;}
// ---- drill pipe
static F PX=.60f,PY=.52f,PE=14.f;
static F bit(V q){F r=sqrtf(q.x*q.x+q.y*q.y);F b=mx(r-.085f-.02f*ss(-.22f,-.05f,q.z),fabsf(q.z+.16f)-.13f);F a=at2(q.y,q.x);a=a-floorf(a/2.0944f+.5f)*2.0944f;V c=v3(r*cosf(a)-.062f,r*sinf(a),q.z-.02f);F R=.072f;F l=sqrtf(dt(c,c));F tt=.010f*mx(0,sinf(at2(c.y,c.x)*9)*sinf(c.z*95));return mn(b,(l-R-tt)*.7f);}
static F pipe(V o,V d,V*n,F*spec){F best=1e9;V c=v3(o.x-PX,o.y-PY,0);F a=d.x*d.x+d.y*d.y+1e-12f,b=c.x*d.x+c.y*d.y;for(int q=0;q<2;q++){F R=q?.074f:.055f;F cc=c.x*c.x+c.y*c.y-R*R,D=b*b-a*cc;if(D<=0)continue;F t=(-b-sqrtf(D))/a;if(t<=0)continue;F s=o.z+d.z*t;if(s<.0f||s>PE-.25f)continue;if(q){F f=s/1.15f;f=(f-floorf(f))*1.15f;if(f>.20f)continue;}if(t<best){best=t;*n=mu(v3(c.x+d.x*t,c.y+d.y*t,0),1/R);if(q){F f=s/1.15f;f=(f-floorf(f))*1.15f;if(f<.012f)n->z=-.8f;*n=nm(*n);}}}
 if(1){V C=v3(PX,PY,PE);V oc=sb(o,C);F bb=dt(oc,d),q=dt(oc,oc)-.34f*.34f,D=bb*bb-q;if(D>0){F t=mx(0,-bb-sqrtf(D)),te=-bb+sqrtf(D);for(int i=0;i<60&&t<te;i++){V p=sb(mad(o,d,t),C);F e=bit(p);if(e<.0012f){if(t<best){best=t;F h=.003f;*n=nm(v3(bit(v3(p.x+h,p.y,p.z))-e,bit(v3(p.x,p.y+h,p.z))-e,bit(v3(p.x,p.y,p.z+h))-e));}break;}t+=e;}}}
 *spec=1;return best;}
// ---- floating stones in the centre
#define NR 120
static struct{V c;F r;int n;V pl[14];F pd[14];int ty;V col;}K[NR];static int NK=0;
void setrocks(const F*q,int n){NK=n;for(int i=0;i<n;i++){const F*a=q+64*i;K[i].c=v3(a[0],a[1],a[2]);K[i].r=a[3];K[i].n=a[4];K[i].ty=a[5];K[i].col=v3(a[6],a[7],a[8]);for(int j=0;j<K[i].n;j++){K[i].pl[j]=v3(a[9+4*j],a[10+4*j],a[11+4*j]);K[i].pd[j]=a[12+4*j];}}}
static F rocks(V o,V d,F tm,V*n,int*id){F best=tm;for(int i=0;i<NK;i++){V oc=sb(o,K[i].c);F b=dt(oc,d),q=dt(oc,oc)-K[i].r*K[i].r,D=b*b-q;if(D<=0||(-b+sqrtf(D))<0||-b-sqrtf(D)>best)continue;F t0=0,t1=1e9;int f=-1;for(int j=0;j<K[i].n;j++){F dn=dt(d,K[i].pl[j]),e=K[i].pd[j]-dt(oc,K[i].pl[j]);if(fabsf(dn)<1e-7f){if(e<0){t1=-1;break;}continue;}F t=e/dn;if(dn<0){if(t>t0){t0=t;f=j;}}else if(t<t1)t1=t;}if(f>=0&&t0<t1&&t0<best){best=t0;*n=K[i].pl[f];*id=i;}}return best;}
static V rockc(V p,V d,V n,int i){V q=mu(sb(p,K[i].c),1/K[i].r);F a=n3(ad(mu(q,5),v3(i*7,3,1))),b=n3(ad(mu(q,17),v3(i,9,4))),c=n3(ad(mu(q,47),v3(i,2,8)));V bn=v3(b-.5f,c-.5f,n3(ad(mu(q,33),v3(1,i,8)))-.5f);n=nm(mad(n,bn,K[i].ty==0?.55f:.12f));Mt m;memset(&m,0,sizeof m);m.al=mu(K[i].col,.55f+.5f*a+.45f*b*(K[i].ty==0));m.ao=.9f;m.gl=K[i].ty?.88f:.35f;m.mat=K[i].ty==2?3:0;m.gem=K[i].ty==1;F fs=fo(p.z);
 V o=shade(p,d,n,m,fs,1,1,1,2,at2(p.y,p.x),1);V L2=nm(v3(-.5f,-.7f,.4f));o=ad(o,mm(m.al,mu(v3(2.2f,1.5f,.8f),mx(0,dt(n,L2))*(K[i].ty==2?.3f:1))));return o;}
static V fogc(V c,F t,V o,V d){F fs0=fo(o.z);F S=0;V in=v3(0,0,0);F T=1;int N=5;F st=mn(t,40)/N;for(int i=0;i<N;i++){F z=o.z+d.z*st*(i+.5f);F f=cl(fo(z),0,SM);F sg=lt(TF,f);F a=expf(-sg*st);V g=ad(mu(lv(TG,f),.55f),mu(lv(TA,f),.35f));V q=sb(mad(o,d,st*(i+.5f)),LP);g=ad(g,mu(LC,LI*.045f/(.6f+dt(q,q))));in=ad(in,mu(g,T*(1-a)));T*=a;}(void)S;(void)fs0;return ad(mu(c,T),in);}
static V trace(V o,V d,F*z,F*al,F pre,int only){F t=.02f;*al=1;if(o.z<0){if(d.z<=0){*al=0;return v3(0,0,0);}t=-o.z/d.z;V p=mad(o,d,t);F r=sqrtf(p.x*p.x+p.y*p.y);if(r>.985f){*al=0;*z=1e6;return v3(0,0,0);}t+=1e-3f;}
 F tb=1e9;int in=fabsf(o.z-SM)<RB-.06f&&sqrtf(o.x*o.x+o.y*o.y)<3.f&&(1);V C=v3(0,0,SM);
 if(!in&&o.z<SM){V oc=sb(o,C);F b=dt(oc,d),D=b*b-(dt(oc,oc)-RB*RB);if(D>0){tb=-b-sqrtf(D);}}
 F bm=tb;int k=0,I=in;V n;F spc;F tp=1e9;V pn=v3(0,0,1);if(o.z<PE+.4f)tp=pipe(o,d,&pn,&spc);
 t=mx(t,pre);F th=march(o,d,t,mn(bm,mn(tp,400)),&I,&k);V c;if(only){*z=th>0?th:-1;return v3(0,0,0);}
 if(th==-1&&tp<bm){V p=mad(o,d,tp);F fs=mx(.0f,p.z);F a=n3(v3(p.x*30,p.y*30,p.z*4)),b=n3(v3(p.x*90,p.y*90,p.z*40));Mt m;memset(&m,0,sizeof m);m.al=mixv(v3(.20f,.20f,.21f),v3(.26f,.105f,.045f),ss(.35f,.7f,a*.7f+b*.4f));m.ao=.8f;m.gl=.55f-.25f*a;pn=nm(ad(pn,v3((b-.5f)*.25f,(a-.5f)*.25f,(b-.5f)*.2f)));c=shade(p,d,pn,m,fs,0,1,tp,2,0,1);*z=tp;return fogc(c,tp,o,d);}
 if(th==-1&&bm<1e8f){ // inner core ball
  V p=mad(o,d,bm);F r=sqrtf(p.x*p.x+p.y*p.y);if(r<1.0f){I=1;in=1;th=march(o,d,bm+.12f,400,&I,&k);t=0;}
  else{F A=.42f;F tt=bm,dl=0,pt=bm;int hit=0;F tE=bm+3;V oc=sb(o,C);{F b=dt(oc,d),D=b*b-(dt(oc,oc)-(RB-A)*(RB-A));if(D>0)tE=-b-sqrtf(D);else tE=-2*dt(oc,d)-bm;}
   F fp=bm*FW*(TW/PI2)*.30f;k=0;while(fp>1.3f&&k<NM-1){fp*=.5f;k++;}F pD=1;F uu=0,vv=0;const Ly*l=L+8;
#define BUV(q) {F rr_=sqrtf((q).x*(q).x+(q).y*(q).y);uu=at2((q).y,(q).x)*(TW/PI2)*3;vv=at2(rr_,-(q).z)*RB*(TW/PI2)*.40f;}
   for(int i=0;i<=26;i++){tt=bm+(tE-bm)*i/26.f;V q=mad(oc,d,tt);F R=sqrtf(dt(q,q));BUV(q);F D=R-(RB-A)-A*tapH(l,uu,vv,k);if(D<0){F f=pD/(pD-D);tt=pt+(tt-pt)*f;hit=1;break;}pD=D;pt=tt;}(void)dl;
   if(!hit&&tE>bm+2.9f){}
   if(hit){V q=mad(oc,d,tt);BUV(q);F R=sqrtf(dt(q,q));V nr=mu(q,1/R);F e=1.2f*(1<<k);F hu=(tapH(l,uu+e,vv,k)-tapH(l,uu-e,vv,k))*A/(2*e),hv=(tapH(l,uu,vv+e,k)-tapH(l,uu,vv-e,k))*A/(2*e);F rr=sqrtf(q.x*q.x+q.y*q.y)+1e-5f;V tu=v3(-q.y/rr,q.x/rr,0);V tv=v3(nr.y*tu.z-nr.z*tu.y,nr.z*tu.x-nr.x*tu.z,nr.x*tu.y-nr.y*tu.x);tv=mu(tv,-1);if(tv.z<0)tv=mu(tv,-1);
    F su=(TW/PI2)*3/rr,sv=(TW/PI2)*.40f;n=nm(sb(nr,ad(mu(tu,hu*su),mu(tv,hv*sv))));if(dt(n,d)>0)n=nm(mad(n,d,-1.05f*dt(n,d)));F c6[6];tapC(l,uu,vv,k,c6);Mt m;memset(&m,0,sizeof m);m.al=mu(v3(c6[0]*c6[0],c6[1]*c6[1],c6[2]*c6[2]),.6f);m.gl=c6[3];m.ao=c6[4];m.em=c6[5];m.mat=3;V P=mad(o,d,tt);
    V V_=mu(d,-1);F nv=mx(.03f,dt(n,V_));V rf=refl(d,n);V Q=v3(P.x,P.y,P.z);V e1=env(Q,rf,0,3);V F_=mixv(m.al,v3(1,1,1),powf(1-nv,5));V key=nm(v3(-.55f,-.65f,-.52f));F kd=mx(0,dt(n,key));V h=nm(ad(key,V_));c=mm(F_,ad(mu(e1,.42f*m.ao),mu(v3(5.f,3.6f,2.2f),kd*(.22f+.5f*ggx(mx(0,dt(n,h)),.32f)*.25f))));c=ad(c,mu(ecol(m.em*.8f,3,79),.55f));F rim=powf(1-mx(0,dt(nr,V_)),3);c=ad(c,mu(v3(3.f,1.2f,.3f),rim*.22f));*z=tt;return fogc(c,tt,o,d);}
   I=0;th=march(o,d,bm,400,&I,&k);}}
 F tr=th>0?th:400;int id=-1;V rn;if(NK&&fabsf(o.z-SM)<12){F q=rocks(o,d,tr,&rn,&id);if(id>=0){V p=mad(o,d,q);c=rockc(p,d,rn,id);*z=q;return fogc(c,q,o,d);}}
 if(th==-2||th<0){*z=400;c=mixv(mu(lv(TG,20),1),v3(3.4f,1.7f,.62f),ss(43,59,o.z));c=mixv(c,v3(1.2f,3.2f,3.8f),ss(SM+1,SM+14,o.z));return fogc(c,60,o,d);}
 V p=mad(o,d,th);F fs=fo(p.z),a=at2(p.y,p.x);{F w_;int i_=pick(a,fs,I,&w_);int mt=L[i_+(w_>.5f)].mat;n=wnorm(p,fs,I,k,a,mt==1||mt==3?2.6f:1.1f);}{F q=fabsf(n.x*p.x+n.y*p.y)/sqrtf(p.x*p.x+p.y*p.y);F sq=ss(.55f,.15f,q);if(sq>0){V n2=wnorm(p,fs,I,mn(k+2,NM-1),a,1.6f);n=nm(mixv(n,n2,sq));}}if(dt(n,d)>0)n=nm(mad(n,d,-1.02f*dt(n,d)));F nr_=fabsf(n.x*p.x+n.y*p.y)/sqrtf(p.x*p.x+p.y*p.y);F sp=ss(.50f,.08f,nr_);Mt m=mat(a,fs,I,(int)mn(NM-1,k+1.6f*sp),0,0);if(m.mat==0)m.em*=1-.93f*sp;if(m.mat==0&&m.gem<.5f){F ft=ss(9,3,th);if(ft>0){F g1=n3(mu(p,38)),g2=n3(mu(p,110)),g3=n3(mu(p,17)),g4=n3(ad(mu(p,110),v3(9.3f,4.1f,2.7f)));F am=(.25f+.75f*sp)*ft;m.al=mu(m.al,1+am*(1.1f*(g1-.5f)+.8f*(g2-.5f)+.8f*(g3-.5f)));n=nm(mad(n,v3(g2-.5f,g4-.5f,g1-.5f),0.45f*am));}}F sh=th<7?shad(p,n,I,k<1?1:k):1;c=shade(p,d,n,m,fs,I,sh,th,k,a,Rs(fs,I));if(o.z>58&&o.z<96)c=mixv(c,v3(3.4f,1.7f,.62f),ss(13,34,th)*ss(56,72,o.z)*ss(96,88,o.z));*z=th;return fogc(c,th,o,d);}
static int EXTRA=2;void setx(int n){EXTRA=n;}
static inline F lum(const F*p){F l=.3f*p[0]+.6f*p[1]+.1f*p[2];return l/(l+.35f);}
// cam: x y s, lookx looky, roll; g: time lampI sunk ; out rgb, depth, alpha
void frame(F*out,F*zb,F*al,int w,int h,int y0,int y1,F f,const F*c,F jx,F jy){V o=v3(c[0],c[1],c[2]);CAM=o;TM=c[6];LI=c[7];SUNK=c[8];LP=v3(c[9],c[10],c[11]);LC=v3(c[12],c[13],c[14]);FW=1/f;
 V fw=nm(v3(c[3],c[4],1));V rt=nm(v3(fw.z,0,-fw.x));V dn=v3(fw.y*rt.z-fw.z*rt.y,fw.z*rt.x-fw.x*rt.z,fw.x*rt.y-fw.y*rt.x);F cr=cosf(c[5]),sr=sinf(c[5]);V a=ad(mu(rt,cr),mu(dn,sr)),b=ad(mu(rt,-sr),mu(dn,cr));
 const int B=6;int bw=w/B+2,bh=h/B+2;F*pr=malloc(bw*bh*4);for(int j=0;j<bh;j++)for(int i=0;i<bw;i++){F X=((i-.0f)*B-w*.5f)/f,Y=((j-.0f)*B-h*.5f)/f;V d=nm(ad(fw,ad(mu(a,X),mu(b,Y))));F z=-1,A=1;trace(o,d,&z,&A,0,1);pr[j*bw+i]=A>0?z:-1;}
 for(int pass=0;pass<=(EXTRA>0);pass++){u8*mk=0;if(pass){mk=calloc(w*h,1);for(int j=1;j<h-1;j++)for(int i=1;i<w-1;i++){int k=j*w+i;F l=lum(out+3*k),m=0;int nb[4]={k-1,k+1,k-w,k+w};for(int q=0;q<4;q++){F e=fabsf(lum(out+3*nb[q])-l);if(e>m)m=e;}mk[k]=m>.045f;}}
for(int j=y0;j<y1;j++)for(int i=0;i<w;i++){int k0=j*w+i;if(pass&&!mk[k0])continue;for(int e=0;e<(pass?EXTRA:1);e++){F ox=pass?(e?.36f:-.36f):0,oy=pass?(e?-.22f:.22f):0;F X=(i+.5f+jx+ox-w*.5f)/f,Y=(j+.5f+jy+oy-h*.5f)/f;V d=nm(ad(fw,ad(mu(a,X),mu(b,Y))));F z=400,A=1;F m=1e9;int bi=i/B,bj=j/B;for(int q=-1;q<=2;q++)for(int r=-1;r<=2;r++){int x=bi+r,y=bj+q;if(x<0||y<0||x>=bw||y>=bh)continue;F v=pr[y*bw+x];if(v<m)m=v;}m=m>0?m*.90f-.08f:0;V q=trace(o,d,&z,&A,m,0);int k=j*w+i;if(!pass){out[3*k]=q.x;out[3*k+1]=q.y;out[3*k+2]=q.z;zb[k]=z*dt(d,fw);al[k]=A;}else{F n=e+1;F Q[3]={q.x,q.y,q.z};for(int m=0;m<3;m++){F u=out[3*k+m],v=mx(Q[m],0);u=u/(1+u);v=v/(1+v);u=(u*n+v)/(n+1);out[3*k+m]=u/(1.0001f-u);}al[k]=(al[k]*n+A)/(n+1);}}}free(mk);}free(pr);}
