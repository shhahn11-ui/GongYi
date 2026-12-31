// sunset ocean + sky, metres; camera height hc (<0 = under water)
#include <math.h>
#include <stdint.h>
typedef float F;
static inline F cl(F x,F a,F b){return x<a?a:x>b?b:x;}static inline F ss(F a,F b,F x){F t=cl((x-a)/(b-a),0,1);return t*t*(3-2*t);}
static inline F mxf(F a,F b){return a>b?a:b;}
static const F*HM;static int N;static F TM;
void seth(const F*h,int n){HM=h;N=n;} // N*N*3: height, dx, dy  (periodic tile)
static inline void tap(F x,F y,F*o){x-=floorf(x);y-=floorf(y);x*=N;y*=N;int i=x,j=y;x-=i;y-=j;i&=N-1;j&=N-1;int i1=(i+1)&(N-1),j1=(j+1)&(N-1);const F*a=HM+3*(j*N+i),*b=HM+3*(j*N+i1),*c=HM+3*(j1*N+i),*d=HM+3*(j1*N+i1);for(int m=0;m<3;m++)o[m]=(a[m]*(1-x)+b[m]*x)*(1-y)+(c[m]*(1-x)+d[m]*x)*y;}
static F SX,SY,SZ,SRAD=.045f,SGL=1;
void setsun(F r,F g){SRAD=r;SGL=g;}
static inline uint32_t hh(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static F n2(F x,F y){F fx=floorf(x),fy=floorf(y);int i=fx,j=fy;x-=fx;y-=fy;x=x*x*(3-2*x);y=y*y*(3-2*y);
#define Q(a,b) (hh((uint32_t)(i+a)*73856093u^(uint32_t)(j+b)*19349663u)*(1.f/4294967296.f))
 return (Q(0,0)*(1-x)+Q(1,0)*x)*(1-y)+(Q(0,1)*(1-x)+Q(1,1)*x)*y;}
static F fb(F x,F y,int o){F s=0,a=.5f;for(int k=0;k<o;k++){s+=a*n2(x,y);F t=x*1.6f+y*1.2f+7;y=y*1.6f-x*1.2f+3;x=t;a*=.52f;}return s;}
// dir: x right, y forward, z up
static void sky(F x,F y,F z,F*o,int cloud){F mu=x*SX+y*SY+z*SZ;F h=z<0?0:z;F t=powf(1-h,3.2f),g=powf(1-h,14.f);F s=cl(mu,0,1);F wm=powf(s,6);
 F r=.085f+.30f*t*(.30f+.70f*wm)+1.05f*g*(.45f+wm),gg=.13f+.17f*t*(.55f+.45f*wm)+.36f*g*(.40f+1.05f*wm),b=.31f+.13f*t*(1-.65f*wm)+.05f*g*(1-1.2f*wm);F an=acosf(cl(mu,-1,1));F gl=expf(-an*5.f)*.75f+expf(-an*17.f)*1.5f;r+=gl*1.25f;gg+=gl*.50f;b+=gl*.10f;
 if(cloud){F q=an/SRAD;F sd=ss(1.02f,.98f,q);if(sd>0){F ld=.55f+.45f*sqrtf(mxf(1-q*q,0));F lo=ss(-.02f,.10f,z);r=r*(1-sd)+sd*9.f*ld;gg=gg*(1-sd)+sd*(3.3f+1.9f*lo)*ld;b=b*(1-sd)+sd*(.55f+.7f*lo)*ld;}}
 if(cloud&&z>.012f){F k=1/(z+.05f);F cx=x*k*1.15f+TM*.010f,cy=y*k*1.15f;int oc=cloud>1?3:7;F d=fb(cx+3.1f,cy*1.25f+1.7f,oc);F c=ss(.47f,.70f,d);if(c>0){F e=fb(cx+3.1f+SX*.16f,cy*1.25f+1.7f+SY*.2f,oc>5?5:3);F lit=cl(.5f+(d-e)*4.5f,0,1.25f);F w=.35f+.65f*wm;F cr=.17f+lit*(.95f+1.5f*w*g+.8f*wm),cg=.12f+lit*(.36f+.45f*w*g+.25f*wm),cb=.22f+lit*(.30f);c*=ss(.012f,.10f,z)*.90f;r=r*(1-c)+cr*c;gg=gg*(1-c)+cg*c;b=b*(1-c)+cb*c;}}
 o[0]=r;o[1]=gg;o[2]=b;}
static void wave(F x,F y,F fp,F*h,F*gx,F*gy){F o[3];F H=0,X=0,Y=0;static const F L[3]={61.f,17.3f,4.7f},A[3]={1.25f,.30f,.060f};static const F vx[3]={.021f,-.05f,.10f},vy[3]={-.03f,-.062f,-.09f};for(int k=0;k<3;k++){F w=k?ss(L[k]*.10f,L[k]*.012f,fp):1;if(w<=0)break;tap(x/L[k]+TM*vx[k]+k*.37f,y/L[k]+TM*vy[k]+k*.21f,o);H+=A[k]*o[0]*w;X+=A[k]*o[1]*w/L[k];Y+=A[k]*o[2]*w/L[k];}*h=H;*gx=X;*gy=Y;}
void sea(F*out,int w,int h,int y0,int y1,F f,const F*c){ // c: x y z yaw pitch roll time sunaz sunel under
 TM=c[6];SX=sinf(c[7])*cosf(c[8]);SY=cosf(c[7])*cosf(c[8]);SZ=sinf(c[8]);F cy=cosf(c[3]),sy=sinf(c[3]),cp=cosf(c[4]),sp=sinf(c[4]),cr=cosf(c[5]),sr=sinf(c[5]);
 for(int j=y0;j<y1;j++)for(int i=0;i<w;i++){F X0=(i+.5f-w*.5f)/f,Y0=-(j+.5f-h*.5f)/f;F X=X0*cr-Y0*sr,Y=X0*sr+Y0*cr;F dy=cp-Y*sp,dz=sp+Y*cp,dx=X;F t=dx*cy+dy*sy;dy=-dx*sy+dy*cy;dx=t;F l=1/sqrtf(dx*dx+dy*dy+dz*dz);dx*=l;dy*=l;dz*=l;F*o=out+3*(j*w+i);
  if(dz>=-.0008f||c[2]>1e5){sky(dx,dy,dz<0?0:dz,o,1);continue;}
  F z0=c[2],T=(z0-1.6f)/-dz;if(T<0)T=0;F H,gx,gy;for(int k=0;k<26;k++){F px=c[0]+dx*T,py=c[1]+dy*T,pz=z0+dz*T;wave(px,py,T/f,&H,&gx,&gy);F D=pz-H;if(D<.002f*T||T>4000)break;T+=D/(-dz+.45f);}
  F px=c[0]+dx*T,py=c[1]+dy*T;F fp=T/f/mxf(-dz,.03f);(void)fp;wave(px,py,T/f*2.2f,&H,&gx,&gy);F sl=1.f;F nx=-gx*sl,ny=-gy*sl,nz=1;l=1/sqrtf(nx*nx+ny*ny+nz*nz);nx*=l;ny*=l;nz*=l;F dn=dx*nx+dy*ny+dz*nz;if(dn>-.02f){dn=-.02f;}
  F rx=dx-2*dn*nx,ry=dy-2*dn*ny,rz=fabsf(dz-2*dn*nz)+.01f;l=1/sqrtf(rx*rx+ry*ry+rz*rz);rx*=l;ry*=l;rz*=l;F R=.02f+.98f*powf(1+dn,5);R*=1-.45f*ss(60,900,T);F s[3];sky(rx,ry,rz,s,2);
  F rl=.012f+.05f*ss(20,1500,T);F m=rx*SX+ry*SY+rz*SZ;F a=(1-m)/(rl*rl);F g=expf(-a*1.0f)*(.9f/(rl*60));F sc=cl((H+.55f)*.9f,0,1.6f);F th=powf(cl(dx*SX+dy*SY,0,1),3)*sc;
  F d[3]={.007f+.030f*th+.004f*sc,.017f+.036f*th+.010f*sc,.034f+.030f*th+.017f*sc};F foam=ss(1.7f,2.6f,H+.25f*n2(px*3,py*3))*n2(px*7,py*7)*ss(400,60,T);
  for(int q=0;q<3;q++)o[q]=d[q]*(1-R)+s[q]*R;o[0]+=g*17;o[1]+=g*6.6f;o[2]+=g*1.5f;for(int q=0;q<3;q++)o[q]=o[q]*(1-foam*.8f)+foam*.8f*(q==0?.9f:q==1?.78f:.72f);
  F hz=1-expf(-T/2600);F hs[3];sky(dx,dy,.004f,hs,0);for(int q=0;q<3;q++)o[q]=o[q]*(1-hz)+hs[q]*hz;}}
