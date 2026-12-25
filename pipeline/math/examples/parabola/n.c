// neon tubes on a plaster wall. plane units: screen half-width ~ 1
#include <math.h>
#include <string.h>
typedef float F;typedef double D;
static inline F cl(F x,F a,F b){return x<a?a:x>b?b:x;}static inline F ss(F a,F b,F x){F t=cl((x-a)/(b-a),0,1);return t*t*(3-2*t);}
static const F*TX;static int N; // height, gx, gy, albedo
void sett(const F*t,int n){TX=t;N=n;}
static inline void tap(F x,F y,F*o){x-=floorf(x);y-=floorf(y);x*=N;y*=N;int i=x,j=y;x-=i;y-=j;i&=N-1;j&=N-1;int i1=(i+1)&(N-1),j1=(j+1)&(N-1);const F*a=TX+4*(j*N+i),*b=TX+4*(j*N+i1),*c=TX+4*(j1*N+i),*d=TX+4*(j1*N+i1);for(int m=0;m<4;m++)o[m]=(a[m]*(1-x)+b[m]*x)*(1-y)+(c[m]*(1-x)+d[m]*x)*y;}
// curve: type, x0,y0, cos,sin, a(or radius / half length), t0,t1 , r,g,b, intensity, tube radius
#define NP 13
static void near(const F*p,F x,F y,F*nx,F*ny){F u=x-p[1],v=y-p[2];F c=p[3],s=p[4];F X=u*c+v*s,Y=-u*s+v*c;F px,py;
 if(p[0]<.5f){D a=p[5];D A=X*a,B=Y*a;D pp=(1-2*B)/2,q=-A/2;D t;D disc=q*q/4+pp*pp*pp/27;if(disc>=0){D r=sqrt(disc);t=cbrt(-q/2+r)+cbrt(-q/2-r);}else{D m=2*sqrt(-pp/3);D th=acos(fmax(-1,fmin(1,3*q/(pp*m))))/3;t=0;D best=1e30;for(int k=0;k<3;k++){D z=m*cos(th-2.0943951023931953*k);D e=(z-A)*(z-A)+(z*z-B)*(z*z-B);if(e<best){best=e;t=z;}}}
  D w=t/a;if(w<p[6])w=p[6];if(w>p[7])w=p[7];px=w;py=a*w*w;}
 else if(p[0]<1.5f){F w=cl(X,p[6],p[7]);px=w;py=0;}
 else{F l=sqrtf(X*X+Y*Y)+1e-9f;px=X/l*p[5];py=Y/l*p[5];}
 *nx=p[1]+px*c-py*s;*ny=p[2]+px*s+py*c;}
// cam: ex ey ez (eye), lx ly (look), f ; tex zoom z, anchor ax ay, grid alpha, gridscale
void frame(F*out,int w,int h,const F*c,const F*P,int n,F amb){F ex=c[0],ey=c[1],ez=c[2],f=c[5];F fx=c[3]-ex,fy=c[4]-ey,fz=-ez;F l=1/sqrtf(fx*fx+fy*fy+fz*fz);fx*=l;fy*=l;fz*=l;F rl=c[11];
 F rx=-fz,ry=0,rz=fx;l=1/sqrtf(rx*rx+rz*rz);rx*=l;rz*=l;F ux=ry*fz-rz*fy,uy=rz*fx-rx*fz,uz=rx*fy-ry*fx;F cr=cosf(rl),sr=sinf(rl);const F H0=.060f;
 F Z=c[6],lz=log2f(Z),fr=lz-floorf(lz);
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){F X_=(i+.5f-w*.5f)/f,Y_=-(j+.5f-h*.5f)/f;F X=X_*cr-Y_*sr,Y=X_*sr+Y_*cr;F dx=fx+rx*X+ux*Y,dy=fy+ry*X+uy*Y,dz=fz+rz*X+uz*Y;F t=-ez/dz;F wx=ex+dx*t,wy=ey+dy*t;F th=(H0-ez)/dz;F hx=ex+dx*th,hy=ey+dy*th;F*o=out+3*(j*w+i);
  F ax=wx-c[7],ay=wy-c[8];F T[4]={0,0,0,0};{F s0=powf(2,-fr)*.62f,W=fr;F a[4],b[4];tap(ax*s0+.3f,ay*s0+.6f,a);tap(ax*s0*2+.3f,ay*s0*2+.6f,b);F wa=1-W*0,wb;wa=1-fr;wb=fr;wa=1;(void)wb;F ka=.5f+.5f*cosf(3.14159f*fr),kb=1-ka;/* fr 0: s0=.62 ; fr 1: s0=.31, b=.62 */for(int m=0;m<4;m++)T[m]=a[m]*ka+b[m]*kb;(void)wa;}
  F nx=-T[1]*.9f,ny=-T[2]*.9f,nz=1;l=1/sqrtf(nx*nx+ny*ny+1);nx*=l;ny*=l;nz=l;F al=.30f+.13f*T[3];F alb[3]={al*1.02f,al,al*1.0f};
  if(c[9]>0){ // painted grid, two zoom levels
   for(int q=0;q<2;q++){F gz=c[10]*powf(2,-(fr)+q)*.5f*2;F ww=q?ss(.0f,1.f,fr):1;F u=ax*gz,v=ay*gz;F du=fabsf(u-floorf(u+.5f))/gz,dv=fabsf(v-floorf(v+.5f))/gz;F pw=1.3f*t/f*1.0f;F g=ss(pw*1.6f,pw*.4f,du<dv?du:dv);F wear=.6f+.4f*T[3];g*=c[9]*ww*wear*.42f;F axs=ss(pw*2.4f,pw*.9f,fabsf(ax)<fabsf(ay)?fabsf(ax):fabsf(ay));if(!q)g=fmaxf(g,axs*c[9]*.75f);for(int m=0;m<3;m++)alb[m]=alb[m]*(1-g)+.72f*g;}}
  F L[3]={amb*.55f,amb*.62f,amb*.9f};F S[3]={0,0,0};F hz[3]={0,0,0};F vx=ex-wx,vy=ey-wy,vz=ez;l=1/sqrtf(vx*vx+vy*vy+vz*vz);vx*=l;vy*=l;vz*=l;F occ=1;int hit=-1;F hd=0,hnx=0,hny=0;
  for(int k=0;k<n;k++){const F*p=P+NP*k;if(p[11]<=0)continue;F qx,qy;near(p,wx,wy,&qx,&qy);F lx=qx-wx,ly=qy-wy;F d2=lx*lx+ly*ly+H0*H0;F d=sqrtf(d2);F nl=(nx*lx+ny*ly+nz*H0)/d;nl=nl>0?nl:0;nl=nl*.75f+.25f*H0/d+.10f;F I=p[11]*.105f/(d*(.16f+d)*1.0f)*(.35f+.65f*nl)*nl*1.6f/(1+d*.55f);
   F hxv=lx/d+vx,hyv=ly/d+vy,hzv=H0/d+vz;F hl=1/sqrtf(hxv*hxv+hyv*hyv+hzv*hzv);F nh=(nx*hxv+ny*hyv+nz*hzv)*hl;nh=nh>0?nh:0;F sp=p[11]*powf(nh,42)*.10f/(d*(.2f+d));for(int m=0;m<3;m++){L[m]+=p[8+m]*I;S[m]+=p[8+m]*sp;}
   F ax2,ay2;near(p,hx,hy,&ax2,&ay2);F ex2=hx-ax2,ey2=hy-ay2,dd=sqrtf(ex2*ex2+ey2*ey2);F R=p[12];F gl=p[11]*.020f*powf(R/(dd+R),1.6f);for(int m=0;m<3;m++)hz[m]+=p[8+m]*gl*2.2f;if(dd<R*1.25f&&(hit<0||dd/R<hd)){hit=k;hd=dd/R;hnx=ex2/(dd+1e-9f);hny=ey2/(dd+1e-9f);}}
  for(int m=0;m<3;m++)o[m]=(alb[m]*L[m]+S[m])*occ+hz[m];
  if(hit>=0){const F*p=P+NP*hit;F e=ss(1.10f,.92f,hd);F u=hd>1?1:hd;F z=sqrtf(1-u*u*.999f);F core=ss(.78f,.25f,u);F I=p[11];F gx=hnx*u,gy=hny*u;F hi=powf(cl(-gx*.45f+gy*.62f+z*.64f,0,1),60)*1.6f;F mx_=fmaxf(p[8],fmaxf(p[9],p[10]));for(int m=0;m<3;m++){F cc=p[8+m]/mx_;F v=(cc*(.55f+1.5f*z)+core*(1.0f+.8f*cc))*2.1f*I+hi*.8f+.02f;v*=1-.35f*ss(.75f,1.f,u);o[m]=o[m]*(1-e)+v*e;}}
 }}
