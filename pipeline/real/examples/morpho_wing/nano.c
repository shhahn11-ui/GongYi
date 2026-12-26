#include "v.h"
// the nano forest on a scale: ridges along y, height z up, um. everything with y<0 is cut away
#define PT .70f
#define NS 9
#define DZ .196f
static F TM,FW,GL,WET,ZLQ,FOGK,DARK,TOPD;static V CO;
static inline F bx(F x,F z,F a,F b,F r){F X=fabsf(x)-a+r,Z=fabsf(z)-b+r;return hypotf(mx(X,0),mx(Z,0))+mn(mx(X,Z),0)-r;}
static inline F cutf(int i){return .16f*h3(i,3,3)+0;}
static inline F xc(int i,F y){return i*PT+.034f*sinf(y*.9f+i*2.4f)+.018f*sinf(y*2.7f+i*5.1f);}
typedef struct{F d;int m;F e;}DD; // m 0 stem 1 shelf 2 base ; e shelf index
static inline F ridge2(F x,F z,int i,F y,int*m,F*e){F tp=1.90f+.05f*sinf(y*1.7f+i*1.3f);F st=bx(x,z-(tp*.5f-.16f),.030f+.034f*cl(1-z/1.9f,0,1),tp*.5f+.16f,.02f);F d=st;*m=0;*e=0;
 F sg=x<0?-1:1;F ph=.035f*sinf(y*1.1f+i*2.1f)+(sg>0?.5f*DZ*.55f:0);F k=floorf((z-.22f-ph)/DZ+.5f);k=cl(k,0,NS-1);F zk=.22f+ph+k*DZ+.05f*(fabsf(x)-.1f)*-1.f;F u=k/(NS-1);F L=.315f*(1-.66f*powf(u,1.15f))*(1+.05f*sinf(y*3.1f+i*3+k*2.f));F s=bx(fabsf(x)-L*.5f,z-zk,L*.5f+.01f,.029f,.024f);if(s<d){d=s;*m=1;*e=k;}return d;}
static F map(V p,int*M,F*E){int i=(int)floorf(p.x/PT+.5f);F b=1e9;*M=0;*E=0;
 if(p.z>-.45f){for(int j=i-1;j<=i+1;j++){F x=p.x-xc(j,p.y);if(j!=i&&fabsf(x)-.36f>b)continue;int m;F e;F d=ridge2(x,p.z,j,p.y,&m,&e);d=mx(d*.93f,cutf(j)*.0f+(.02f*sinf(p.z*7+j)+cutf(j))-p.y);if(d<b){b=d;*M=m;*E=e;}}}
 else b=p.z*-1.f-.45f+.18f>0?-p.z-.27f:.1f;
 // lattice below: cross ribs, pillars, lower membrane
 F ry=p.y-.10f;ry=ry-floorf(ry/.62f+.5f)*.62f;int ri=(int)floorf((p.y-.10f)/.62f+.5f);F r=hypotf(ry+.05f*sinf(p.x*4+ri*2.f),p.z+.20f+.03f*sinf(p.x*3.f+ri))-.062f;r=mx(r,.03f-p.y);if(r<b){b=r;*M=2;}
 F gx=p.x-i*PT;F rb=hypotf(gx,p.z+.19f)-.095f;rb=mx(rb,.02f-p.y);if(rb<b){b=rb;*M=2;}
 F q=hypotf(p.x-(i+.3f*(h3(i,ri,4)-.5f))*PT,ry*1.f)-(.045f+.05f*ss(-.8f,-1.2f,p.z)+.04f*ss(-.6f,-.25f,p.z));q=mx(q,mx(p.z+.2f,-1.35f-p.z));if(h3(i,ri,8)<.6f&&q*.8f<b){b=q*.8f;*M=2;}
 F ml=fabsf(p.z+1.30f+.05f*sinf(p.x*2.1f)*sinf(p.y*1.7f))-.07f;ml=mx(ml*.95f,.0f-p.y);if(ml<b){b=ml;*M=2;}
 return b;}
static inline V chit(F z,int m){V a=v3(.50f,.47f,.45f),b=v3(.20f,.085f,.035f);V c=mixv(b,a,ss(-.25f,.8f,z));if(m==2)c=mixv(v3(.055f,.022f,.010f),v3(.16f,.07f,.03f),ss(-1.3f,-.1f,z));return c;}
static V bgc(V d){F u=.5f+.5f*d.z;V c=mixv(v3(.004f,.006f,.016f),v3(.035f,.075f,.20f),u*u);return d.z<0?mixv(v3(.0035f,.004f,.010f),mu(c,1),ss(-.12f,0,d.z)):c;}
static V glowc(F z){F w=WET*ss(ZLQ+.05f,ZLQ-.10f,z);return mixv(v3(.0f,.20f,1.0f),v3(.012f,.62f,.10f),w);}
static V trace(V o,V d,F*zo){F t=0;F tm=60;V bg=bgc(d);V fb;{F f0=expf(-FOGK*60);fb=ad(mu(bg,f0),mu(mixv(bg,mu(d.z>0?v3(0,.20f,1.f):glowc(1),.10f*GL*ss(-.10f,.02f,d.z)),.6f),1-f0));}
 if(o.z>2.05f){if(d.z>=-1e-4f){*zo=1e3;return fb;}t=(2.03f-o.z)/d.z;}
 if(o.y<0){if(d.y<=1e-4f&&o.y<0){*zo=1e3;return fb;}F t2=(-.0f-o.y)/d.y;if(t2>t){t=t2;}}
 F ts=t;int m=0;F e=0;int hit=0;V p;int n=0;F lz=0;for(;n<150&&t<tm;n++){p=mad(o,d,t);if(p.z>2.06f&&d.z>0)break;if(p.z<-1.6f)break;if(p.y<-.05f&&d.y<0)break;F q=map(p,&m,&e);if(q<.0010f+.00045f*t){hit=1;break;}t+=mx(q*.92f,.0012f);}(void)lz;
 V c=bg;F fog=1;
 if(hit){F h=.004f+.0006f*t;int a;F b;V nn=nm(v3(map(v3(p.x+h,p.y,p.z),&a,&b)-map(v3(p.x-h,p.y,p.z),&a,&b),map(v3(p.x,p.y+h,p.z),&a,&b)-map(v3(p.x,p.y-h,p.z),&a,&b),map(v3(p.x,p.y,p.z+h),&a,&b)-map(v3(p.x,p.y,p.z-h),&a,&b)));V v=mu(d,-1);
  F g1=n3(mu(p,19)),g2=n3(mu(p,55)),g3=n3(v3(p.x*40,p.y*5,p.z*40));nn=nm(ad(nn,mu(v3(g2-.5f,g1-.5f,g3-.5f),.22f*ss(14,4,t))));F ao=0;{F s=.05f;for(int k=0;k<4;k++){V q=mad(p,nn,s);ao+=cl(map(q,&a,&b)/s,0,1);s*=1.9f;}ao=ao/4;ao=.12f+.88f*ao*ao;}
  F deep=ss(-1.2f,1.9f,p.z);V al=mu(chit(p.z,m),.75f+.5f*g1*.8f+.25f*(g3-.5f));int cut=p.y<.24f&&nn.y<-.6f;if(cut)al=mu(mixv(al,v3(.62f,.60f,.62f),.5f*ss(-.3f,.5f,p.z)),.38f+1.25f*ss(.026f,.004f,-map(v3(p.x,p.y+.035f,p.z),&a,&b)));
  V LT=nm(v3(-.35f,-.55f,.80f)),LB=nm(v3(.8f,.35f,.35f)),LF=nm(v3(-.25f,-.9f,.25f));F lt=mx(0,dt(nn,LT)*.7f+.3f),lb=mx(0,dt(nn,LB)),lf=mx(0,dt(nn,LF));F sky=.5f+.5f*nn.z;
  V li=ad(ad(mu(v3(1.9f,1.8f,1.75f),lt*(.15f+.85f*deep)),mu(v3(.25f,.45f,1.3f),lb*.8f*deep)),ad(mu(v3(.9f,.85f,.85f),lf*.55f*(.25f+.75f*deep)),mu(v3(.30f,.40f,.62f),sky*.5f*(.2f+.8f*deep))));c=mu(mm(al,li),ao*DARK);
  F nv=mx(0,dt(nn,v));F fr=powf(1-nv,3);V gc=glowc(p.z);F gz=ss(-.15f,.35f,p.z);F sf=m==1?1:.55f; // structural colour: strongest on the shelf faces and their rims
  F pu=GL*(gz*sf)*(.40f+.60f*mx(0,nn.z)+.9f*fr+(cut?.75f*ss(.026f,.004f,-map(v3(p.x,p.y+.035f,p.z),&a,&b)):0));c=mu(c,1/(1+.35f*GL*gz));c=ad(c,mu(gc,pu*(.55f+.45f*ao)*(.8f+.4f*g3)));
  F td=TOPD*ss(1.0f,1.9f,p.z);c=ad(mu(c,1-.75f*TOPD),mu(mixv(gc,v3(.25f,.62f,1.f),(1-WET)*.55f*ss(1.75f,1.95f,p.z)),td*1.5f*mx(0,nn.z)));
  V H=nm(ad(LT,v));c=ad(c,mu(v3(1,1,1),.05f*ggx(mx(0,dt(nn,H)),.30f)*ao*deep));c=ad(c,mu(v3(.35f,.55f,1.f),fr*.16f*ao*deep*(1-.5f*TOPD)));
  if(WET>0&&p.z<ZLQ){c=mm(c,mixv(v3(1,1,1),v3(.70f,1.02f,.78f),WET));}
 }else t=tm;
 F yy=mx(0,t-ts);fog=expf(-FOGK*yy);c=ad(mu(c,fog),mu(mixv(bg,mu(d.z>0?v3(0,.20f,1.f):glowc(1),.10f*GL*ss(-.10f,.02f,d.z)),.6f),1-fog));*zo=hit?t:60;
 if(WET>0){F fa=ss(-.75f,.35f,ZLQ); // liquid: top surface and front sheet
  F zz=ZLQ+.012f*sinf(TM*5+3*o.x);if(d.z<-1e-4f){F tl=(zz-o.z)/d.z;V q=mad(o,d,tl);if(tl>0&&tl<t&&q.y>-.22f){V n_=nm(v3(.10f*sinf(q.x*7+TM*3)+.05f*sinf(q.y*11-TM*4),.10f*cosf(q.y*6+TM*2.4f),1));F fr=.04f+.96f*powf(1-mx(0,-dt(d,n_)),4);V r=refl(d,n_);F hl=powf(mx(0,dt(r,nm(v3(-.2f,.75f,.55f)))),40);c=ad(mu(c,1-.6f*fr*fa),mu(ad(mu(v3(.35f,.62f,.85f),fr*.5f*fa),mu(v3(1,1,1),hl*.14f*fa*(1-TOPD))),WET));}}
  if(o.y<-.22f&&d.y>1e-4f){F tf=(-.22f-o.y)/d.y;V q=mad(o,d,tf);if(q.z<zz&&q.z>-2.6f&&tf<t+3){F e_=expf(-(zz-q.z)*(zz-q.z)/.0012f);c=ad(mm(c,v3(.86f,1.f,.92f)),mu(v3(.55f,.85f,1.f),WET*(.012f+.85f*e_)*(.1f+.9f*fa)));}}}
 return c;}
static int EX=2;void setx(int n){EX=n;}
static inline F lum(const F*p){F l=.3f*p[0]+.6f*p[1]+.1f*p[2];return l/(l+.35f);}
static V vv(const F*c){return v3(c[0],c[1],c[2]);}
void frame(F*out,F*zb,int w,int h,F f,const F*g){V o=vv(g),a=vv(g+3),b=vv(g+6),fw=vv(g+9);g+=12;TM=g[0];GL=g[1];WET=g[2];ZLQ=g[3];FOGK=g[4];DARK=g[5];TOPD=g[6];FW=1/f;CO=o;
 for(int ps=0;ps<=(EX>0);ps++){u8*mk=0;if(ps){mk=calloc(w*h,1);for(int j=1;j<h-1;j++)for(int i=1;i<w-1;i++){int k=j*w+i;F l=lum(out+3*k),m=0;int nb[4]={k-1,k+1,k-w,k+w};for(int q=0;q<4;q++){F e=fabsf(lum(out+3*nb[q])-l);if(e>m)m=e;}mk[k]=m>.06f;}}
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){int k=j*w+i;if(ps&&!mk[k])continue;for(int e=0;e<(ps?EX:1);e++){static const F OX[4]={-.36f,.36f,-.14f,.14f},OY[4]={.14f,-.14f,-.36f,.36f};F ox=ps?OX[e]:0,oy=ps?OY[e]:0;F x=(i+.5f+ox-w*.5f)/f,y=(j+.5f+oy-h*.5f)/f;V d=nm(ad(fw,ad(mu(a,x),mu(b,y))));F z=1e3;V q=trace(o,d,&z);if(!ps){out[3*k]=q.x;out[3*k+1]=q.y;out[3*k+2]=q.z;zb[k]=z*dt(d,fw);}else{F n=e+1;F Q[3]={q.x,q.y,q.z};for(int m=0;m<3;m++){F u=mx(out[3*k+m],0),v=mx(Q[m],0);u=u/(1+u);v=v/(1+v);u=(u*n+v)/(n+1);out[3*k+m]=u/(1.0001f-u);}}}}free(mk);}}
