// 종이 띠·금속 삼각형망 렌더러: 2x2 표본 z버퍼 + 여러 방향 그림자 지도(열쇠빛 NK장, 하늘빛 NS장)로 부드러운 그림자·간접 어둠. 바닥=커팅 매트(식).
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct{float x,y,z;}V;
#define S static inline
S V v(float a,float b,float c){V r={a,b,c};return r;} S V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} S V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
S V mul(V a,float k){return v(a.x*k,a.y*k,a.z*k);} S V had(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);} S float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
S V crs(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);} S V nrm(V a){return mul(a,1/sqrtf(dot(a,a)+1e-20f));} S V mix(V a,V b,float t){return add(mul(a,1-t),mul(b,t));}
S float cl(float x,float a,float b){return x<a?a:x>b?b:x;} S float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);} S float mx(float a,float b){return a>b?a:b;} S float mn(float a,float b){return a<b?a:b;}
S float hsh(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*2147483647u*3u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffffff)/16777216.f;}
S float n2(float a,float b,int z){float fx=floorf(a),fy=floorf(b);int x=fx,y=fy;float u=a-fx,w=b-fy;u=u*u*(3-2*u);w=w*w*(3-2*w);float p=hsh(x,y,z),q=hsh(x+1,y,z),r=hsh(x,y+1,z),s=hsh(x+1,y+1,z);p+=(q-p)*u;r+=(s-r)*u;return p+(r-p)*w;}
#define NK 20
#define NS 26
#define SM 900
#define ND (NK+NS)
static float *sm;static V sd[ND],su[ND],sv[ND];static float SR;static V SC_;
static const float*P,*N,*A;static const int*T,*O;static int nt;static const float*M;static V LD,LC,AM;static int gridk;
static void rast(float*z,int*id,int W,int H,const float*q,int persp){ // q: 화면 x,y,깊이(원근이면 1/깊이, 클수록 가까움)
 for(int i=0;i<nt;i++){const float*a=q+T[i*3]*3,*b=q+T[i*3+1]*3,*c=q+T[i*3+2]*3;if(persp&&(a[2]<=0||b[2]<=0||c[2]<=0))continue;
  float ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);if(fabsf(ar)<1e-9f)continue;float ia=1/ar;
  int x0=ceilf(mx(mn(a[0],mn(b[0],c[0])),0)),x1=floorf(mn(mx(a[0],mx(b[0],c[0])),W-1)),y0=ceilf(mx(mn(a[1],mn(b[1],c[1])),0)),y1=floorf(mn(mx(a[1],mx(b[1],c[1])),H-1));
  float dx1=(c[1]-a[1])*ia,dx2=-(b[1]-a[1])*ia;
  for(int y=y0;y<=y1;y++){float u=((x0-a[0])*(c[1]-a[1])-(y-a[1])*(c[0]-a[0]))*ia,w=((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x0-a[0]))*ia;
   for(int x=x0;x<=x1;x++,u+=dx1,w+=dx2){if(u<-1e-5f||w<-1e-5f||u+w>1.00001f)continue;float d=a[2]+(b[2]-a[2])*u+(c[2]-a[2])*w;float*zz=z+(size_t)y*W+x;if(d>*zz){*zz=d;if(id)id[(size_t)y*W+x]=i;}}}}}
S float vis(int k,V p){V w=sub(p,SC_);float x=(dot(w,su[k])/SR*.5f+.5f)*SM,y=(dot(w,sv[k])/SR*.5f+.5f)*SM,d=dot(w,sd[k]);if(x<1||y<1||x>=SM-2||y>=SM-2)return 1;int X=x,Y=y;float u=x-X,t=y-Y;const float*s=sm+(size_t)k*SM*SM+Y*SM+X;float b=.0035f*SR;
 return ((s[0]<d+b)*(1-u)+(s[1]<d+b)*u)*(1-t)+((s[SM]<d+b)*(1-u)+(s[SM+1]<d+b)*u)*t;}
S float key(V p){float s=0;for(int k=0;k<NK;k++)s+=vis(k,p);return s/NK;}
S V sky(V p,V n){V s=v(0,0,0);float W=0;for(int k=NK;k<ND;k++){float c=dot(n,sd[k]);if(c<=0)continue;W+=c;V col=mix(v(1.0f,.93f,.85f),v(.80f,.95f,1.18f),cl(sd[k].x*.6f+.5f,0,1));s=add(s,mul(col,c*vis(k,p)));}return mul(s,1.f/(NS*.42f));}
static V env(V d){V c=mix(v(.10f,.12f,.13f),v(.50f,.55f,.62f),cl(d.y*.7f+.3f,0,1));float y=mx(d.y,.05f),a=d.x/y,b=d.z/y;float w=ss(-1.7f,-1.5f,a)*(1-ss(-.3f,-.1f,a))*ss(-1.6f,-1.4f,b)*(1-ss(.2f,.4f,b))*(d.y>.05f);return add(c,mul(v(1,.95f,.86f),3.f*w));}
S float ln(float x,float per,float w,float px){float f=fabsf(x/per-floorf(x/per+.5f))*per;float k=mx(px,w);return (1-ss(k-px*.7f,k+px*.7f,f))*mn(1,w/k*1.0f+.0f);}
S V bg(V d){float u=cl(d.y*1.6f+.35f,0,1);V c=mix(v(M[3],M[4],M[5]),v(M[6],M[7],M[8]),u);return mul(c,1.f-.25f*cl(d.x*d.x*2,0,1));}
static V ground(V p,V d,float t,float px){p.x+=M[11];float cx=p.x-M[11];float a=n2(p.x*1.1f,p.z*1.1f,1)*.6f+n2(p.x*4,p.z*4,2)*.4f,g=n2(p.x*55,p.z*55,3)*.5f+n2(p.x*120,p.z*120,4)*.5f;float fd=1-ss(.01f,.03f,px);
 V al=mul(v(M[0],M[1],M[2]),(.93f+.14f*a)*(1+(g-.5f)*.14f*fd));
 V n=nrm(v((g-.5f)*.12f*fd,1,(n2(p.x*70,p.z*70,14)-.5f)*.12f*fd));V q=v(cx,p.y+.004f,p.z);float sp=.30f+.85f*expf(-(cx*cx+p.z*p.z)*M[9]);
 V r=had(al,add(mul(LC,dot(n,LD)*key(q)*sp),mul(had(AM,sky(q,v(0,1,0))),.35f+.65f*sp)));return mix(r,bg(d),ss(M[12],M[13],t));}
// 재질표: mt[o*24]: 0 종류(0 종이 1 금속 2 무광) 1~3 색A 4~6 색B 7~9 색C 10 모드(0 A 1 좌우 A/B 2 가운데 3분의1만 C) 11 점선(0/1/3등분=2) 12 칠한 길이 13 칠 시작 14 이음매 표시
static const float*mt;
static V shade(int i,V o,V d,float f){ // 삼각형 i를 광선으로 다시 맞혀 색 계산
 const int*t=T+i*3;V a=v(P[t[0]*3],P[t[0]*3+1],P[t[0]*3+2]),b=v(P[t[1]*3],P[t[1]*3+1],P[t[1]*3+2]),c=v(P[t[2]*3],P[t[2]*3+1],P[t[2]*3+2]);V e1=sub(b,a),e2=sub(c,a),q=crs(d,e2);float det=dot(e1,q);if(fabsf(det)<1e-12f)det=1e-12f;V s=sub(o,a);float u=dot(s,q)/det;V r=crs(s,e1);float w=dot(d,r)/det,z=dot(e2,r)/det;u=cl(u,-.2f,1.2f);w=cl(w,-.2f,1.2f);
 V p=add(add(a,mul(e1,u)),mul(e2,w));float k=1-u-w;float at[4];for(int j=0;j<4;j++)at[j]=A[t[0]*4+j]*k+A[t[1]*4+j]*u+A[t[2]*4+j]*w;
 V n=nrm(add(add(mul(v(N[t[0]*3],N[t[0]*3+1],N[t[0]*3+2]),k),mul(v(N[t[1]*3],N[t[1]*3+1],N[t[1]*3+2]),u)),mul(v(N[t[2]*3],N[t[2]*3+1],N[t[2]*3+2]),w)));
 const float*m=mt+O[i]*24;V al=v(m[1],m[2],m[3]);int ty=m[0];float px=z/f;float gl=.03f;
 if(ty==0){float s_=at[0]/6.2831853f,tt=at[1];float kk=floorf(s_);s_-=kk;if(((int)kk)&1)tt=-tt;float pt=px/m[15];
  if(m[10]==1)al=mix(v(m[4],m[5],m[6]),al,ss(-pt*.7f,pt*.7f,tt));if(m[10]==2)al=mix(v(m[7],m[8],m[9]),al,ss(-pt*.7f,pt*.7f,fabsf(tt)-.33333f));
  if(m[12]>0){float g=at[2]-m[13];g-=floorf(g/12.5663706f)*12.5663706f;float e=ss(m[12]+.02f,m[12]-.02f,g);if(m[12]>=12.5663706f)e=1;else e*=ss(0,.02f,g);al=mix(al,v(m[7],m[8],m[9]),e*.93f);}
  if(m[11]>0){float x=m[11]==2?fabsf(tt)-.33333f:tt;float dw=.022f;float l=1-ss(dw-pt*.6f,dw+pt*.6f,fabsf(x));float g=s_*28;g=fabsf(g-floorf(g)-.5f);l*=1-ss(.27f,.30f,g);al=mix(al,v(.03f,.03f,.05f),l*.85f*m[16]);}
  if(m[14]>0){float g=mn(s_,1-s_)*6.2831853f;al=mix(al,v(.95f,.92f,.85f),(1-ss(.012f,.012f+px*1.4f,g))*m[14]);}
  float fb=n2(at[0]*60,at[1]*22,5)*.5f+n2(at[0]*150,at[1]*60,6)*.5f;float fd=1-ss(.006f,.02f,px);al=mul(al,1+(fb-.5f)*.16f*fd);}
 if(ty==3){float w=at[1]*9+n2(at[0]*.7f,at[1]*2,21)*1.6f;float g=n2(at[0]*3,w*4,22)*.6f+n2(at[0]*14,w*22,23)*.4f;float fd=1-ss(.006f,.03f,px);al=mix(al,v(m[4],m[5],m[6]),cl((g-.35f)*1.3f,0,1)*(.35f+.65f*fd));}
 if(dot(n,d)>0)n=sub(n,mul(d,1.02f*dot(n,d))),n=nrm(n);
 float nl=dot(n,LD);V q0=add(p,mul(n,.012f));V L;float s0=0;if(nl>0){s0=key(q0);L=mul(LC,nl*s0);}else if(ty==0){L=mul(had(LC,v(1,.8f,.7f)),-nl*.20f*key(sub(p,mul(n,.045f))));}else L=v(0,0,0);
 V sk=sky(q0,n);L=add(L,had(AM,add(sk,v(.10f,.10f,.10f))));V R=sub(d,mul(n,2*dot(n,d)));float fr=powf(1-mx(-dot(n,d),0),5);float av=cl((sk.x+sk.y+sk.z)*.4f,0,1);
 if(ty==1)return add(had(al,mul(env(R),.95f*(.35f+.65f*av))),mul(had(al,L),.40f));
 float hl=powf(mx(dot(R,LD),0),ty==2?90:14)*s0;return add(add(had(al,L),mul(env(R),(gl*.6f+.22f*fr)*av)),mul(LC,(ty==2?.35f:.030f)*hl));}
void frame(float*out,int W,int H,const float*c,const float*P_,const float*N_,const float*A_,int nv,const int*T_,const int*O_,int nt_,const float*mt_,const float*M_,const float*sc){
 P=P_;N=N_;A=A_;T=T_;O=O_;nt=nt_;mt=mt_;M=M_;SC_=v(sc[0],sc[1],sc[2]);SR=sc[3];LD=nrm(v(-.55f,1.f,-.10f+M[10]));LC=v(2.75f,2.45f,2.05f);AM=v(.62f,.66f,.72f);
 if(!sm)sm=malloc(sizeof(float)*ND*SM*SM);float*q=malloc(sizeof(float)*3*(nv+1));
 for(int k=0;k<ND;k++){V d;if(k<NK){float r=sqrtf((k+.5f)/NK)*.075f,a=k*2.39996f;V x=nrm(crs(LD,v(0,0,1))),y=crs(LD,x);d=nrm(add(LD,add(mul(x,r*cosf(a)),mul(y,r*sinf(a)))));}else{float y=1-(k-NK+.5f)/NS*1.25f,a=(k-NK)*2.39996f,r=sqrtf(1-y*y);d=v(r*cosf(a),y,r*sinf(a));}
  sd[k]=d;su[k]=nrm(crs(d,fabsf(d.y)<.9f?v(0,1,0):v(1,0,0)));sv[k]=crs(d,su[k]);float*z=sm+(size_t)k*SM*SM;for(int i=0;i<SM*SM;i++)z[i]=-1e9f;
  for(int i=0;i<nv;i++){V w=sub(v(P[i*3],P[i*3+1],P[i*3+2]),SC_);q[i*3]=(dot(w,su[k])/SR*.5f+.5f)*SM;q[i*3+1]=(dot(w,sv[k])/SR*.5f+.5f)*SM;q[i*3+2]=dot(w,d);}rast(z,0,SM,SM,q,0);
  if(d.y<0){for(int i=0;i<SM*SM;i++)if(z[i]<-1e8f)z[i]=-1e9f;}}
 V Po=v(c[0],c[1],c[2]),R=v(c[3],c[4],c[5]),U=v(c[6],c[7],c[8]),F=v(c[9],c[10],c[11]);float f=c[12];int W2=W*2,H2=H*2;
 for(int i=0;i<nv;i++){V w=sub(v(P[i*3],P[i*3+1],P[i*3+2]),Po);float z=dot(w,F);q[i*3]=(W*.5f+f*dot(w,R)/z)*2-.5f;q[i*3+1]=(H*.5f-f*dot(w,U)/z)*2-.5f;q[i*3+2]=z>.05f?1/z:-1;}
 float*zb=calloc((size_t)W2*H2,4);int*id=malloc((size_t)W2*H2*4);memset(id,255,(size_t)W2*H2*4);rast(zb,id,W2,H2,q,1);
 #define RAY(px,py) nrm(add(F,add(mul(R,((px)-W*.5f)/f),mul(U,(H*.5f-(py))/f))))
 #define GN(i) nrm(crs(sub(v(P[T[i*3+1]*3],P[T[i*3+1]*3+1],P[T[i*3+1]*3+2]),v(P[T[i*3]*3],P[T[i*3]*3+1],P[T[i*3]*3+2])),sub(v(P[T[i*3+2]*3],P[T[i*3+2]*3+1],P[T[i*3+2]*3+2]),v(P[T[i*3]*3],P[T[i*3]*3+1],P[T[i*3]*3+2]))))
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int s[4];float z[4];for(int j=0;j<4;j++){size_t e=(size_t)(y*2+(j>>1))*W2+x*2+(j&1);s[j]=id[e];z[j]=zb[e];}
  int same=1;for(int j=1;j<4;j++)if(s[j]!=s[0]){if(s[j]<0||s[0]<0||O[s[j]]!=O[s[0]]||fabsf(z[j]/z[0]-1)>.01f||dot(GN(s[j]),GN(s[0]))<.95f){same=0;break;}}
  V o=v(0,0,0);for(int j=0;j<(same?1:4);j++){V d=same?RAY(x+.5f,y+.5f):RAY(x+.25f+.5f*(j&1),y+.25f+.5f*(j>>1));V k;if(s[j]>=0)k=shade(s[j],Po,d,f);else if(d.y<-1e-4f){float t=-Po.y/d.y;k=ground(add(Po,mul(d,t)),d,t,t/f/mx(-d.y,.25f));}else k=bg(d);k=v(mn(k.x,4),mn(k.y,4),mn(k.z,4));o=add(o,k);}
  if(!same)o=mul(o,.25f);float*w=out+((size_t)y*W+x)*3;w[0]=o.x;w[1]=o.y;w[2]=o.z;}
 free(q);free(zb);free(id);}
