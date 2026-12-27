// 펠트 천 위 실·구슬·색유리판 렌더러. 모든 물체를 식으로 바로 풀어 빠르다(캡슐/공, 볼록 다각형 유리, 비틀린 천막).
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct{float x,y,z;}V;
#define S static inline
S V v(float a,float b,float c){V r={a,b,c};return r;}
S V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} S V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
S V mul(V a,float k){return v(a.x*k,a.y*k,a.z*k);} S V had(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}
S float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} S V crs(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);} S V nrm(V a){return mul(a,1/sqrtf(dot(a,a)+1e-20f));}
S V mix(V a,V b,float t){return add(mul(a,1-t),mul(b,t));} S float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
S float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);} S float mx(float a,float b){return a>b?a:b;} S float mn(float a,float b){return a<b?a:b;}
S float hsh(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*2147483647u*3u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffffff)/16777216.f;}
S float n2(float a,float b,int z){float fx=floorf(a),fy=floorf(b);int x=fx,y=fy;float u=a-fx,w=b-fy;u=u*u*(3-2*u);w=w*w*(3-2*w);float p=hsh(x,y,z),q=hsh(x+1,y,z),r=hsh(x,y+1,z),s=hsh(x+1,y+1,z);p+=(q-p)*u;r+=(s-r)*u;return p+(r-p)*w;}
typedef struct{V a,b,ba;float r,L;int mat;V col;float seed;}Cp; // mat 0 실 1 놋쇠 2 칠한 나무 3 전구
typedef struct{int n;V p[4],N,e[4],col;float k;}Pl;
static Cp cp[128];static int nc,np;static Pl pl[8];static V tq[4];static int tarp,night;static V LD,LC,AM;
void setobj(const float*a,int n,const float*b,int m,const float*q,int nt){nc=n;np=m;tarp=q[0]>0;night=nt;
 for(int i=0;i<n;i++){const float*p=a+i*12;Cp*c=cp+i;c->a=v(p[0],p[1],p[2]);c->b=v(p[3],p[4],p[5]);c->ba=sub(c->b,c->a);c->L=dot(c->ba,c->ba);c->r=p[6];c->mat=p[7];c->col=v(p[8],p[9],p[10]);c->seed=p[11];}
 for(int i=0;i<m;i++){const float*p=b+i*17;Pl*l=pl+i;l->n=p[0];l->col=v(p[1],p[2],p[3]);l->k=p[4];V c=v(0,0,0);for(int j=0;j<l->n;j++){l->p[j]=v(p[5+j*3],p[6+j*3],p[7+j*3]);c=add(c,mul(l->p[j],1.f/l->n));}
  l->N=nrm(crs(sub(l->p[1],l->p[0]),sub(l->p[2],l->p[0])));for(int j=0;j<l->n;j++){V e=nrm(crs(l->N,sub(l->p[(j+1)%l->n],l->p[j])));if(dot(e,sub(c,l->p[j]))<0)e=mul(e,-1);l->e[j]=e;}}
 for(int j=0;j<4;j++)tq[j]=v(q[1+j*3],q[2+j*3],q[3+j*3]);}
S float icap(const Cp*c,V o,V d){V oa=sub(o,c->a);float r=c->r;
 if(c->L>1e-8f){float bd=dot(c->ba,d),bo=dot(c->ba,oa),rd=dot(d,oa),oo=dot(oa,oa);float a=c->L-bd*bd,b=c->L*rd-bo*bd,k=c->L*oo-bo*bo-r*r*c->L,h=b*b-a*k;if(h<0)return -1;
  float t=(-b-sqrtf(h))/a,y=bo+t*bd;if(y>0&&y<c->L)return t;V oc=y<=0?oa:sub(o,c->b);b=dot(d,oc);k=dot(oc,oc)-r*r;h=b*b-k;return h>0?-b-sqrtf(h):-1;}
 float b=dot(d,oa),k=dot(oa,oa)-r*r,h=b*b-k;return h>0?-b-sqrtf(h):-1;}
S float ipl(const Pl*l,V o,V d,float*sd){float dn=dot(l->N,d);if(fabsf(dn)<1e-5f)return -1;float t=dot(l->N,sub(l->p[0],o))/dn;V q=add(o,mul(d,t));float m=1e9;for(int j=0;j<l->n;j++)m=mn(m,dot(l->e[j],sub(q,l->p[j])));*sd=m;return t;}
static float itarp(V o,V d,float*U,float*W){V q0=sub(tq[0],o),q1=sub(tq[1],o),e10=sub(tq[1],tq[0]),e11=sub(tq[2],tq[1]),e00=sub(tq[3],tq[0]);V qn=crs(e10,sub(tq[3],tq[2]));float a=dot(crs(q0,d),e00),c=dot(qn,d),b=dot(crs(q1,d),e11);b-=a+c;float D=b*b-4*a*c;if(D<0)return -1;D=sqrtf(D);float u1,u2;if(fabsf(c)<1e-7f){u1=-a/b;u2=-1;}else{u1=(-b-copysignf(D,b))/2;u2=a/u1;u1/=c;}
 float best=-1;for(int i=0;i<2;i++){float u=i?u2:u1;if(!(u>=0&&u<=1))continue;V pa=add(q0,mul(e10,u)),pb=mix(e00,e11,u),n=crs(d,pb);float dt=dot(n,n);n=crs(n,pa);float t=dot(n,pb)/dt,w=dot(n,d)/dt;if(t>1e-3f&&w>=0&&w<=1&&(best<0||t<best)){best=t;*U=u;*W=w;}}return best;}
S float F(float x){x=cl(.5f+.5f*x,0,1);return x*x*(3-2*x);}
static V shad(V p,V d,int me){V s=v(1,1,1);float k=.055f;
 for(int i=0;i<nc;i++){if(i==me||cp[i].mat==3)continue;const Cp*c=cp+i;V w=sub(p,c->a);float D=dot(d,w),q=0,t;if(c->L>1e-8f){float B=dot(d,c->ba),E=dot(c->ba,w),den=c->L-B*B;q=cl(den>1e-7f?(E-B*D)/den:0,0,1);t=q*B-D;}else t=-D;if(t<=0)continue;V e=sub(add(w,mul(d,t)),mul(c->ba,q));float ds=sqrtf(dot(e,e)),pw=.004f+t*k;s=mul(s,1-(F((ds+c->r)/pw)-F((ds-c->r)/pw)));}
 for(int i=0;i<np;i++){float sd,t=ipl(pl+i,p,d,&sd);if(t<.004f)continue;float c=F(sd/(.004f+t*k))*pl[i].k;s=had(s,mix(v(1,1,1),pl[i].col,c));}
 if(tarp&&me!=-9){float o=0,u,w;for(int j=0;j<6;j++){float a=j*1.047f;if(itarp(p,nrm(add(d,v(.07f*cosf(a),0,.07f*sinf(a)))),&u,&w)>0)o+=1/6.f;}s=mul(s,1-.8f*o);}
 return s;}
S float ao(V p,V n,int me){float o=1;for(int i=0;i<nc;i++){if(i==me)continue;const Cp*c=cp+i;V w=sub(p,c->a);float h=c->L>1e-8f?cl(dot(w,c->ba)/c->L,0,1):0;V e=sub(w,mul(c->ba,h));float l=sqrtf(dot(e,e));o*=1-.55f*cl(-dot(e,n)/l,0,1)*mn(c->r*c->r/(l*l)*1.6f,1);}return o;}
static V env(V d){V c=mix(v(.05f,.045f,.07f),v(.16f,.18f,.28f),d.y*.5f+.5f);if(night)return mul(c,.5f);float y=mx(d.y,.05f),a=d.x/y,b=d.z/y;float w=ss(-1.5f,-1.35f,a)*(1-ss(-.2f,-.05f,a))*ss(-1.7f,-1.55f,b)*(1-ss(.1f,.25f,b))*(d.y>.05f);w*=1-.75f*(1-ss(.02f,.05f,fabsf(a+.78f)));c=add(c,mul(v(1,.92f,.80f),3.2f*w));w=ss(.6f,1.2f,a)*(1-ss(1.6f,2.4f,a))*(d.y>.05f);return add(c,mul(v(.45f,.6f,1),w*.5f));}
S V glowl(V p,V n){V s=v(0,0,0);for(int i=0;i<nc;i++)if(cp[i].mat==3){V e=sub(cp[i].a,p);float l=dot(e,e)+.02f;s=add(s,mul(cp[i].col,(.35f+.65f*mx(dot(e,n)/sqrtf(l),0))*.16f/l));}return s;}
static V ground(V p,float t){
 if(night){float a=n2(p.x*2.1f,p.z*2.1f,1)*.5f+n2(p.x*5,p.z*5,2)*.5f,b=n2(p.x*38,p.z*16,3),c=n2(p.x*75+b*3,p.z*26,4);float fa=1/(1+t*t*.002f);V al=mul(mix(v(.030f,.075f,.018f),v(.10f,.16f,.045f),b*.55f+c*.45f),.55f+.8f*a);al=mul(al,1-fa*.45f*(1-c));V n=nrm(v((b-.5f)*.9f,1,(c-.5f)*.9f));
  V s=shad(p,LD,-1);V L=add(had(mul(LC,mx(dot(n,LD),0)),s),AM);L=add(L,glowl(p,n));V r=had(al,L);float f=1-expf(-mx(t-11,0)*.09f);return mix(r,v(.035f,.055f,.13f),f);}
 float f=n2(p.x*85+n2(p.x*9,p.z*9,5)*9,p.z*85,6)*.5f+n2(p.x*170,p.z*40+p.x*60,7)*.25f+n2(p.x*40-p.z*90,p.z*150,8)*.25f,g=n2(p.x*1.7f,p.z*1.7f,9)*.6f+n2(p.x*6,p.z*6,10)*.4f;
 V al=mul(v(.105f,.038f,.135f),.55f+.75f*f+.35f*(g-.5f));V n=nrm(v((f-.5f)*.7f,1,(g-.5f)*.12f));float sp=.22f+.95f*expf(-((p.x+.2f)*(p.x+.2f)+(p.z+.1f)*(p.z+.1f))*.085f);
 V L=mul(had(mul(LC,mx(dot(n,LD),0)),shad(p,LD,-1)),sp);return had(al,add(L,mul(AM,ao(p,v(0,1,0),-1)*(.5f+.5f*sp))));}
static V trace(V o,V d,int*id,V*N){float best=60;*id=-1;*N=v(0,1,0);
 if(d.y<-1e-5f){best=-o.y/d.y;*id=-2;}
 for(int i=0;i<nc;i++){float t=icap(cp+i,o,d);if(t>1e-3f&&t<best){best=t;*id=i;}}
 float U=0,W=0;if(tarp){float t=itarp(o,d,&U,&W);if(t>0&&t<best){best=t;*id=150;}}
 V p=add(o,mul(d,best)),c;
 if(*id==-1||best>=60){float h=mx(d.y,0);c=mix(v(.035f,.055f,.13f),v(.008f,.012f,.04f),ss(0,.3f,h));}
 else if(*id==-2)c=ground(p,best);
 else if(*id==150){V a=mix(sub(tq[1],tq[0]),sub(tq[2],tq[3]),W),b=mix(sub(tq[3],tq[0]),sub(tq[2],tq[1]),U);V n=nrm(crs(a,b));if(dot(n,d)>0)n=mul(n,-1);*N=n;float ed=mn(mn(U,1-U),mn(W,1-W));float wv=n2(U*260,W*260,3);V al=mul(v(.78f,.36f,.13f),.86f+.18f*wv+.12f*n2(U*5,W*5,2));
  al=mul(al,1-.45f*(ss(.030f,.034f,ed)*(1-ss(.037f,.041f,ed))));float m=mn(fabsf(U-.5f),fabsf(W-.5f));al=mul(al,1-.18f*(1-ss(.002f,.005f,m)));
  float nl=dot(n,LD);V L=add(mul(LC,mx(nl,0)+.35f*mx(-nl,0)),mul(AM,.9f));c=add(had(al,L),mul(had(al,v(1,.62f,.25f)),.18f));for(int i=0;i<nc;i++)if(cp[i].mat==3){V e=sub(cp[i].a,p);c=add(c,had(al,mul(cp[i].col,.11f/(dot(e,e)+.05f))));}}
 else{const Cp*k=cp+*id;V w=sub(p,k->a);float h=k->L>1e-8f?cl(dot(w,k->ba)/k->L,0,1):0;V n=nrm(sub(w,mul(k->ba,h)));*N=n;V al=k->col;float gl=.15f;
  if(k->mat==3)c=mul(k->col,2.2f*(.55f+.45f*-dot(n,d)));
  else{ if(k->mat==0){V ax=nrm(k->ba),u=nrm(crs(ax,v(.13f,.98f,.21f))),z=crs(ax,u);float an=atan2f(dot(n,z),dot(n,u)),s=h*sqrtf(k->L)/k->r;float q=s*.95f+an*1.0f;float g=cosf(q*2);n=nrm(add(n,mul(ax,-.45f*sinf(q*2))));al=mul(al,.68f+.34f*sqrtf(.5f+.5f*g));gl=.03f;}
   float nl=mx(dot(n,LD),0);V s=nl>0?shad(add(p,mul(n,.003f)),LD,*id):v(0,0,0);V L=add(had(mul(LC,nl),s),mul(AM,(.55f+.45f*n.y)*ao(p,n,*id)));if(night)L=add(L,glowl(p,n));V r=sub(d,mul(n,2*dot(n,d)));float fr=powf(1-mx(-dot(n,d),0),5);
   if(k->mat==1){V e=env(r);if(r.y<-.05f)e=add(e,v(.06f,.025f,.08f));c=add(had(al,mul(e,1.0f)),mul(had(al,L),.35f));float sp=powf(mx(dot(r,LD),0),60)*2.f;c=add(c,mul(had(al,had(LC,s)),sp));}
   else{c=had(al,L);if(k->mat==2){c=add(c,mul(env(r),.04f+.6f*fr));c=add(c,mul(had(LC,s),.5f*powf(mx(dot(r,LD),0),90)));}else c=add(c,mul(al,.10f*fr));}}
 }
 // 앞쪽 색유리 (먼 것부터)
 int us[8]={0};for(int j=0;j<np;j++){int b=-1;float bt=-1,bs=0;for(int i=0;i<np;i++)if(!us[i]){float sd,t=ipl(pl+i,o,d,&sd);if(t>bt){bt=t;b=i;bs=sd;}}if(b<0)break;us[b]=1;if(bt<1e-3f||bt>best||bs<0)continue;
  const Pl*l=pl+b;V n=l->N;if(dot(n,d)>0)n=mul(n,-1);V r=sub(d,mul(n,2*dot(n,d)));V q=add(o,mul(d,bt));float w=(n2(q.x*2.2f,q.z*2.2f,30)-.5f)*.05f;r=nrm(add(r,v(w,0,w)));float fr=.05f+.95f*powf(1-fabsf(dot(n,d)),5);V T=mix(v(1,1,1),l->col,l->k);
  c=add(had(c,T),mul(l->col,.30f*l->k*(1+.8f*expf(-bs*9))));c=add(c,mul(env(r),fr*l->k));*id+=200*(b+1);}
 return c;}
void frame(float*out,int W,int H,const float*c){V P=v(c[0],c[1],c[2]),R=v(c[3],c[4],c[5]),U=v(c[6],c[7],c[8]),Fw=v(c[9],c[10],c[11]);float f=c[12];
 if(night){LD=nrm(v(-.35f,.9f,-.25f));LC=v(.62f,.74f,1.15f);AM=v(.17f,.21f,.36f);}else{LD=nrm(v(-.60f,.95f,-.42f));LC=v(2.9f,2.55f,2.05f);AM=v(.42f,.46f,.62f);}
 float*g=malloc((size_t)W*H*16);
 #define RAY(px,py) nrm(add(Fw,add(mul(R,((px)-W*.5f)/f),mul(U,(H*.5f-(py))/f))))
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int id;V N,k=trace(P,RAY(x+.5f,y+.5f),&id,&N);float*o=out+(y*W+x)*3,*q=g+(y*W+x)*4;o[0]=k.x;o[1]=k.y;o[2]=k.z;q[0]=id;q[1]=N.x;q[2]=N.y;q[3]=N.z;}
 for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){float*q=g+(y*W+x)*4;int of[4]={-1,1,-W,W},e=q[0]>=0&&((int)q[0]%200)<128 && ((int)q[0]%200)!=150;for(int j=0;j<4&&!e;j++)if(q[of[j]*4]!=q[0])e=1;if(!e)continue;
  const float ox[4]={.125f,.625f,.375f,.875f},oy[4]={.625f,.125f,.875f,.375f};V s=v(0,0,0);for(int j=0;j<4;j++){int id;V N,k=trace(P,RAY(x+ox[j],y+oy[j]),&id,&N);s=add(s,v(mn(k.x,3),mn(k.y,3),mn(k.z,3)));}float*o=out+(y*W+x)*3;o[0]=s.x*.25f;o[1]=s.y*.25f;o[2]=s.z*.25f;}
 free(g);}
