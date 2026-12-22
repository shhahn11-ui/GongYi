// analytic Saturn + rings ray caster (km, double). planet at 0, ring plane z=0
#include <math.h>
#include <string.h>
#include <stdlib.h>
#include <stdint.h>
typedef float F;typedef double D;
#define RA 60268.
#define RB 54364.
#define R0 66000.
#define DR 5.
static inline D ss(D a,D b,D x){D t=(x-a)/(b-a);t=t<0?0:t>1?1:t;return t*t*(3-2*t);}
static inline D h1(int64_t i,int s){uint64_t x=(uint64_t)i*0x9E3779B97F4A7C15ULL+(uint64_t)s*0xD1B54A32D192ED03ULL;x^=x>>31;x*=0xBF58476D1CE4E5B9ULL;x^=x>>29;x*=0x94D049BB133111EBULL;x^=x>>32;return (x>>11)*(1./9007199254740992.);}
static inline D n1(D x,int s){D f=floor(x);int64_t i=f;f=x-f;f=f*f*(3-2*f);return h1(i,s)*(1-f)+h1(i+1,s)*f;}
static inline D h2(int64_t i,int64_t j,int s){return h1(i*7919+j*104729*31+(j<<21),s);}
static inline D n2(D x,D y,int s){D fx=floor(x),fy=floor(y);int64_t i=fx,j=fy;fx=x-fx;fy=y-fy;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);
 return (h2(i,j,s)*(1-fx)+h2(i+1,j,s)*fx)*(1-fy)+(h2(i,j+1,s)*(1-fx)+h2(i+1,j+1,s)*fx)*fy;}
typedef struct{D sun[3];D T[3];const F*tau,*alb;int nr;const F*band;int nb;D fade;D hide0,hide1;D gain;}P;
#define NM 7
static void rtab(const P*p,D r,D fr,D*tau,D*c){D x=(r-R0)/DR;*tau=0;c[0]=c[1]=c[2]=0;if(x<0||x>=p->nr-1)return;int i=x;D f=x-i;
 D l=fr>10?log2(fr*.6/5.):0;if(l<0)l=0;if(l>NM-1.001)l=NM-1.001;int m=l;D g=l-m;for(int q=0;q<2;q++){D w=q?g:1-g;const F*t=p->tau+(size_t)(m+q)*p->nr,*a=p->alb+(size_t)(m+q)*p->nr*3;*tau+=w*(t[i]*(1-f)+t[i+1]*f);for(int k=0;k<3;k++)c[k]+=w*(a[3*i+k]*(1-f)+a[3*i+3+k]*f);}}
static D fadef(const P*p,D r){if(p->fade<=0)return 1;D x=(r-R0)/76000.;x+=.10*(n1(r/900.,91)-.5)+.05*(n1(r/170.,92)-.5);D q=p->fade*1.35-.12;return ss(q-.10,q+.10,x);}
static D shadow(const P*p,const D*q){ // planet shadow at ring pt q
 D k=RA/RB;D ox=q[0],oy=q[1],oz=q[2]*k,dx=p->sun[0],dy=p->sun[1],dz=p->sun[2]*k;D l=sqrt(dx*dx+dy*dy+dz*dz);dx/=l;dy/=l;dz/=l;D b=ox*dx+oy*dy+oz*dz;if(b>0)return 1;D d=sqrt(fmax(0,ox*ox+oy*oy+oz*oz-b*b));return ss(RA-130,RA+130,d);}
// one ray. returns id; col rgb, depth along axis (t since dir has unit fwd comp), trans
static int ray(const P*p,const D*o,const D*d,const D*dx,const D*dy,D*col,D*z,D*tr){
 col[0]=col[1]=col[2]=0;*z=1e12;*tr=1;int id=0;const D*S=p->sun;D ln=sqrt(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]);
 D k=RA/RB;D oz=o[2]*k,dz=d[2]*k;D A=d[0]*d[0]+d[1]*d[1]+dz*dz,B=o[0]*d[0]+o[1]*d[1]+oz*dz,C=o[0]*o[0]+o[1]*o[1]+oz*oz-RA*RA;D dsc=B*B-A*C;D tP=1e30;
 if(dsc>0){D t=(-B-sqrt(dsc))/A;if(t>0)tP=t;}
 D pc[3]={0,0,0};
 if(tP<1e29){id=1;*z=tP;*tr=0;D q[3]={o[0]+d[0]*tP,o[1]+d[1]*tP,o[2]+d[2]*tP};D n[3]={q[0],q[1],q[2]*k*k};D l=sqrt(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]);for(int i=0;i<3;i++)n[i]/=l;
  D mu0=n[0]*S[0]+n[1]*S[1]+n[2]*S[2],mu=-(n[0]*d[0]+n[1]*d[1]+n[2]*d[2])/ln;if(mu<0)mu=0;
  D lat=asin(q[2]/sqrt(q[0]*q[0]+q[1]*q[1]+q[2]*q[2]));D lon=atan2(q[1],q[0]);D fp=tP/1488./60000./fmax(mu,.05);
  D w=0;D a=1;for(int i=0;i<6;i++){D s=9*pow(2.05,i);if(fp*s*5>1.2)break;w+=a*(n2(lon*s+i*7.3+w*.6,lat*s*5+w*.9,50+i)-.5);a*=.56;}
  D bl=lat+w*.0085;D x=(bl/M_PI+.5)*(p->nb-1);int i=x;D f=x-i;if(i<0)i=0;if(i>p->nb-2)i=p->nb-2;for(int c=0;c<3;c++)pc[c]=p->band[3*i+c]*(1-f)+p->band[3*i+3+c]*f;
  for(int c=0;c<3;c++)pc[c]*=1+.10*w;
  D lit=mu0>-.06?ss(-.06,.10,mu0)*pow(fmax(mu0,.0)+.012,.86)*pow(mu+.02,.12):0;
  D sh=1;if(S[2]>0&&q[2]<0){D t=-q[2]/S[2];D a_=q[0]+S[0]*t,b_=q[1]+S[1]*t,r=sqrt(a_*a_+b_*b_);D tau,c[3];rtab(p,r,tP/1488.*1.8/fmax(mu,.12)/fmax(S[2],.1)*.5,&tau,c);tau*=fadef(p,r);sh=exp(-tau/S[2]*.9);sh=.03+.97*sh;}
  D rs=.030*(q[2]>0?1:.25)*(1-p->fade)*exp(-fabs(lat)*1.6)*ss(-.7,.4,mu0);D hz=pow(1-mu,3.5);
  for(int c=0;c<3;c++){D v=pc[c]*(lit*sh*1.30+rs);v=v*(1-.35*hz)+(D[]){.62,.70,.80}[c]*hz*.16*lit*sh;col[c]=v*p->gain;}
 }
 if(fabs(d[2])>1e-14){D t=-o[2]/d[2];if(t>0&&t<tP){D q[3]={o[0]+d[0]*t,o[1]+d[1]*t,0};D r=sqrt(q[0]*q[0]+q[1]*q[1]);
  if(r>66500&&r<141200){{D mu=fabs(d[2])/ln,mu0=fabs(S[2]);
    // footprint
    D fr=0,ft=0;for(int m=0;m<2;m++){const D*e=m?dy:dx;D dd=d[2]+e[2];D t2=fabs(dd)>1e-14?-o[2]/dd:1e9;if(t2<0||t2>1e8)t2=1e8;D a_=o[0]+(d[0]+e[0])*t2-q[0],b_=o[1]+(d[1]+e[1])*t2-q[1];D dr=fabs((a_*q[0]+b_*q[1])/r),dt=fabs((-a_*q[1]+b_*q[0])/r);if(dr>fr)fr=dr;if(dt>ft)ft=dt;}
    D tau,c[3];rtab(p,r,fr,&tau,c);if(tau>1e-4){D rl=r-105000.;D s=0,amp=.17;D wl=900;for(int i=0;i<14;i++,wl*=.52){D w=1-ss(.22,.5,fr/wl);if(w<=0)break;D e=wl<.8?ss(.05,.8,wl):1;s+=amp*w*e*(n1(rl/wl+i*17.31,i)-.5)*2;amp=i<2?.17:.145;}
    D gw=0,gs=1;D lx=q[0]-p->T[0],ly=q[1]-p->T[1];D al=atan2(q[0],-q[1])*105000.;D loc=0;
    D wm=(1-ss(120,380,sqrt(lx*lx+ly*ly)))*(1-ss(.4,1.1,fr));if(wm>0){gw=1-ss(.0022,.0060,fr);D ca=.927,sa=.375;D u=al*ca+rl*sa,v=-al*sa+rl*ca;D wl2=1.6;D am=.26;D wv=0;
     D vv=v+.12*(n2(u/1.1,v/1.1,77)-.5)+.03*(n2(u/.21,v/.21,78)-.5);
     for(int i=0;i<9;i++,wl2*=.52){D w=1-ss(.25,.6,fr/wl2);D w2=1-ss(.25,.6,ft/(wl2*5));if(w<=0||w2<=0)break;D st=wl2>.05?5:(wl2>.012?2.4:1.1);D nn=n2(u/(wl2*st)+i*3.7,vv/wl2+i*9.1,60+i);wv+=am*w*w2*(1-gw*(wl2<.045))*(nn-.5)*2;}
     loc=wv*wm;
     if(gw>0){D a=lx*.8387-ly*.5446,b=lx*.5446+ly*.8387;D dh[3]={d[0]/ln,d[1]/ln,d[2]/ln};D da=dh[0]*.8387-dh[1]*.5446,db=dh[0]*.5446+dh[1]*.8387,dc=dh[2];D g0=1+s+loc;D best=1e9,val=.05;
      for(int L=0;L<3;L++){D cs=(D[]){.0125,.0085,.0060}[L];D X=a/cs+L*13.7,Y=b/cs+L*5.1;int64_t I=floor(X),J=floor(Y);
       for(int jj=-2;jj<3;jj++)for(int ii=-1;ii<2;ii++){D q4=h2(I+ii,J+jj,230+L);if(q4>.30+.62*g0)continue;D q1=h2(I+ii,J+jj,200+L),q2=h2(I+ii,J+jj,210+L),q3=h2(I+ii,J+jj,220+L);
        D rr=.27+.20*q3*q3,va=I+ii+.5+(q1-.5)*.8-X,vb=J+jj+.5+(q2-.5)*.8-Y,vc=(q3-.5)*.5;D td=va*da+vb*db+vc*dc;D pa=va-td*da,pb=vb-td*db,pc=vc-td*dc;D d2=(pa*pa+pb*pb+pc*pc)/(rr*rr);
        d2*=1+.5*(n2(pa*2.2/rr+q1*90,pc*2.2/rr+q2*90,240)-.5);if(d2>1)continue;D dep=td*cs;if(dep>best)continue;best=dep;D nz=sqrt(1-d2);
        D na=-pa/rr-nz*da,nb=-pb/rr-nz*db,nc=-pc/rr-nz*dc;D sa_=S[0]*.8387-S[1]*.5446,sb_=S[0]*.5446+S[1]*.8387;D l=na*sa_+nb*sb_+nc*S[2]+(n2(pa*5/rr+q1*50,pc*5/rr+q2*50,241)-.5)*.5;val=.12+(l>0?l:0)*(.62+.35*q1);}}
      gs=1-gw*wm+gw*wm*val*2.35;loc*=1-.75*gw*wm;}
     gs*=1-.42*wm*(1-ss(.003,.10,fr));}
    D g=1+s*(tau>.6?1:1.4)+loc;g=g>1.5?g:.17*log(1+exp(g/.17))+.03;D g2=g;D ts=tau*(g<.05?.05:g);ts*=fadef(p,r);
    D op=1-exp(-ts/fmax(mu,.0015));D I=(1-exp(-ts*(1/fmax(mu,.02)+1/mu0)));
    D sh=shadow(p,q);D hid=1;if(p->hide1>0){D dd=sqrt(lx*lx+ly*ly);hid=ss(p->hide0,p->hide1,dd);}
    D pv=pow(g2,.85)*gs;if(gw>0){D m_=(c[0]+c[1]+c[2])/3;c[0]+=(m_*1.03-c[0])*gw*.75;c[1]+=(m_-c[1])*gw*.75;c[2]+=(m_*.95-c[2])*gw*.75;}if(p->hide1>0){D fl=1-exp(-3./fmax(mu,.002));op=op*hid+(1-hid)*fl;I=I*hid+(1-hid)*fl*(.05+.03*(g-1))/pv;}
    if(p->hide1>0&&hid<1){D m_=(c[0]+c[1]+c[2])/3*(1-hid);c[0]=c[0]*hid+m_*.95;c[1]=c[1]*hid+m_*.98;c[2]=c[2]*hid+m_*1.05;}
    for(int m=0;m<3;m++)col[m]=col[m]*(1-op)+c[m]*I*pv*(sh*.98+.012)*p->gain;
    *tr*=1-op;if(op>.5){*z=t;id=2;}else if(op>.02)id|=4;}}
  }}}
 return id;}
void render(const D*o,const D*R,const D*U,const D*Fw,int w,int h,D f,D sx,D sy,const D*sun,const D*T,const F*tau,const F*alb,int nr,const F*band,int nb,D fade,D hide0,D hide1,D gain,F*out,F*zb,F*tr){
 P p={{sun[0],sun[1],sun[2]},{T[0],T[1],T[2]},tau,alb,nr,band,nb,fade,hide0,hide1,gain};
 int*id=malloc(w*h*sizeof(int));D dx[3],dy[3];for(int i=0;i<3;i++){dx[i]=R[i]/f;dy[i]=-U[i]/f;}
#define RAY(X,Y,c,z,t) ({D a_=((X)-w*.5-sx)/f,b_=(h*.5-(Y)+sy)/f;D d[3];for(int i=0;i<3;i++)d[i]=Fw[i]+a_*R[i]+b_*U[i];ray(&p,o,d,dx,dy,c,z,t);})
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){D c[3],z,t;int k=j*w+i;id[k]=RAY(i+.5,j+.5,c,&z,&t);for(int m=0;m<3;m++)out[3*k+m]=c[m];zb[k]=z>1e12?1e12:z;tr[k]=t;}
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){int k=j*w+i,e=0;for(int b=-1;b<2&&!e;b++)for(int a=-1;a<2;a++){int y=j+b,x=i+a;if(x<0||y<0||x>=w||y>=h)continue;if(id[y*w+x]!=id[k]){e=1;break;}}
  if(!e)continue;D S[3]={0,0,0},Tt=0;for(int b=0;b<5;b++)for(int a=0;a<5;a++){D c[3],z,t;RAY(i+(a+.5)/5,j+(b+.5)/5,c,&z,&t);for(int m=0;m<3;m++)S[m]+=c[m];Tt+=t;}
  for(int m=0;m<3;m++)out[3*k+m]=S[m]/25;tr[k]=Tt/25;}
 free(id);}
