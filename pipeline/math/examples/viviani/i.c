// 바다 위 삼각형 섬(또는 나무 책상) 렌더러. 섬=세 변까지 거리로 높이를 정한 지형, 물=얕은 정도로 색이 바뀌는 수면, 물체=볼록 다면체(평면 묶음)와 공. 바닥·판 그림은 tex(skia)에서 읽는다.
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
typedef struct{int n,mat;V N[8];float d[8];V c,col;float R;}Cx; // mat 0 칠 1 나무 2 그림 판 3 불 켜진 창
typedef struct{V c;float r;int mat;V col;}Sp; // mat 0 구슬 1 덤불 2 흙더미
static Cx cx[64];static Sp sp[128];static int nx,ns,TX,mode;static float T[6],En[3][3],TS,tm_;static const float*tex;static V LD,LC,AM;static float dusk;
void setobj(const float*a,int n,const float*b,int m,const float*tri,int md,const float*tx,int txn,float ts,const float*lt){nx=n;ns=m;mode=md;tex=tx;TX=txn;TS=ts;
 for(int i=0;i<n;i++){const float*p=a+i*41;Cx*c=cx+i;c->n=p[0];c->mat=p[1];c->col=v(p[2],p[3],p[4]);c->c=v(p[5],p[6],p[7]);c->R=p[8];for(int j=0;j<c->n;j++){c->N[j]=v(p[9+j*4],p[10+j*4],p[11+j*4]);c->d[j]=p[12+j*4];}}
 for(int i=0;i<m;i++){const float*p=b+i*8;sp[i].c=v(p[0],p[1],p[2]);sp[i].r=p[3];sp[i].mat=p[4];sp[i].col=v(p[5],p[6],p[7]);}
 for(int i=0;i<6;i++)T[i]=tri[i];float gx=(T[0]+T[2]+T[4])/3,gz=(T[1]+T[3]+T[5])/3;
 for(int i=0;i<3;i++){float x0=T[i*2],z0=T[i*2+1],x1=T[(i*2+2)%6],z1=T[(i*2+3)%6],a_=-(z1-z0),b_=x1-x0,l=sqrtf(a_*a_+b_*b_);a_/=l;b_/=l;if((gx-x0)*a_+(gz-z0)*b_<0){a_=-a_;b_=-b_;}En[i][0]=a_;En[i][1]=b_;En[i][2]=-(a_*x0+b_*z0);}
 LD=nrm(v(lt[0],lt[1],lt[2]));LC=v(lt[3],lt[4],lt[5]);AM=v(lt[6],lt[7],lt[8]);tm_=lt[9];dusk=lt[10];}
S float D(float x,float z){float m=1e9;for(int i=0;i<3;i++)m=mn(m,En[i][0]*x+En[i][1]*z+En[i][2]);if(m>=0)return m;float b=1e9;for(int i=0;i<3;i++){float x0=T[i*2],z0=T[i*2+1],ex=T[(i*2+2)%6]-x0,ez=T[(i*2+3)%6]-z0,h=cl(((x-x0)*ex+(z-z0)*ez)/(ex*ex+ez*ez),0,1),u=x-x0-ex*h,w=z-z0-ez*h;b=mn(b,u*u+w*w);}return -sqrtf(b);}
S float hgt(float x,float z,float d){if(d<0)return d*.42f;float e=d+(n2(x*7,z*7,21)-.5f)*.035f;return mn(d*.35f,.045f)+.045f*ss(.125f,.185f,e)+(d>.15f?.012f*(n2(x*3,z*3,22)-.5f):0);}
S float icx(const Cx*c,V o,V d,int*k,float*tx){V w=sub(c->c,o);float b=dot(w,d);if(dot(w,w)-b*b>c->R*c->R)return -1;float a=-1e9,e=1e9;for(int j=0;j<c->n;j++){float nd=dot(c->N[j],d),q=c->d[j]-dot(c->N[j],o);if(fabsf(nd)<1e-8f){if(q<0)return -1;continue;}float t=q/nd;if(nd<0){if(t>a){a=t;*k=j;}}else if(t<e)e=t;if(a>e)return -1;}*tx=e;return a;}
S float isp(const Sp*s,V o,V d){V w=sub(o,s->c);float b=dot(w,d),h=b*b-dot(w,w)+s->r*s->r;return h>0?-b-sqrtf(h):-1;}
S float F(float x){x=cl(.5f+.5f*x,0,1);return x*x*(3-2*x);}
static float shad(V p,int mc,int ms){float s=1;
 for(int i=0;i<nx;i++){if(i==mc)continue;int k;float e,t=icx(cx+i,p,LD,&k,&e);if(t<-1e8f||e<=1e-3f||t==-1)continue;float a=mx(t,0);if(e<=a)continue;s*=1-ss(0,.012f+a*.10f,e-a);}
 for(int i=0;i<ns;i++){if(i==ms)continue;V w=sub(sp[i].c,p);float t=dot(w,LD);if(t<=0)continue;float ds=sqrtf(mx(dot(w,w)-t*t,0)),pw=.006f+t*.07f;s*=1-F((sp[i].r-ds)/pw);}
 return s;}
S float ao(V p,int mc,int ms){float o=1;for(int i=0;i<nx;i++){if(i==mc)continue;const Cx*c=cx+i;V w=sub(c->c,p);if(dot(w,w)>(c->R+.2f)*(c->R+.2f)||c->c.y<p.y-.0f)continue;float m=-1e9;for(int j=0;j<c->n;j++)if(c->N[j].y>-.9f&&c->N[j].y<.9f)m=mx(m,dot(c->N[j],p)-c->d[j]);o*=1-.45f*(1-ss(0,.09f,m));}
 for(int i=0;i<ns;i++){if(i==ms)continue;V w=sub(sp[i].c,p);float l=dot(w,w);o*=1-.5f*mn(sp[i].r*sp[i].r/l,1)*cl(w.y/sqrtf(l)+.3f,0,1);}return o;}
static V sky(V d){float h=mx(d.y,0);V c=mix(mix(v(.62f,.74f,.86f),v(1.0f,.46f,.20f),dusk),mix(v(.10f,.27f,.62f),v(.16f,.16f,.38f),dusk),ss(0,.75f,h));
 if(mode==1){c=mul(mix(v(.42f,.36f,.30f),v(.36f,.40f,.46f),h),.6f);float y=mx(d.y,.05f),a=d.x/y,b=d.z/y;float w=ss(-1.5f,-1.35f,a)*(1-ss(-.2f,-.05f,a))*ss(-1.7f,-1.55f,b)*(1-ss(.1f,.25f,b));c=add(c,mul(v(1,.95f,.86f),2.2f*w));}return c;}
S int over(float px,float pz,float*c){float X=(px/TS*.5f+.5f)*TX-.5f,Z=(pz/TS*.5f+.5f)*TX-.5f;if(!(X>0&&Z>0&&X<TX-1&&Z<TX-1))return 0;int x=X,z=Z;float u=X-x,w=Z-z;const float*q=tex+(z*TX+x)*4;for(int k=0;k<4;k++)c[k]=(q[k]*(1-u)+q[k+4]*u)*(1-w)+(q[k+TX*4]*(1-u)+q[k+4+TX*4]*u)*w;return c[3]>0;}
S V wood(float u,float w,V a,V b){float g=n2(u*1.6f+n2(u*.9f,w*2,41)*1.5f,w*16+n2(u*2,w*3,40)*2,42)*.55f+n2(u*9,w*75,43)*.45f;return mix(a,b,g);}
static V land(V p,float d){float a=n2(p.x*2.2f,p.z*2.2f,1)*.6f+n2(p.x*6,p.z*6,2)*.4f,g=n2(p.x*46,p.z*46,3)*.5f+n2(p.x*95,p.z*95,4)*.5f,e=d+(n2(p.x*7,p.z*7,21)-.5f)*.035f+(g-.5f)*.03f;
 V sand=mul(v(.80f,.63f,.40f),.86f+.20f*g);sand=mul(sand,1-.38f*(1-ss(.0f,.055f,d+(a-.5f)*.03f)));V gr=mul(mix(v(.10f,.25f,.035f),v(.25f,.42f,.07f),a),.62f+.72f*g);float k=ss(.135f,.165f,e);V al=mix(sand,gr,k);
 V n=nrm(v((g-.5f)*.55f*k+(n2(p.x*60,p.z*60,5)-.5f)*.2f,1,(n2(p.x*46,p.z*46,6)-.5f)*.55f*k));
 float c[4];if(over(p.x,p.z,c))al=add(mul(al,1-c[3]),mul(v(c[0],c[1],c[2]),.80f+.36f*g));
 float s=shad(p,-1,-1);return had(al,add(mul(LC,mx(dot(n,LD),0)*s),mul(AM,ao(p,-1,-1))));}
static V sea(V p,V d,float D_){float dp=mx(-D_*.42f,0);float t=tm_;
 float w1=n2(p.x*3+t*.35f,p.z*5-t*.25f,11),w2=n2(p.x*9-t*.5f,p.z*13+t*.4f,12),w3=n2(p.x*24+t*.9f,p.z*30-t*.7f,13);float e=.01f;
 float nx_=(n2((p.x+e)*3+t*.35f,p.z*5-t*.25f,11)-w1)*4+(n2((p.x+e)*9-t*.5f,p.z*13+t*.4f,12)-w2)*2+(n2((p.x+e)*24+t*.9f,p.z*30-t*.7f,13)-w3)*.9f;
 float nz=(n2(p.x*3+t*.35f,(p.z+e)*5-t*.25f,11)-w1)*4+(n2(p.x*9-t*.5f,(p.z+e)*13+t*.4f,12)-w2)*2+(n2(p.x*24+t*.9f,(p.z+e)*30-t*.7f,13)-w3)*.9f;
 V n=nrm(v(-nx_*.75f,1,-nz*.75f));float s=shad(p,-1,-1);
 float ca=1-fabsf(n2(p.x*7+nx_*2+t*.3f,p.z*7+nz*2-t*.2f,14)*2-1);ca=powf(ca,5);
 V bot=mul(v(.56f,.47f,.33f),1+.8f*ca*expf(-dp*5));V tr=v(expf(-dp*15),expf(-dp*3.6f),expf(-dp*2.3f));V sc=v(.008f,.150f,.300f);V c=add(had(bot,tr),had(sc,sub(v(1,1,1),tr)));c=had(c,add(mul(LC,.62f*(.25f+.75f*s)),mul(AM,.9f)));c=mul(c,.86f+.28f*w1);
 V r=sub(d,mul(n,2*dot(n,d)));r.y=fabsf(r.y);float fr=.02f+.98f*powf(1-mx(-dot(n,d),0),5);c=add(c,mul(sky(r),fr*.9f));float gl=powf(mx(dot(r,LD),0),22);c=add(c,mul(LC,gl*.03f*s));
 float q=-D_,a=n2(p.x*5,p.z*5,15),f=n2(p.x*30+t*.4f,p.z*30,16)*.55f+n2(p.x*70,p.z*70-t*.5f,17)*.45f;float l0=.035f+.022f*sinf(t*1.7f+a*5),l1=.13f+.03f*sinf(t*1.1f+a*6+1);
 float fo=(1-ss(l0*.6f,l0*1.15f,q))*ss(.25f,.5f,f+.25f)+.75f*ss(.018f,.004f,fabsf(q-l1))*ss(.42f,.6f,f);fo=cl(fo,0,1)*.85f;
 V fc=mul(v(.86f,.9f,.92f),1);fc=had(fc,add(mul(LC,.75f*s),AM));return mix(c,fc,fo);}
static V trace(V o,V d,int*id,V*N){float best=80;*id=-1;*N=v(0,1,0);int face=0,kk;float ex;V c;
 for(int i=0;i<nx;i++){float t=icx(cx+i,o,d,&kk,&ex);if(t>1e-3f&&t<best){best=t;*id=i;face=kk;}}
 for(int i=0;i<ns;i++){float t=isp(sp+i,o,d);if(t>1e-3f&&t<best){best=t;*id=100+i;}}
 if(d.y<-1e-4f){float t0=-o.y/d.y;if(mode==1){if(t0<best){best=t0;*id=-2;}}
  else{float ta=(.115f-o.y)/d.y;V p=add(o,mul(d,t0));float dd=D(p.x,p.z);int hit=0;V pa=add(o,mul(d,ta));if(ta<best&&(dd>-.02f||D(pa.x,pa.z)>-.02f)){float pt=ta,ph=.115f;for(int i=1;i<=14;i++){float t=ta+(t0-ta)*i/14;V q=add(o,mul(d,t));float D1=D(q.x,q.z),h=q.y-hgt(q.x,q.z,D1);if(h<0&&D1>0){t=pt+(t-pt)*ph/(ph-h);if(t<best){best=t;*id=-3;}hit=1;break;}pt=t;ph=h;}}
   if(!hit&&t0<best){best=t0;*id=-2;}}}
 V p=add(o,mul(d,best));
 if(*id==-1)return sky(d);
 if(*id==-3)return land(p,D(p.x,p.z));
 if(*id==-2){if(mode==0)return sea(p,d,D(p.x,p.z));
  float pl=floorf(p.z/.62f+.31f),jz=fabsf(p.z/.62f+.31f-pl-.5f);V al=wood(p.x+pl*3.7f,p.z+pl*1.3f,v(.060f,.028f,.013f),v(.190f,.100f,.048f));al=mul(al,1-.6f*ss(.485f,.495f,jz));float sp_=.45f+.7f*expf(-(p.x*p.x+p.z*p.z)*.09f);
  V L=add(mul(LC,LD.y*shad(p,-1,-1)*sp_),mul(AM,ao(p,-1,-1)));c=had(al,L);V r=v(d.x+(n2(p.x*4,p.z*50,44)-.5f)*.08f,-d.y,d.z);return add(c,mul(sky(r),.05f));}
 V n,al;int mat,mc=-1,ms=-1;float g2=.05f,em=0;
 if(*id<100){mc=*id;const Cx*k=cx+mc;n=k->N[face];al=k->col;mat=k->mat;
  float m1=1e9;int j1=-1;for(int j=0;j<k->n;j++)if(j!=face){float q=k->d[j]-dot(k->N[j],p);if(q<m1){m1=q;j1=j;}}if(j1>=0&&m1<.009f)n=nrm(add(n,mul(k->N[j1],(1-m1/.009f)*.8f)));
  if(mat==1){al=mul(wood(p.x+k->c.x*3,p.z*1.5f+p.y,v(.62f,.62f,.62f),v(1.15f,1.12f,1.08f)),1);al=had(al,k->col);}
  if(mat==2&&n.y>.5f){float q[4];al=mul(al,.95f+.10f*n2(p.x*60,p.z*60,45));if(over(p.x,p.z,q))al=add(mul(al,1-q[3]),mul(v(q[0],q[1],q[2]),1));}
  if(mat==3)em=1;if(mat==4){float q=n2(p.x*70,p.z*70+p.y*50,46);al=mul(al,.75f+.5f*q);n=nrm(add(n,v((q-.5f)*.5f,0,(n2(p.x*70,p.z*70,47)-.5f)*.5f)));g2=0;}
 }else{ms=*id-100;const Sp*k=sp+ms;n=nrm(sub(p,k->c));al=k->col;mat=10+k->mat;
  if(k->mat==1){float f=60,q=n2(n.x*7+n.y*3+ms,n.z*7-n.y*4,31)*.5f+n2(n.x*16+n.y*9,n.z*16+ms,32)*.5f;(void)f;al=mul(al,.45f+1.0f*q);n=nrm(add(n,v((q-.5f)*1.1f,0,(n2(n.x*13,n.z*13,33)-.5f)*1.1f)));g2=0;}
  if(k->mat==2){float q=n2(p.x*75,p.z*75,34)*.5f+n2(p.x*150,p.z*150,35)*.5f;al=mul(al,.70f+.6f*q);n=nrm(add(n,v((q-.5f)*.6f,0,(n2(p.x*75,p.z*75,36)-.5f)*.6f)));g2=0;}}
 *N=n;float nl=mx(dot(n,LD),0),s=nl>0?shad(add(p,mul(n,.003f)),mc,ms):0;V L=add(mul(LC,nl*s),mul(AM,(.62f+.38f*n.y)*ao(p,mc,ms)));if(n.y<.6f)L=add(L,mul(LC,.07f));c=had(al,L);
 if(g2>0){V r=sub(d,mul(n,2*dot(n,d)));float fr=g2*.7f+.5f*powf(1-mx(-dot(n,d),0),5);if(r.y<0)r.y=-r.y*.3f;c=add(c,mul(sky(r),fr));c=add(c,mul(LC,.35f*s*powf(mx(dot(r,LD),0),70)));}
 if(em>0)c=add(c,mul(v(1.7f,.95f,.32f),dusk));
 return c;}
void frame(float*out,int W,int H,const float*c){V P=v(c[0],c[1],c[2]),R=v(c[3],c[4],c[5]),U=v(c[6],c[7],c[8]),Fw=v(c[9],c[10],c[11]);float f=c[12];
 int*g=malloc((size_t)W*H*4);
 #define RAY(px,py) nrm(add(Fw,add(mul(R,((px)-W*.5f)/f),mul(U,(H*.5f-(py))/f))))
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int id;V N,k=trace(P,RAY(x+.5f,y+.5f),&id,&N);float*o=out+(y*W+x)*3;o[0]=k.x;o[1]=k.y;o[2]=k.z;g[y*W+x]=id*64+(int)(N.x*3+N.y*9+N.z*27+20);}
 float*cc=malloc((size_t)W*H*4);for(int i=0;i<W*H;i++)cc[i]=out[i*3]+out[i*3+1]+out[i*3+2];
 for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){int i=y*W+x,of[4]={-1,1,-W,W},e=0;for(int j=0;j<4&&!e;j++)if(g[i+of[j]]!=g[i]||fabsf(cc[i+of[j]]-cc[i])>.16f+.16f*cc[i])e=1;if(!e)continue;
  const float ox[4]={.125f,.625f,.375f,.875f},oy[4]={.625f,.125f,.875f,.375f};V s=v(0,0,0);for(int j=0;j<4;j++){int id;V N,k=trace(P,RAY(x+ox[j],y+oy[j]),&id,&N);s=add(s,v(mn(k.x,2.5f),mn(k.y,2.5f),mn(k.z,2.5f)));}float*o=out+i*3;o[0]=s.x*.25f;o[1]=s.y*.25f;o[2]=s.z*.25f;}
 free(g);free(cc);}
