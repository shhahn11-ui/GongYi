// 나무 책상 위 굴림대 렌더러: 거리함수(SDF) 추적. 물체 16개까지, 물체마다 상자 검사로 빠르게.
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct{float x,y,z;}V;
#define S static inline
S V v(float a,float b,float c){V r={a,b,c};return r;}
S V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} S V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
S V mul(V a,float k){return v(a.x*k,a.y*k,a.z*k);} S V had(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}
S float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} S V nrm(V a){return mul(a,1/sqrtf(dot(a,a)+1e-20f));}
S V mix(V a,V b,float t){return add(mul(a,1-t),mul(b,t));} S float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
S float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);} S float mx(float a,float b){return a>b?a:b;} S float mn(float a,float b){return a<b?a:b;}
// 물체: 종류 0 뢸로 n각 기둥 1 상자 2 원기둥(z축) 3 커피잔 4 공
typedef struct{int ty,mat,n;V c;float cs,sn,a,b,h,r;V col;V lo,hi;float vx[9],vy[9];float seed;}O;
static O ob[24];static int no;static float tableY=0,wallZ=-3.2;static int hasT=1;
S float hsh(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*2147483647u*3u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffffff)/16777216.f;}
S float ns(V p){float fx=floorf(p.x),fy=floorf(p.y),fz=floorf(p.z);int x=fx,y=fy,z=fz;float u=p.x-fx,w=p.y-fy,t=p.z-fz;u=u*u*(3-2*u);w=w*w*(3-2*w);t=t*t*(3-2*t);
 #define L(a,b,k) ((a)+((b)-(a))*(k))
 return L(L(L(hsh(x,y,z),hsh(x+1,y,z),u),L(hsh(x,y+1,z),hsh(x+1,y+1,z),u),w),L(L(hsh(x,y,z+1),hsh(x+1,y,z+1),u),L(hsh(x,y+1,z+1),hsh(x+1,y+1,z+1),u),w),t);}
S V loc(const O*o,V p){V q=sub(p,o->c);return v(q.x*o->cs+q.y*o->sn,-q.x*o->sn+q.y*o->cs,q.z);}
S float ext(float d2,float z,float h,float r){float a=d2+r,b=fabsf(z)-h+r;float q=mn(mx(a,b),0);a=mx(a,0);b=mx(b,0);return q+sqrtf(a*a+b*b)-r;}
S float sdo(const O*o,V p){V q=loc(o,p);
 if(o->ty==0){float m=0;for(int i=0;i<o->n;i++){float dx=q.x-o->vx[i],dy=q.y-o->vy[i],k=dx*dx+dy*dy;if(k>m)m=k;}return ext(sqrtf(m)-o->a,q.z,o->h,o->r);}
 if(o->ty==1){float x=fabsf(q.x)-o->a+o->r,y=fabsf(q.y)-o->b+o->r,z=fabsf(q.z)-o->h+o->r;float i=mn(mx(x,mx(y,z)),0);x=mx(x,0);y=mx(y,0);z=mx(z,0);return i+sqrtf(x*x+y*y+z*z)-o->r;}
 if(o->ty==2)return ext(sqrtf(q.x*q.x+q.y*q.y)-o->a,q.z,o->h,o->r);
 if(o->ty==4)return sqrtf(dot(q,q))-o->a;
 {float R=sqrtf(q.x*q.x+q.z*q.z),y=q.y;float w=o->a*(.86f+.14f*ss(-o->b,o->b*.6f,y)); // 잔
  float d=ext(R-w,y,o->b,.06f),in=mx(R-(w-.035f),-(y+o->b-.06f));d=mx(d,-in);
  float X=q.x-o->a*.97f,Y=y*.88f;float k=sqrtf(X*X+Y*Y)-o->b*.55f;float t=sqrtf(k*k+q.z*q.z)-.036f;t=mx(t,-(R-w+.02f));
  return mn(d,t)*.92f;}}
S float cof(const O*o,V p){V q=loc(o,p);float R=sqrtf(q.x*q.x+q.z*q.z);float w=o->a*(.86f+.14f*ss(-o->b,o->b*.6f,q.y))-.03f;return mx(R-w,fabsf(q.y-o->b*.60f)-o->b*.22f);} // 커피
S int box(const O*o,V p,V i,float g,float*a,float*b){float t0=*a,t1=*b,k0,k1;
 k0=(o->lo.x-g-p.x)*i.x;k1=(o->hi.x+g-p.x)*i.x;t0=mx(t0,mn(k0,k1));t1=mn(t1,mx(k0,k1));k0=(o->lo.y-g-p.y)*i.y;k1=(o->hi.y+g-p.y)*i.y;t0=mx(t0,mn(k0,k1));t1=mn(t1,mx(k0,k1));
 k0=(o->lo.z-g-p.z)*i.z;k1=(o->hi.z+g-p.z)*i.z;t0=mx(t0,mn(k0,k1));t1=mn(t1,mx(k0,k1));*a=t0;*b=t1;return t0<t1;}
S V inv(V d){return v(1/(fabsf(d.x)<1e-7f?1e-7f:d.x),1/(fabsf(d.y)<1e-7f?1e-7f:d.y),1/(fabsf(d.z)<1e-7f?1e-7f:d.z));}
// 가장 가까운 물체 (id: -1 없음, -2 책상, -3 벽, 0.. 물체, +100 커피)
static float hit(V p,V d,float tm,int*id){V i=inv(d);float best=tm;*id=-1;
 if(hasT&&d.y<-1e-5f){float t=(tableY-p.y)/d.y;if(t>1e-3f&&t<best&&p.z+d.z*t>wallZ){best=t;*id=-2;}}
 if(d.z<-1e-5f){float t=(wallZ-p.z)/d.z;if(t>1e-3f&&t<best){best=t;*id=-3;}}
 for(int k=0;k<no;k++){const O*o=ob+k;float a=1e-3f,b=best;if(!box(o,p,i,.002f,&a,&b))continue;float t=a;for(int s=0;s<90&&t<b;s++){V q=add(p,mul(d,t));float e=sdo(o,q);int c=0;if(o->ty==3){float g=cof(o,q);if(g<e){e=g;c=1;}}if(e<.00035f+t*.00006f){best=t;*id=k+c*100;break;}t+=e;}}
 return best;}
static float shad(V p,V d,float k,float tm){V i=inv(d);float r=1;for(int j=0;j<no;j++){const O*o=ob+j;float a=.004f,b=tm;if(!box(o,p,i,.35f,&a,&b))continue;float t=a+.002f,ph=1e9;for(int s=0;s<40&&t<b;s++){float e=sdo(o,add(p,mul(d,t)));if(e<.0006f)return 0;float w=e/(.012f+t/k);if(w<r)r=w;t+=cl(e,.012f,.4f);}}
 r=cl(r,0,1);return r*r*(3-2*r);}
S float mapall(V p,float m){for(int j=0;j<no;j++){const O*o=ob+j;float gx=mx(mx(o->lo.x-p.x,p.x-o->hi.x),0),gy=mx(mx(o->lo.y-p.y,p.y-o->hi.y),0),gz=mx(mx(o->lo.z-p.z,p.z-o->hi.z),0);if(gx*gx+gy*gy+gz*gz>m*m)continue;m=mn(m,sdo(o,p));}
 if(hasT)m=mn(m,p.y-tableY);return mn(m,p.z-wallZ);}
S float ao(V p,V n){float o=0,w=1;const float H[4]={.03f,.09f,.22f,.45f};for(int i=0;i<4;i++){float d=mapall(add(p,mul(n,H[i])),H[i]);o+=(H[i]-d)/H[i]*w*.34f;w*=.8f;}return cl(1-o,.06f,1);}
static V LD,LC,AM;static float expo=1;
S float fb(V p,int o){float s=0,a=.5f;for(int i=0;i<o;i++){s+=a*ns(p);p=mul(p,2.03f);p.x+=17.1f;a*=.5f;}return s;}
S V wood(V p,V c0,V c1,float scale,float*rough,float t){float fa=1-ss(4.2f,8.5f,t/scale); // 결이 x방향
 V q=v(p.x*.55f*scale,p.y*5*scale,p.z*5*scale);float w=fb(v(p.x*.5f*scale,p.y*2*scale,p.z*2*scale),3);float g=sinf((q.z+q.y*.8f+w*5.5f)*6.0f)*.5f+.5f;g=g*g;
 float f=fa>0?mix(v(.36f,0,0),v(fb(v(p.x*6*scale,p.y*90*scale,p.z*90*scale),2),0,0),fa).x:.36f;float por=ss(.62f,.75f,ns(v(p.x*9*scale,p.y*170*scale,p.z*170*scale)))*fa;V c=mix(c0,c1,cl(.62f*g*.75f+.55f*(f-.2f),0,1));*rough=por;return mul(c,(1-.22f*por)*(.90f+.22f*w));}
static V env(V d){ // 창문 빛 상자가 있는 방
 float h=d.y*.5f+.5f;V c=mix(v(.10f,.075f,.05f),v(.16f,.20f,.19f),h);
 if(d.y>-.05f){float a=d.x/(fabsf(d.z)+.35f),b=d.y/(fabsf(d.z)+.35f);if(d.z>-.2f){float w=ss(-1.55f,-1.45f,a)*(1-ss(-.45f,-.35f,a))*ss(.35f,.43f,b)*(1-ss(1.75f,1.9f,b));w*=1-.8f*(1-ss(.025f,.045f,fabsf(a+.95f)));w*=1-.8f*(1-ss(.025f,.045f,fabsf(b-1.05f)));c=add(c,mul(v(1,.93f,.82f),w*3.4f));float w2=ss(.7f,1.3f,a)*(1-ss(1.9f,2.5f,a))*ss(-.1f,.3f,b);c=add(c,mul(v(.5f,.7f,.9f),w2*.35f));}}
 return c;}
static V wallc(V p){float a=fb(v(p.x*1.1f,p.y*1.1f,3),4),f=ns(v(p.x*70,p.y*70,5))*.5f+ns(v(p.x*150,p.y*150,9))*.5f;V c=mul(v(.052f,.150f,.128f),.80f+.40f*a+.05f*(f-.5f));return c;}
static V normo(const O*o,V p,int cf){float e=.0006f;
 #define F(q) (cf?cof(o,q):sdo(o,q))
 V a=v(1,-1,-1),b=v(-1,-1,1),c=v(-1,1,-1),d=v(1,1,1);return nrm(add(add(mul(a,F(add(p,mul(a,e)))),mul(b,F(add(p,mul(b,e))))),add(mul(c,F(add(p,mul(c,e)))),mul(d,F(add(p,mul(d,e)))))));}
static V shade(V p,V d,float t,int id,int dep,V*N){
 V n,alb;float spec=.04f,gl=60,refl=0,met=0;float por=0;
 if(id==-1){*N=v(0,0,0);return env(d);}
 if(id==-2){n=v(0,1,0);float pl=floorf((p.z+40)/.62f);float fz=(p.z+40)/.62f-pl;V q=v(p.x+pl*7.3f,pl*3.1f,p.z);alb=wood(q,v(.50f,.315f,.165f),v(.30f,.165f,.075f),1.f,&por,t);alb=mul(alb,.88f+.24f*hsh(pl,3,1));float ed=mn(fz,1-fz)*.62f;alb=mul(alb,.35f+.65f*ss(.0f,.012f,ed));refl=.5f;n=nrm(v((ns(v(p.x*3,1,p.z*30))-.5f)*.03f,1,(ns(v(p.x*3,7,p.z*30))-.5f)*.05f));}
 else if(id==-3){n=v(0,0,1);alb=wallc(p);}
 else{int cf=id>=100;const O*o=ob+id%100;n=normo(o,p,cf);V q=loc(o,p);alb=o->col;
  if(cf){alb=v(.105f,.040f,.014f);refl=1;float R=sqrtf(q.x*q.x+q.z*q.z)/o->a;alb=mix(alb,v(.42f,.22f,.09f),ss(.70f,.92f,R)*.7f);}
  else if(o->mat==0){ // 색칠한 나무: 앞면에 나이테가 비침
   refl=.75f;float R=sqrtf((q.x+.13f)*(q.x+.13f)+(q.y-.08f)*(q.y-.08f)*1.2f);float w=fb(v(q.x*2.2f+o->seed,q.y*2.2f,q.z*.5f),3);float g=sinf((R*26+w*7)*2.0f)*.5f+.5f;float fr=fabsf(n.z)>.7f?1:.25f;alb=mul(alb,1-.20f*fr*g*g+.03f);if(fabsf(n.z)>.7f)alb=mul(alb,.96f+.08f*ns(v(q.x*60,q.y*60,o->seed)));}
  else if(o->mat==1){V k=v(q.x+o->seed,q.y,q.z);alb=wood(k,o->col,mul(had(o->col,v(1,.82f,.65f)),.62f),1.3f,&por,t);refl=.35f;}
  else if(o->mat==2){refl=1;}
  else if(o->mat==3){met=1;refl=1; // 동전/금속: 테두리 돋을새김
   if(o->ty==0){float m=0;for(int i=0;i<o->n;i++){float dx=q.x-o->vx[i],dy=q.y-o->vy[i];m=mx(m,dx*dx+dy*dy);}float e=o->a-sqrtf(m);float R=sqrtf(q.x*q.x+q.y*q.y),A=atan2f(q.y,q.x);
    if(fabsf(n.z)>.6f){float rim=ss(.050f,.062f,e)*(1-ss(.062f,.074f,e));float gx=q.x/(R+1e-5f),gy=q.y/(R+1e-5f);float b=-rim*.9f;float k=A*7/6.28318f-.25f*7;k=(k-floorf(k+.5f))*6.28318f/7;float px=R*cosf(k)-.27f,py=R*sinf(k);float pr=sqrtf(px*px+py*py);float bd=ss(.040f,.034f,pr)*pr/.036f; // 점 7개
      float rr=R-.17f;float ring=ss(.02f,.0f,fabsf(rr))*rr/.02f*1.2f; b+=ring;float gx2=gx,gy2=gy;V ln=v(gx*b,gy*b,0);float aa=A-k;ln.x+=bd*(px*cosf(aa)-py*sinf(aa))/(pr+1e-5f)*.8f;ln.y+=bd*(px*sinf(aa)+py*cosf(aa))/(pr+1e-5f)*.8f;
      ln=v(ln.x*o->cs-ln.y*o->sn,ln.x*o->sn+ln.y*o->cs,0);n=nrm(add(n,ln));}}
   }
 }
 *N=n;float nl=dot(n,LD);V P=add(p,mul(n,.002f));float sh=0;if(nl>0)sh=shad(P,LD,9.f,6);
 float a=dep?.8f:ao(P,n);
 // 창틀 모양 햇살
 float gob=1;{float u=p.x-p.z*LD.x/LD.z,w=p.y-(p.z)*LD.y/LD.z;u=u+.0f;w=w;float s=.16f;float gg=ss(-3.4f-s,-3.4f+s,u)*(1-ss(4.2f-s,4.2f+s,u));gob=.35f+.65f*gg;if(id==-3){float x=p.x+p.y*.28f;float g1=ss(-2.4f,-2.1f,x)*(1-ss(.9f,1.2f,x))*ss(1.3f,1.55f,p.y)*(1-ss(4.3f,4.6f,p.y));g1*=1-.75f*(1-ss(.04f,.16f,fabsf(x+.65f)));g1*=1-.75f*(1-ss(.04f,.16f,fabsf(p.y-2.95f)));gob=.13f+.75f*g1;}}
 V dif=mul(LC,mx(nl,0)*sh*gob);float up=n.y*.5f+.5f;V am=mul(AM,.45f+.55f*up);am=add(am,mul(v(.24f,.15f,.08f),(1-up)*.8f));am=add(am,mul(v(.13f,.15f,.16f),mx(n.z,0)));dif=add(dif,mul(am,a));
 V c=met?v(0,0,0):had(alb,dif);
 if(refl>0){float nv=mx(-dot(n,d),0);float fr=.04f+.96f*powf(1-nv,5);V r=sub(d,mul(n,2*dot(n,d)));V rc=env(r);if(!dep){int j;float tt=hit(P,r,8,&j);if(j!=-1){V M;V q=add(P,mul(r,tt));V k=shade(q,r,tt,j,1,&M);rc=(j==-3)?add(mul(k,.6f),mul(env(r),.55f)):k;}}
  float occ=cl(a*1.3f,0,1);
  if(met){V q=sub(p,ob[id%100].c);float R=sqrtf(q.x*q.x+q.y*q.y)+1e-4f,A=atan2f(q.y,q.x);float br=ns(v(R*150,3,1))*.5f+ns(v(R*60,8,1))*.5f;float k=cosf(2*(A-2.1f-1.2f*d.x));float sh2=powf(.5f+.5f*k,5)*(.75f+.5f*br);float til=dot(n,nrm(v(-.45f,.62f,.64f)));V bs=mix(v(.20f,.23f,.24f),v(1.0f,.95f,.86f),cl(sh2*.62f+.75f*(til-.62f)*2.2f+.16f,0,1.15f));c=add(c,mul(had(alb,bs),(.35f+.65f*occ)*(.62f+.38f*sh)));float hh=powf(mx(dot(n,nrm(sub(LD,d))),0),70)*sh*2.2f;c=add(c,mul(had(alb,LC),hh*.5f));c=add(c,had(alb,mul(dif,.30f)));}
  else {c=add(c,mul(rc,fr*refl*(1-.7f*por)*occ));float g2=id==-2?40:150;c=add(c,mul(LC,powf(mx(dot(n,nrm(sub(LD,d))),0),g2)*sh*refl*(id==-2?.05f:.28f)));}}
 return c;}
void setobj(const float*a,int n){no=n;for(int i=0;i<n;i++){const float*p=a+i*16;O*o=ob+i;o->ty=p[0];o->mat=p[1];o->n=p[2];o->c=v(p[3],p[4],p[5]);o->cs=cosf(p[6]);o->sn=sinf(p[6]);o->a=p[7];o->b=p[8];o->h=p[9];o->r=p[10];o->col=v(p[11],p[12],p[13]);o->seed=p[14];
  float B;if(o->ty==0){float R=o->a/(2*cosf(3.14159265f/(2*o->n)));for(int k=0;k<o->n;k++){float t=1.57079633f+6.2831853f*k/o->n;o->vx[k]=R*cosf(t);o->vy[k]=R*sinf(t);}o->lo=v(-R,-R,-o->h);o->hi=v(R,R,o->h);}
  else if(o->ty==1){float x=fabsf(o->a*o->cs)+fabsf(o->b*o->sn),y=fabsf(o->a*o->sn)+fabsf(o->b*o->cs);o->lo=v(-x,-y,-o->h);o->hi=v(x,y,o->h);}
  else if(o->ty==2){o->lo=v(-o->a,-o->a,-o->h);o->hi=v(o->a,o->a,o->h);}else if(o->ty==4){o->lo=v(-o->a,-o->a,-o->a);o->hi=v(o->a,o->a,o->a);}
  else{B=o->a*1.7f+o->b*.4f;o->lo=v(-B,-o->b-.1f,-o->a-.02f);o->hi=v(B,o->b+.1f,o->a+.02f);}
  o->lo=add(o->lo,o->c);o->hi=add(o->hi,o->c);}}
// cam: 위치3 오른쪽3 위3 앞3 초점 | 책상유무
void frame(float*out,int W,int H,const float*c,int table){hasT=table;V P=v(c[0],c[1],c[2]),R=v(c[3],c[4],c[5]),U=v(c[6],c[7],c[8]),Fw=v(c[9],c[10],c[11]);float f=c[12];
 LD=nrm(v(-.62f,.95f,.62f));LC=v(2.55f,2.15f,1.62f);AM=v(.36f,.42f,.44f);
 float*g=malloc(W*H*5*4);
 #define RAY(px,py) nrm(add(Fw,add(mul(R,((px)-W*.5f)/f),mul(U,(H*.5f-(py))/f))))
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){V d=RAY(x+.5f,y+.5f),N;int id;float t=hit(P,d,40,&id);V k=shade(add(P,mul(d,t)),d,t,id,0,&N);float*o=out+(y*W+x)*3,*q=g+(y*W+x)*5;o[0]=k.x;o[1]=k.y;o[2]=k.z;q[0]=id;q[1]=N.x;q[2]=N.y;q[3]=N.z;q[4]=mn(k.x+k.y+k.z,4);}
 float*cp=malloc(W*H*3*4);memcpy(cp,out,W*H*12);
 for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){float*q=g+(y*W+x)*5;int e=q[0]==-2;int of[4]={-1,1,-W,W};for(int j=0;j<4&&!e;j++){float*w=q+of[j]*5;if(w[0]!=q[0]||w[1]*q[1]+w[2]*q[2]+w[3]*q[3]<.93f||fabsf(w[4]-q[4])>.30f*(w[4]+q[4])*.5f+.04f)e=1;}
  if(!e)continue;const float ox[5]={.125f,.625f,.375f,.875f,.5f},oy[5]={.625f,.125f,.875f,.375f,.5f};V s=v(0,0,0);for(int j=0;j<4;j++){V d=RAY(x+ox[j],y+oy[j]),N;int id;float t=hit(P,d,40,&id);V k=shade(add(P,mul(d,t)),d,t,id,0,&N);s=add(s,v(mn(k.x,3),mn(k.y,3),mn(k.z,3)));}
  float*o=out+(y*W+x)*3;o[0]=s.x*.25f;o[1]=s.y*.25f;o[2]=s.z*.25f;}
 free(g);free(cp);}
