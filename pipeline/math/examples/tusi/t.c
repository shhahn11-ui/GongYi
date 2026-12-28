// 석고판 위 고리·톱니·구슬 렌더러. 납작한 물체=2D 거리함수를 두께만큼 세운 것(판 안에서만 추적), 구슬·막대=식으로 바로 계산. 바닥 그림은 tex(skia로 그린 판)에서 읽는다.
#include <math.h>
#include <stdlib.h>
typedef struct{float x,y,z;}V;
#define S static inline
S V v(float a,float b,float c){V r={a,b,c};return r;}
S V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} S V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
S V mul(V a,float k){return v(a.x*k,a.y*k,a.z*k);} S V had(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}
S float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} S V nrm(V a){return mul(a,1/sqrtf(dot(a,a)+1e-20f));}
S V mix(V a,V b,float t){return add(mul(a,1-t),mul(b,t));} S float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
S float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);} S float mx(float a,float b){return a>b?a:b;} S float mn(float a,float b){return a<b?a:b;}
S float hsh(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*2147483647u*3u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffffff)/16777216.f;}
S float n2(float a,float b,int z){float fx=floorf(a),fy=floorf(b);int x=fx,y=fy;float u=a-fx,w=b-fy;u=u*u*(3-2*u);w=w*w*(3-2*w);float p=hsh(x,y,z),q=hsh(x+1,y,z),r=hsh(x,y+1,z),s=hsh(x+1,y+1,z);p+=(q-p)*u;r+=(s-r)*u;return p+(r-p)*w;}
// 납작 물체: 종류 0 고리(r0~r1) 1 안톱니 고리(안쪽 r0 피치, 바깥 r1, n) 2 바깥톱니 바퀴(피치 r0, 구멍 r1, n, 살 5개) 3 상자(반폭 r0, r1)
typedef struct{int ty,mat,n;float x,z,rot,cs,sn,r0,r1,y0,y1;V col;float R;}Fl;
typedef struct{V a,b,ba;float r,L;int mat;V col;}Cp;
static Fl fl[12];static Cp cp[40];static int nf,nc,ng,TX;static float gr[12][4];static const float*tex;static float TS;static V LD,LC,AM;
static float gls[5]; // 유리 원판 x z r y 켜짐
static V gcol;
void setobj(const float*a,int n,const float*b,int m,const float*g,int k,const float*gl,const float*t,int tx,float ts){nf=n;nc=m;ng=k;tex=t;TX=tx;TS=ts;
 for(int i=0;i<n;i++){const float*p=a+i*13;Fl*f=fl+i;f->ty=p[0];f->mat=p[1];f->n=p[2];f->x=p[3];f->z=p[4];f->rot=p[5];f->cs=cosf(p[5]);f->sn=sinf(p[5]);f->r0=p[6];f->r1=p[7];f->y0=p[8];f->y1=p[9];f->col=v(p[10],p[11],p[12]);f->R=f->ty==3?sqrtf(f->r0*f->r0+f->r1*f->r1):mx(f->r0,f->r1)+.1f;}
 for(int i=0;i<m;i++){const float*p=b+i*11;Cp*c=cp+i;c->a=v(p[0],p[1],p[2]);c->b=v(p[3],p[4],p[5]);c->ba=sub(c->b,c->a);c->L=dot(c->ba,c->ba);c->r=p[6];c->mat=p[7];c->col=v(p[8],p[9],p[10]);}
 for(int i=0;i<k*4;i++)gr[i/4][i%4]=g[i];for(int i=0;i<5;i++)gls[i]=gl[i];gcol=v(gl[5],gl[6],gl[7]);}
S float tooth(float a,int n){float k=a*n/6.2831853f;k=fabsf(k-floorf(k)-.5f)*4-1;return cl(k*1.7f,-1,1);}
S float s2(const Fl*f,float px,float pz){float x=px-f->x,z=pz-f->z;
 if(f->ty==3){float u=x*f->cs+z*f->sn,w=-x*f->sn+z*f->cs;u=fabsf(u)-f->r0+.03f;w=fabsf(w)-f->r1+.03f;float i=mn(mx(u,w),0);u=mx(u,0);w=mx(w,0);return i+sqrtf(u*u+w*w)-.03f;}
 float r=sqrtf(x*x+z*z);if(f->ty==0)return mx(f->r0-r,r-f->r1);
 float A=atan2f(-z,x),m=f->r0*6.2831853f/f->n*.27f; // 각은 위에서 볼 때 반시계
 if(f->ty==1)return mx((f->r0+.010f+m*tooth(A,f->n)-r)*.62f,r-f->r1);
 float o=(r-(f->r0-.006f+m*tooth(A-f->rot,f->n)))*.62f;float ho=f->r1-r; // 살
 float k=(A-f->rot)*5/6.2831853f;k=(k-floorf(k+.5f))*6.2831853f/5;float sp=mx(fabsf(r*sinf(k))-.055f,cosf(k)<0?1:-1);float web=mx(r-f->r1-.01f,mn(sp,r-.15f));return mn(mx(o,ho),web);}
S float s3(const Fl*f,V p){float d=s2(f,p.x,p.z),e=mx(f->y0-p.y,p.y-f->y1);const float b=.022f;d+=b;e+=b;float i=mn(mx(d,e),0);d=mx(d,0);e=mx(e,0);return i+sqrtf(d*d+e*e)-b;}
static float ifl(const Fl*f,V o,V d,float tm){float t0=(f->y1+.001f-o.y)/d.y,t1=(f->y0-o.y)/d.y;if(t0>t1){float q=t0;t0=t1;t1=q;}if(t1<0)return -1;t0=mx(t0,1e-3f);t1=mn(t1,tm);
 float x=o.x+d.x*t0-f->x,z=o.z+d.z*t0-f->z;if(x*x+z*z>(f->R+.4f)*(f->R+.4f))return -1;
 for(int s=0;s<60&&t0<t1;s++){float e=s3(f,add(o,mul(d,t0)));if(e<.0009f)return t0;t0+=mx(e,.0012f);}return -1;}
S float icap(const Cp*c,V o,V d){V oa=sub(o,c->a);float r=c->r;
 if(c->L>1e-8f){float bd=dot(c->ba,d),bo=dot(c->ba,oa),rd=dot(d,oa),oo=dot(oa,oa);float a=c->L-bd*bd,b=c->L*rd-bo*bd,k=c->L*oo-bo*bo-r*r*c->L,h=b*b-a*k;if(h<0)return -1;
  float t=(-b-sqrtf(h))/a,y=bo+t*bd;if(y>0&&y<c->L)return t;V oc=y<=0?oa:sub(o,c->b);b=dot(d,oc);k=dot(oc,oc)-r*r;h=b*b-k;return h>0?-b-sqrtf(h):-1;}
 float b=dot(d,oa),k=dot(oa,oa)-r*r,h=b*b-k;return h>0?-b-sqrtf(h):-1;}
S float F(float x){x=cl(.5f+.5f*x,0,1);return x*x*(3-2*x);}
static float shad(V p,V d,int mc,int mf){float s=1,k=.075f;
 for(int i=0;i<nc;i++){if(i==mc)continue;const Cp*c=cp+i;V w=sub(p,c->a);float D=dot(d,w),q=0,t;if(c->L>1e-8f){float B=dot(d,c->ba),E=dot(c->ba,w),den=c->L-B*B;q=cl(den>1e-7f?(E-B*D)/den:0,0,1);t=q*B-D;}else t=-D;if(t<=0)continue;V e=sub(add(w,mul(d,t)),mul(c->ba,q));float ds=sqrtf(dot(e,e)),pw=.006f+t*k;s*=1-(F((ds+c->r)/pw)-F((ds-c->r)/pw));}
 for(int i=0;i<nf;i++){const Fl*f=fl+i;if(p.y>=f->y1-.024f)continue;float o=0;for(int j=0;j<3;j++){float h=mx(f->y0,p.y+.004f);h=h+(f->y1-.01f-h)*(j*.5f);float t=(h-p.y)/d.y;if(t<0)continue;float e=s2(f,p.x+d.x*t,p.z+d.z*t);o=mx(o,1-F((e+(i==mf?.012f:0))/(.006f+t*k)));}s*=1-o;}
 return s;}
S float ao(V p,int mc,int mf){float o=1;for(int i=0;i<nc;i++){if(i==mc)continue;const Cp*c=cp+i;V w=sub(p,c->a);float h=c->L>1e-8f?cl(dot(w,c->ba)/c->L,0,1):0;V e=sub(w,mul(c->ba,h));float l2=dot(e,e);o*=1-.5f*mn(c->r*c->r/l2,1)*cl(-e.y/sqrtf(l2)+.35f,0,1);}
 for(int i=0;i<nf;i++){const Fl*f=fl+i;if(i==mf||p.y>f->y1-.02f)continue;float e=s2(f,p.x,p.z),g=f->y1-p.y;o*=1-.42f*(1-ss(0,g*1.1f+.03f,mx(e,0)));}return o;}
static V env(V d){V c=mix(v(.50f,.44f,.38f),v(.42f,.52f,.62f),d.y*.5f+.5f);c=mul(c,.55f);float y=mx(d.y,.05f),a=d.x/y,b=d.z/y;float w=ss(-1.5f,-1.35f,a)*(1-ss(-.2f,-.05f,a))*ss(-1.7f,-1.55f,b)*(1-ss(.1f,.25f,b))*(d.y>.05f);w*=1-.8f*(1-ss(.03f,.06f,fabsf(a+.78f)));w*=1-.8f*(1-ss(.03f,.06f,fabsf(b+.72f)));c=add(c,mul(v(1,.95f,.86f),2.9f*w));w=ss(.6f,1.2f,a)*(1-ss(1.6f,2.4f,a))*(d.y>.05f);return add(c,mul(v(.6f,.75f,1),w*.5f));}
static V ground(V p){ // 밝은 석회암 + 파인 홈
 float a=n2(p.x*1.3f,p.z*1.3f,1)*.5f+n2(p.x*3.7f,p.z*3.7f,2)*.3f+n2(p.x*11,p.z*11,3)*.2f,g=n2(p.x*70,p.z*70,4)*.5f+n2(p.x*160,p.z*160,5)*.5f;float pit=ss(.80f,.90f,n2(p.x*34,p.z*34,6)*.6f+n2(p.x*78,p.z*78,7)*.4f);
 V al=mul(mix(v(.50f,.36f,.22f),v(.68f,.53f,.36f),a),(.93f+.12f*g)*(1-.35f*pit));int in0=0;if(nf&&fl[0].ty<2){float x=p.x-fl[0].x,z=p.z-fl[0].z;if(x*x+z*z<fl[0].r0*fl[0].r0*1.03f){in0=1;al=mul(mix(v(.020f,.085f,.23f),v(.035f,.135f,.33f),a),.90f+.18f*g);}}
 V n=v((g-.5f)*.16f,1,(n2(p.x*70,p.z*70,14)-.5f)*.16f);float dk=1;
 for(int i=0;i<ng;i++){float L=gr[i][2],w=gr[i][3],cx=gr[i][0],cz=gr[i][1];if(w<=0)continue;float u=p.x*cx+p.z*cz,q=-p.x*cz+p.z*cx;float uu=mx(fabsf(u)-L,0)*(u<0?-1:1);float r=sqrtf(uu*uu+q*q);if(r>w*1.25f)continue;float e=r/w;float in=1-ss(.86f,1.06f,e);float s=in*e*.95f+(-.0f);V dr=v((uu*cx-q*cz)/(r+1e-5f),0,(uu*cz+q*cx)/(r+1e-5f));n=sub(n,mul(dr,s));if(in0)al=mix(al,v(.17f,.36f,.58f),in*.55f);dk=mn(dk,1-.40f*in*(1-.45f*e*e));}
 n=nrm(n);
 float X=(p.x/TS*.5f+.5f)*TX-.5f,Z=(p.z/TS*.5f+.5f)*TX-.5f;if(X>0&&Z>0&&X<TX-1&&Z<TX-1){int x=X,z=Z;float u=X-x,w=Z-z,c[4];const float*q=tex+(z*TX+x)*4;for(int k=0;k<4;k++)c[k]=(q[k]*(1-u)+q[k+4]*u)*(1-w)+(q[k+TX*4]*(1-u)+q[k+4+TX*4]*u)*w;al=add(mul(al,1-c[3]),mul(v(c[0],c[1],c[2]),.93f+.12f*g));dk=dk+(1-dk)*c[3]*.6f;}
 float sp=.42f+.70f*expf(-((p.x+.3f)*(p.x+.3f)+(p.z+.2f)*(p.z+.2f))*.075f);
 V L=mul(mul(LC,mx(dot(n,LD),0)*shad(p,LD,-1,-1)),sp);return mul(had(al,add(L,mul(AM,ao(p,-1,-1)*(.45f+.55f*sp)))),dk);}
static V trace(V o,V d,int*id,V*N){float best=60;*id=-1;*N=v(0,1,0);V c;if(d.y<-1e-5f){best=-o.y/d.y;*id=-2;}
 for(int i=0;i<nc;i++){float t=icap(cp+i,o,d);if(t>1e-3f&&t<best){best=t;*id=i;}}
 for(int i=0;i<nf;i++){float t=ifl(fl+i,o,d,best);if(t>0&&t<best){best=t;*id=50+i;}}
 V p=add(o,mul(d,best));
 if(*id==-1)c=env(d);else if(*id==-2)c=ground(p);
 else{V n,al;int mat,mc=-1,mf=-1;
  if(*id<50){mc=*id;const Cp*k=cp+mc;V w=sub(p,k->a);float h=k->L>1e-8f?cl(dot(w,k->ba)/k->L,0,1):0;n=nrm(sub(w,mul(k->ba,h)));al=k->col;mat=k->mat;}
  else{mf=*id-50;const Fl*f=fl+mf;float e=.0012f,q=s3(f,p);n=nrm(v(s3(f,add(p,v(e,0,0)))-q,s3(f,add(p,v(0,e,0)))-q,s3(f,add(p,v(0,0,e)))-q));al=f->col;mat=f->mat;
   float x=p.x-f->x,z=p.z-f->z,r=sqrtf(x*x+z*z);if(mat==4){float k=(atan2f(-z,x)-f->rot)*f->n/6.2831853f;k=fabsf(k-floorf(k)-.5f);al=mix(al,v(.86f,.82f,.74f),ss(.235f,.265f,k)*(1-ss(.0f,.02f,f->r0-r)));}
   if(mat==1){float b=n2(r*170,atan2f(z,x)*3,8);n=nrm(add(n,mul(v(x/(r+.001f),0,z/(r+.001f)),(b-.5f)*.10f)));}}
  *N=n;float nl=mx(dot(n,LD),0),s=nl>0?shad(add(p,mul(n,.004f)),LD,mc,mf):0;V L=add(mul(LC,nl*s),mul(AM,(.55f+.45f*n.y)*ao(p,mc,mf)));V r=sub(d,mul(n,2*dot(n,d)));float fr=powf(1-mx(-dot(n,d),0),5);float hl=powf(mx(dot(r,LD),0),120)*s;
  if(mat==1){V e=env(r);c=add(had(al,mul(e,.95f*(.45f+.55f*s))),mul(had(al,L),.42f));c=add(c,mul(had(al,LC),hl*.8f));}
  else{c=had(al,L);c=add(c,mul(env(r),(.045f+.6f*fr)));c=add(c,mul(LC,.45f*hl));}}
 if(gls[4]>0&&d.y<-1e-4f){float t=(gls[3]-o.y)/d.y;if(t>0&&t<best){V q=add(o,mul(d,t));float x=q.x-gls[0],z=q.z-gls[1],r=sqrtf(x*x+z*z);if(r<gls[2]){float k=gls[4];c=had(c,mix(v(1,1,1),gcol,k));V rr=v(d.x+(n2(q.x*2,q.z*2,9)-.5f)*.04f,-d.y,d.z);c=add(c,mul(env(rr),k*(.045f+.9f*powf(1+d.y,5))));}}}
 return c;}
void frame(float*out,int W,int H,const float*c){V P=v(c[0],c[1],c[2]),R=v(c[3],c[4],c[5]),U=v(c[6],c[7],c[8]),Fw=v(c[9],c[10],c[11]);float f=c[12];LD=nrm(v(-.60f,.95f,-.42f));LC=v(2.35f,2.08f,1.70f);AM=v(.36f,.42f,.54f);
 float*g=malloc((size_t)W*H*16);
 #define RAY(px,py) nrm(add(Fw,add(mul(R,((px)-W*.5f)/f),mul(U,(H*.5f-(py))/f))))
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int id;V N,k=trace(P,RAY(x+.5f,y+.5f),&id,&N);float*o=out+(y*W+x)*3,*q=g+(y*W+x)*4;o[0]=k.x;o[1]=k.y;o[2]=k.z;q[0]=id;q[1]=N.x;q[2]=N.y;q[3]=N.z;}
 float*cc=malloc((size_t)W*H*4);for(int i=0;i<W*H;i++)cc[i]=out[i*3]+out[i*3+1]+out[i*3+2];
 for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){int i=y*W+x;float*q=g+i*4;int of[4]={-1,1,-W,W},e=0;for(int j=0;j<4&&!e;j++){float*w=q+of[j]*4;if(w[0]!=q[0]||(q[0]>=0&&w[1]*q[1]+w[2]*q[2]+w[3]*q[3]<.96f)||fabsf(cc[i+of[j]]-cc[i])>.10f+.10f*cc[i])e=1;}if(!e)continue;
  const float ox[4]={.125f,.625f,.375f,.875f},oy[4]={.625f,.125f,.875f,.375f};V s=v(0,0,0);for(int j=0;j<4;j++){int id;V N,k=trace(P,RAY(x+ox[j],y+oy[j]),&id,&N);s=add(s,v(mn(k.x,2.5f),mn(k.y,2.5f),mn(k.z,2.5f)));}float*o=out+i*3;o[0]=s.x*.25f;o[1]=s.y*.25f;o[2]=s.z*.25f;}
 free(g);free(cc);}
