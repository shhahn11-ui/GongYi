// 구멍 뚫린 공(구 - 원기둥, 평면으로 자르기) 렌더러. 모든 물체를 식으로 바로 계산, 그림자·간접광은 4x4 화소 묶음 표본 + 같은 면끼리만 번지게.
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct{float x,y,z;}V;
#define S static inline
S V v(float a,float b,float c){V r={a,b,c};return r;}
S V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} S V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
S V mul(V a,float k){return v(a.x*k,a.y*k,a.z*k);} S V had(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}
S float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} S V nrm(V a){return mul(a,1/sqrtf(dot(a,a)+1e-20f));}
S V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
S V mix(V a,V b,float t){return add(mul(a,1-t),mul(b,t));} S float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
S float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);} S float mx(float a,float b){return a>b?a:b;} S float mn(float a,float b){return a<b?a:b;}
S float hsh(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*2147483647u*3u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffffff)/16777216.f;}
S float n2(float a,float b,int z){float fx=floorf(a),fy=floorf(b);int x=fx,y=fy;float u=a-fx,w=b-fy;u=u*u*(3-2*u);w=w*w*(3-2*w);float p=hsh(x,y,z),q=hsh(x+1,y,z),r=hsh(x,y+1,z),s=hsh(x+1,y+1,z);p+=(q-p)*u;r+=(s-r)*u;return p+(r-p)*w;}
S float n3(V p){float fz=floorf(p.z);int z=fz;float u=p.z-fz;u=u*u*(3-2*u);float a=n2(p.x,p.y,z),b=n2(p.x,p.y,z+1);return a+(b-a)*u;}
// 종류 0: 공(R)에서 반지름 a 구멍(mode0=고리,1=속심), 로컬 y<yc, 세계 z<zc 만 남김  1: 선 원기둥(R 반지름, a 반높이)  2: 둥근 원뿔 막대(p,q,R,a)
typedef struct{int ty,mat,mode;V c,m0,m1,m2,q,nz,avg;float R,a,yc,zc,hi,B;V col;}Ob;
#define NP 28
static Ob ob[40];static int no,TW,TH;static const float*tex;static V LD,LC,T1,T2;static float gfade;
S V loc(const Ob*o,V p){return v(dot(o->m0,p),dot(o->m1,p),dot(o->m2,p));}
S V wld(const Ob*o,V p){return add(add(mul(o->m0,p.x),mul(o->m1,p.y)),mul(o->m2,p.z));}
void setobj(const float*a,int n,const float*t,int tw,int th){no=n;tex=t;TW=tw;TH=th;
 for(int i=0;i<n;i++){const float*p=a+i*NP;Ob*o=ob+i;o->ty=p[0];o->mat=p[1];o->mode=p[2];o->c=v(p[3],p[4],p[5]);o->m0=v(p[6],p[7],p[8]);o->m1=v(p[9],p[10],p[11]);o->m2=v(p[12],p[13],p[14]);o->q=v(p[6],p[7],p[8]);o->R=p[15];o->a=p[16];o->yc=p[17];o->zc=p[18];o->hi=p[19];o->col=v(p[20],p[21],p[22]);
  if(o->ty==0)o->nz=loc(o,v(0,0,1));o->B=o->ty==0?o->R:o->ty==1?sqrtf(o->R*o->R+o->a*o->a):sqrtf(dot(sub(o->q,o->c),sub(o->q,o->c)))*.5f+mx(o->R,o->a);
  o->avg=o->mat==0?v(.8f,.30f,.03f):o->mat==1?v(.22f,.26f,.28f):o->mat==2?v(.5f,.27f,.12f):o->col;}}
S int in0(const Ob*o,V p,int sk){if(sk!=1&&dot(p,p)>o->R*o->R)return 0;if(sk!=2&&o->a>0){float r=p.x*p.x+p.z*p.z;if(o->mode?r>o->a*o->a:r<o->a*o->a)return 0;}if(sk!=3&&p.y>o->yc)return 0;if(sk!=4&&dot(o->nz,p)>o->zc)return 0;return 1;}
S float hit(const Ob*o,V O,V D,float tm,int*sf){ // 가장 가까운 면
 float best=-1;V w=sub(O,o->c);
 if(o->ty==0){float b=dot(w,D),k=dot(w,w)-o->R*o->R,h=b*b-k;if(h<0)return -1;h=sqrtf(h);if(-b+h<1e-3f)return -1;V p=loc(o,w),d=loc(o,D);float t[6];int s[6],n=0;t[n]=-b-h;s[n++]=1;t[n]=-b+h;s[n++]=1;
  if(o->a>0){float A=d.x*d.x+d.z*d.z,B=p.x*d.x+p.z*d.z,C=p.x*p.x+p.z*p.z-o->a*o->a,q=B*B-A*C;if(A>1e-9f&&q>0){q=sqrtf(q);t[n]=(-B-q)/A;s[n++]=2;t[n]=(-B+q)/A;s[n++]=2;}}
  if(o->yc<o->R&&fabsf(d.y)>1e-6f){t[n]=(o->yc-p.y)/d.y;s[n++]=3;}
  if(o->zc<o->R){float e=dot(o->nz,d);if(fabsf(e)>1e-6f){t[n]=(o->zc-dot(o->nz,p))/e;s[n++]=4;}}
  best=tm;int f=0;for(int i=0;i<n;i++)if(t[i]>1e-3f&&t[i]<best&&in0(o,add(p,mul(d,t[i])),s[i])){best=t[i];f=s[i];}if(!f)return -1;*sf=f;return best;}
 if(o->ty==1){float A=D.x*D.x+D.z*D.z,B=w.x*D.x+w.z*D.z,C=w.x*w.x+w.z*w.z-o->R*o->R,q=B*B-A*C;best=tm;int f=0;
  if(q>0&&A>1e-9f){q=sqrtf(q);for(int g=-1;g<2;g+=2){float t=(-B+g*q)/A;if(t>1e-3f&&t<best&&fabsf(w.y+D.y*t)<o->a){best=t;f=1;}}}
  if(fabsf(D.y)>1e-6f)for(int g=-1;g<2;g+=2){float t=(g*o->a-w.y)/D.y;if(t>1e-3f&&t<best){float x=w.x+D.x*t,z=w.z+D.z*t;if(x*x+z*z<o->R*o->R){best=t;f=g>0?3:4;}}}
  if(!f)return -1;*sf=f;return best;}
 {V ba=sub(o->q,o->c);float r1=o->R,r2=o->a,rr=r1-r2;{V m=add(w,mul(ba,-.5f));float b=dot(m,D),k=dot(m,m)-o->B*o->B;if(b*b<k||(k>0&&b>0))return -1;}V ob_=sub(O,o->q);float m0=dot(ba,ba),m1=dot(ba,w),m2=dot(ba,D),m3=dot(D,w),m5=dot(w,w),m6=dot(ob_,D),m7=dot(ob_,ob_);
  float d2=m0-rr*rr,k2=d2-m2*m2,k1=d2*m3-m1*m2+m2*rr*r1,k0=d2*m5-m1*m1+m1*rr*r1*2-m0*r1*r1,h=k1*k1-k0*k2;if(h>0){float t=(-sqrtf(h)-k1)/k2,y=m1-r1*rr+t*m2;if(y>0&&y<d2){if(t>1e-3f&&t<tm){*sf=1;return t;}return -1;}}
  float h1=m3*m3-m5+r1*r1,h2=m6*m6-m7+r2*r2;best=tm;int f=0;if(h1>0){float t=-m3-sqrtf(h1);if(t>1e-3f&&t<best){best=t;f=2;}}if(h2>0){float t=-m6-sqrtf(h2);if(t>1e-3f&&t<best){best=t;f=3;}}if(!f)return -1;*sf=f;return best;}
}
typedef struct{int id,sf;float t;V p,n,al;float gl,met;}H;
static V sky(V d){float y=d.y;V c=mix(v(.62f,.72f,.70f),v(.80f,.88f,.95f),cl(y,0,1));float a=d.x/mx(y,.05f),b=d.z/mx(y,.05f);if(y>.05f){float w=ss(-1.7f,-1.45f,a)*(1-ss(-.35f,-.15f,a))*ss(-1.1f,-.95f,b)*(1-ss(.5f,.65f,b));w*=1-.7f*(1-ss(.02f,.05f,fabsf(a+.92f)));c=add(c,mul(v(1,.95f,.87f),3.2f*w));w=ss(.8f,1.3f,a)*(1-ss(2.2f,3.f,a));c=add(c,mul(v(.7f,.85f,1.f),.6f*w));}return c;}
static V chips(float x,float z,V base){ // 테라초
 V c=base;for(int L=0;L<2;L++){float s=L?9.f:3.6f;float X=x*s,Z=z*s;int ix=floorf(X),iz=floorf(Z);float d1=9,d2=9;int bx=0,bz=0;for(int i=-1;i<2;i++)for(int j=-1;j<2;j++){float a=ix+i+hsh(ix+i,iz+j,20+L)-X,b=iz+j+hsh(ix+i,iz+j,30+L)-Z;float e=a*a+b*b;if(e<d1){d2=d1;d1=e;bx=ix+i;bz=iz+j;}else if(e<d2)d2=e;}
  float k=hsh(bx,bz,40+L);if(k>(L?.38f:.42f))continue;float e=sqrtf(d2)-sqrtf(d1);float m=ss(.30f,.36f,e+(.25f*n2(X*3,Z*3,50)-.1f));float q=hsh(bx,bz,60+L);V cc=q<.35f?v(.90f,.90f,.86f):q<.6f?v(.30f,.52f,.48f):q<.8f?v(.86f,.62f,.50f):v(.20f,.36f,.38f);c=mix(c,cc,m*.50f*(L?.8f:1.f));}
 return c;}
static V BASE={.40f,.66f,.60f};
static void ground(H*h){float x=h->p.x,z=h->p.z;float g=n2(x*40,z*40,4)*.5f+n2(x*90,z*90,5)*.5f;float far=ss(5,13,sqrtf(x*x+z*z));V c=chips(x,z,mul(BASE,.94f+.10f*g));h->al=mix(c,mul(BASE,1.02f),far);h->n=v(0,1,0);h->gl=.45f*(1-far);h->met=0;}
static V layer(float s,float R,V p){float q=s/R,k=n3(mul(p,9))*.6f+n3(mul(p,25))*.4f;q+=(k-.5f)*.02f;V c=mix(v(.62f,.10f,.025f),v(.92f,.27f,.03f),ss(.03f,.45f,q));c=mix(c,v(1.f,.58f,.08f),ss(.44f,.47f,q));c=mix(c,v(1.f,.86f,.45f),ss(.79f,.82f,q));c=mix(v(.13f,.065f,.035f),c,ss(.012f,.020f,q));return mul(c,.84f+.32f*k);}
static V wood(V p){V q=v(p.x*1.1f+.9f,p.y*.35f,p.z*1.1f+.35f);float w=n3(mul(p,1.4f))*.35f;float r=sqrtf(q.x*q.x+q.z*q.z)+w*.5f+p.y*.04f;float g=r*9;g=g-floorf(g);g=ss(0,.75f,g)*(1-ss(.86f,1.f,g));float f=n3(v(p.x*38,p.y*3,p.z*38));V c=mix(v(.66f,.40f,.19f),v(.40f,.19f,.075f),g*.75f);return mul(c,.84f+.28f*f);}
static void surf(H*h,V D){
 if(h->id<0){ground(h);return;}
 const Ob*o=ob+h->id;V w=sub(h->p,o->c);h->met=0;h->gl=.8f;
 if(o->ty==0){V p=loc(o,w),n;float s=o->R-sqrtf(dot(p,p));int f=h->sf;
  if(f==1)n=mul(p,1/o->R);else if(f==2){float k=(o->mode?1:-1)/o->a;n=v(p.x*k,0,p.z*k);}else if(f==3)n=v(0,1,0);else n=o->nz;
  if(o->mat==0){if(f==1){V u=mul(p,1/o->R*17);float a=n3(u),e=.12f;V g=v(n3(add(u,v(e,0,0)))-a,n3(add(u,v(0,e,0)))-a,n3(add(u,v(0,0,e)))-a);V u2=mul(u,2.3f);float a2=n3(u2);V g2=v(n3(add(u2,v(e,0,0)))-a2,n3(add(u2,v(0,e,0)))-a2,n3(add(u2,v(0,0,e)))-a2);float pit=ss(.62f,.85f,a2);
    float r=sqrtf(p.x*p.x+p.z*p.z)/o->R;float an=atan2f(p.z,p.x);n=nrm(sub(n,add(mul(g,.9f),mul(g2,1.1f))));if(p.y>0){float k=(1-ss(.0f,.34f,r))*sinf(an*9+n2(an*2,1,3)*2)*.22f;n=nrm(add(n,v(-sinf(an)*k,0,cosf(an)*k)));}
    float b=n3(mul(p,2.1f/o->R));h->al=mul(mix(v(.93f,.27f,.012f),v(.98f,.38f,.02f),b),1-.22f*pit);if(p.y>0){h->al=mix(v(.50f,.36f,.05f),h->al,ss(.03f,.22f,r));}h->gl=.7f;}
   else{float r=f==3?sqrtf(p.x*p.x+p.z*p.z):sqrtf(dot(p,p)-dot(o->nz,p)*dot(o->nz,p));float ro=f==3?sqrtf(mx(o->R*o->R-p.y*p.y,0)):o->R;float an=f==3?atan2f(p.z,p.x):atan2f(p.y,p.x*o->nz.z-p.z*o->nz.x);float k=an*10/6.2831853f;float fl=k-floorf(k);float ed=mn(fl,1-fl)*6.2831853f/10*r;float st=n2(an*26,r*5/o->R,9)*.6f+n2(an*60,r*11/o->R,10)*.4f;V c=mix(v(.95f,.30f,.015f),v(1.f,.50f,.06f),st);float d=mn(ed,mn(r-.07f*o->R,ro-.085f-r));c=mix(v(1.f,.80f,.50f),c,ss(.008f,.030f,d));c=mix(c,v(.98f,.90f,.74f),ss(.085f,.07f,ro-r)*1.f);if(ro-r<.028f)c=v(.93f,.30f,.015f);h->al=c;h->gl=1;}}
  else if(o->mat==1){if(f==1){float la=asinf(cl(p.y/o->R,-1,1)),lo=atan2f(p.x,p.z);float X=(lo/6.2831853f+.5f)*TW,Y=(.5f-la/3.14159265f)*TH-.5f;int y=cl(Y,0,TH-2);float vv=cl(Y-y,0,1);int x=floorf(X);float u=X-x;x=(x%TW+TW)%TW;int x1=(x+1)%TW;const float*A=tex+(y*TW+x)*4,*B=tex+(y*TW+x1)*4,*C=A+TW*4,*E=B+TW*4;float q[4];for(int k=0;k<4;k++)q[k]=(A[k]*(1-u)+B[k]*u)*(1-vv)+(C[k]*(1-u)+E[k]*u)*vv;h->al=v(q[0],q[1],q[2]);float L=q[3];h->gl=1.f-.75f*L;if(L>.3f){V u3=mul(p,16/o->R);float a=n3(u3),e=.1f;n=nrm(sub(n,mul(v(n3(add(u3,v(e,0,0)))-a,n3(add(u3,v(0,e,0)))-a,n3(add(u3,v(0,0,e)))-a),1.3f*L)));}}
   else{h->al=layer(s,o->R,p);h->gl=.35f;}}
  else if(o->mat==2){h->al=wood(add(p,v(0,0,o->R*.3f)));h->gl=.55f;}
  else h->al=o->col;
  if((f==3||f==4)&&o->hi>0)h->al=mix(h->al,v(1.f,.70f,.05f),o->hi);
  h->n=wld(o,n);}
 else if(o->ty==1){h->n=h->sf==1?v(w.x/o->R,0,w.z/o->R):v(0,h->sf==3?1:-1,0);h->al=o->col;if(o->mat==3){h->met=1;float r=sqrtf(w.x*w.x+w.z*w.z);if(h->sf==3)h->n=nrm(add(h->n,mul(v(w.x/(r+.01f),0,w.z/(r+.01f)),(n2(r*120,3,8)-.5f)*.05f)));}}
 else{V ba=sub(o->q,o->c);float k=dot(ba,ba);V c;float hh=cl(dot(w,ba)/k,0,1);if(h->sf==2)c=o->c;else if(h->sf==3)c=o->q;else c=add(o->c,mul(ba,hh));h->n=nrm(sub(h->p,c));h->al=o->col;if(o->mat==3)h->met=1;
  if(o->mat==4){V bn=nrm(ba),e1=nrm(cross(bn,v(.1f,1,.2f))),e2=cross(bn,e1);float an=atan2f(dot(h->n,e2),dot(h->n,e1)),L=sqrtf(k)*hh;float fo=cosf(an*3+hsh(h->id,1,1)*6)*.10f*ss(0,.4f,L);h->n=nrm(add(h->n,mul(cross(bn,h->n),fo)));float we=n2(L*150,an*20,12);h->al=mul(o->col,.90f+.12f*we);h->gl=0;}}
}
static void trace(V O,V D,H*h){h->t=80;h->id=-2;h->sf=0;h->n=v(0,1,0);if(D.y<-1e-5f){h->t=mn(80,-O.y/D.y);if(h->t<79)h->id=-1;}int sf;for(int i=0;i<no;i++){float t=hit(ob+i,O,D,h->t,&sf);if(t>0){h->t=t;h->id=i;h->sf=sf;}}h->p=add(O,mul(D,h->t));}
S int occ(V O,V D,float tm){int sf;for(int i=0;i<no;i++)if(hit(ob+i,O,D,tm,&sf)>0)return 1;return 0;}
S float rad(unsigned b){b=(b<<16)|(b>>16);b=((b&0x55555555u)<<1)|((b&0xAAAAAAAAu)>>1);b=((b&0x33333333u)<<2)|((b&0xCCCCCCCCu)>>2);b=((b&0x0F0F0F0Fu)<<4)|((b&0xF0F0F0F0u)>>4);b=((b&0x00FF00FFu)<<8)|((b&0xFF00FF00u)>>8);return b*2.3283064365386963e-10f;}
// 표본 k,k+16,..(전체 N개 중) → 직접광 가림, 간접광
static void light(const H*h,V n,int k,int m,int N,float*vis,V*amb){float s=0;V a=v(0,0,0);V O=add(h->p,mul(n,.002f));V t1=nrm(cross(fabsf(n.y)<.9f?v(0,1,0):v(1,0,0),n)),t2=cross(n,t1);
 for(int j=0;j<m;j++){int i=k+j*(N/m);float u=(i+.5f)/N,w=rad(i);float r=sqrtf(u)*.105f,p=w*6.2831853f;V L=nrm(add(LD,add(mul(T1,r*cosf(p)),mul(T2,r*sinf(p)))));if(dot(n,L)>0)s+=!occ(O,L,30);
  r=sqrtf(w);p=u*6.2831853f*5;V d=add(add(mul(t1,r*cosf(p)),mul(t2,r*sinf(p))),mul(n,sqrtf(1-w)));int sf,id=-2;float tm=20;for(int q=0;q<no;q++){float t=hit(ob+q,O,d,tm,&sf);if(t>0){tm=t;id=q;}}
  if(id>=0)a=add(a,mul(ob[id].avg,.42f*(.35f+.65f*ss(0,1.4f,tm))));else if(d.y<0)a=add(a,mul(BASE,.62f));else a=add(a,mix(v(.60f,.68f,.68f),v(.74f,.86f,.98f),d.y));}
 *vis=s/m;*amb=mul(a,1.f/m);}
static V shade0(H*h,V D){ // 반사 속 물체(간단히)
 if(h->id==-2)return sky(D);surf(h,D);float nl=mx(dot(h->n,LD),0);if(nl>0&&occ(add(h->p,mul(h->n,.003f)),LD,30))nl=0;V L=add(mul(LC,nl),mul(v(.60f,.70f,.76f),.62f+.38f*h->n.y));V c=had(h->al,L);if(h->met)c=add(mul(c,.3f),mul(had(h->al,sky(sub(D,mul(h->n,2*dot(h->n,D))))),.7f));return c;}
static V finish(H*h,V D,float vis,V amb){V n=h->n;float nd=-dot(n,D);if(nd<0.02f)nd=.02f;float nl=mx(dot(n,LD),0);V c=had(h->al,add(mul(LC,nl*vis),mul(amb,.92f)));V r=add(D,mul(n,2*nd));float fr=powf(1-mn(nd,1),5);
 if(h->met){H q;trace(add(h->p,mul(n,.003f)),r,&q);V e=shade0(&q,r);return add(mul(c,.22f),mul(had(mix(h->al,v(1,1,1),fr),e),.9f));}
 float k=h->gl*(.04f+.55f*fr);if(k>.012f){H q;if(h->id==-1&&r.y<0.02f)r.y=.02f;trace(add(h->p,mul(n,.003f)),r,&q);V e=shade0(&q,r);e=v(mn(e.x,4),mn(e.y,4),mn(e.z,4));c=add(c,mul(e,k));}
 float hl=powf(mx(dot(r,LD),0),h->id==-1?200:70)*vis;return add(c,mul(LC,(h->id==-1?.25f:.30f)*hl*h->gl));}
static V bg(V D){return mul(BASE,1.02f*1.35f);}
void frame(float*out,int W,int Hh,const float*c){V P=v(c[0],c[1],c[2]),R=v(c[3],c[4],c[5]),U=v(c[6],c[7],c[8]),Fw=v(c[9],c[10],c[11]);float f=c[12];LD=nrm(v(-.62f,1.05f,.42f));T1=nrm(cross(LD,v(0,1,0)));T2=cross(LD,T1);LC=v(1.62f,1.47f,1.26f);
 int N=W*Hh;H*g=malloc(sizeof(H)*N);float*L=malloc(16*N),*L2=malloc(16*N);
 #define RAY(px,py) nrm(add(Fw,add(mul(R,((px)-W*.5f)/f),mul(U,(Hh*.5f-(py))/f))))
 static const int B[16]={0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5};
 for(int y=0;y<Hh;y++)for(int x=0;x<W;x++){int i=y*W+x;H*h=g+i;V D=RAY(x+.5f,y+.5f);trace(P,D,h);if(h->id==-2)continue;surf(h,D);V am;light(h,h->n,B[(y&3)*4+(x&3)],2,32,L+i*4,&am);L[i*4+1]=am.x;L[i*4+2]=am.y;L[i*4+3]=am.z;}
 for(int y=0;y<Hh;y++)for(int x=0;x<W;x++){int i=y*W+x;H*h=g+i;V D=RAY(x+.5f,y+.5f),k;if(h->id==-2)k=bg(D);else{float a[4]={0},w=0;int step=1;float tol=.004f*h->t+.004f;
   for(int j=-3;j<5;j++)for(int q=-3;q<5;q++){int X=x+q*step,Y=y+j*step;if(X<0||Y<0||X>=W||Y>=Hh)continue;H*o=g+Y*W+X;if(o->id!=h->id||o->sf!=h->sf||(h->id>=0&&dot(o->n,h->n)<.80f)||fabsf(dot(sub(o->p,h->p),h->n))>tol*3)continue;float e=1;w+=e;for(int m=0;m<4;m++)a[m]+=e*L[(Y*W+X)*4+m];}
   for(int m=0;m<4;m++)L2[i*4+m]=a[m]/=w;k=finish(h,D,a[0],v(a[1],a[2],a[3]));}
  out[i*3]=k.x;out[i*3+1]=k.y;out[i*3+2]=k.z;}
 float*cc=malloc((size_t)N*4);for(int i=0;i<N;i++)cc[i]=out[i*3]+out[i*3+1]+out[i*3+2];
 for(int y=1;y<Hh-1;y++)for(int x=1;x<W-1;x++){int i=y*W+x,e=0;if(1){}H*q=g+i;int of[4]={-1,1,-W,W};for(int j=0;j<4&&!e;j++){H*w=g+i+of[j];if(w->id!=q->id||(q->id>=0&&(w->sf!=q->sf||dot(w->n,q->n)<.86f))||(q->id!=-2&&fabsf(cc[i+of[j]]-cc[i])>.16f+.12f*cc[i]))e=1;}if(!e)continue;
  const float ox[4]={.125f,.625f,.375f,.875f},oy[4]={.625f,.125f,.875f,.375f};V s=v(0,0,0);for(int j=0;j<4;j++){H h;V D=RAY(x+ox[j],y+oy[j]),k;trace(P,D,&h);if(h.id==-2)k=bg(D);else{surf(&h,D);float vv;V am;float*l=0;for(int z=0;z<5&&!l;z++){int ii=i+(z?of[z-1]:0);H*w=g+ii;if(w->id==h.id&&w->sf==h.sf&&dot(w->n,h.n)>.8f)l=L2+ii*4;}if(l){vv=l[0];am=v(l[1],l[2],l[3]);}else light(&h,h.n,(j*4+(x+y*3)%4)%8,4,32,&vv,&am);k=finish(&h,D,vv,am);}s=add(s,v(mn(k.x,2.5f),mn(k.y,2.5f),mn(k.z,2.5f)));}out[i*3]=s.x*.25f;out[i*3+1]=s.y*.25f;out[i*3+2]=s.z*.25f;}
 free(g);free(L);free(L2);free(cc);}
