#include <math.h>
#include <string.h>
#include <stdlib.h>
typedef float F;typedef unsigned char u8;
// warp key (w*h rgb u8, depth z) rendered at distance Dk to camera at D with lateral offset ox,oy (units), focal f px. out rgb float, zb depth, quality q
void warp(const u8*c,const F*z,int w,int h,F f,F fo,F dD,F ox,F oy,F sx,F sy,F*out,F*zb,F*q){
 int n=w*h;F*vx=malloc(n*4*sizeof(F)),*vy=vx+n,*vz=vx+2*n;F cx=w*.5f,cy=h*.5f;
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){int k=j*w+i;F Z=z[k],X=(i+.5f-cx)*Z/f,Y=(j+.5f-cy)*Z/f;F Zn=Z-dD;vz[k]=Zn;if(Zn>1e-9f){F s=fo/Zn;vx[k]=cx+(X-ox)*s+sx;vy[k]=cy+(Y-oy)*s+sy;}}
 for(int k=0;k<n;k++){zb[k]=1e30f;q[k]=0;}memset(out,0,n*12);
 for(int j=0;j<h-1;j++)for(int i=0;i<w-1;i++){int k=j*w+i;int id[4]={k,k+1,k+w,k+w+1};
  F mn=1e30,mx=-1e30,zm=1e30,zM=0;F x0=1e30,x1=-1e30,y0=1e30,y1=-1e30;
  for(int a=0;a<4;a++){F Z=z[id[a]];if(Z<zm)zm=Z;if(Z>zM)zM=Z;F v=vz[id[a]];if(v<mn)mn=v;if(v>mx)mx=v;}
  if(mn<=.02f*zm)continue;
  for(int a=0;a<4;a++){F X=vx[id[a]],Y=vy[id[a]];if(X<x0)x0=X;if(X>x1)x1=X;if(Y<y0)y0=Y;if(Y>y1)y1=Y;}
  if(x1<0||y1<0||x0>w||y0>h)continue;
  int e_=i<j?i:j;if(w-1-i<e_)e_=w-1-i;if(h-1-j<e_)e_=h-1-j;F ed=e_/110.f;if(ed>1)ed=1;ed=ed*ed*(3-2*ed)+.002f;F pen=1,qq=ed;if(zM>zm*1.06f){F a=(x1-x0),b=(y1-y0);if(a>2.6f||b>2.6f){pen=1000;qq=ed*.0001f;}}
  for(int t=0;t<2;t++){int A=id[t?3:0],B=id[1],C=id[2];F ax=vx[A],ay=vy[A],bx=vx[B]-ax,by=vy[B]-ay,ccx=vx[C]-ax,ccy=vy[C]-ay;F det=bx*ccy-by*ccx;if(fabsf(det)<1e-9f)continue;F id_=1/det;
   F X0=fminf(ax,fminf(vx[B],vx[C])),X1=fmaxf(ax,fmaxf(vx[B],vx[C])),Y0=fminf(ay,fminf(vy[B],vy[C])),Y1=fmaxf(ay,fmaxf(vy[B],vy[C]));
   int ix0=ceilf(X0-.5f),ix1=floorf(X1-.5f),iy0=ceilf(Y0-.5f),iy1=floorf(Y1-.5f);if(ix0<0)ix0=0;if(iy0<0)iy0=0;if(ix1>w-1)ix1=w-1;if(iy1>h-1)iy1=h-1;
   for(int y=iy0;y<=iy1;y++)for(int x=ix0;x<=ix1;x++){F px=x+.5f-ax,py=y+.5f-ay;F u=(px*ccy-py*ccx)*id_,v=(bx*py-by*px)*id_;if(u<-1e-4f||v<-1e-4f||u+v>1.0001f)continue;
    F Z=(vz[A]+(vz[B]-vz[A])*u+(vz[C]-vz[A])*v)*pen;int o=y*w+x;if(Z<zb[o]){zb[o]=Z;q[o]=qq;F g=1-u-v;if(pen>1){int fz=id[0];for(int a=1;a<4;a++)if(z[id[a]]>z[fz])fz=id[a];for(int m=0;m<3;m++)out[3*o+m]=c[3*fz+m];}else for(int m=0;m<3;m++)out[3*o+m]=g*c[3*A+m]+u*c[3*B+m]+v*c[3*C+m];}}}
 }
 for(int k=0;k<n;k++)if(zb[k]<1e29f&&zb[k]>3e5f)zb[k]=1e9f;
 free(vx);}
void blend(const F*a,const F*qa,const F*za,const F*b,const F*qb,const F*zb,F t,int n,F*o,F*z){
 for(int k=0;k<n;k++){F u=(1-t)*qa[k]+1e-6f*qa[k],v=t*qb[k]+1e-6f*qb[k],s=u+v;if(s<=0){o[3*k]=o[3*k+1]=o[3*k+2]=0;z[k]=-1e10f;continue;}
  s=1/s;for(int m=0;m<3;m++)o[3*k+m]=(a[3*k+m]*u+b[3*k+m]*v)*s;z[k]=u>v?za[k]:zb[k];if(qa[k]*(1-t)<.0004f&&qb[k]*t<.0004f)z[k]=-fabsf(z[k])-1e-9f;}}
// additive gaussian points: x,y px, r px, amp*rgb, depth
void splat(F*o,const F*zb,int w,int h,const F*p,int n){
 for(int i=0;i<n;i++){const F*q=p+7*i;F r=q[2];int R=ceilf(r*2.4f);int cx=floorf(q[0]),cy=floorf(q[1]);if(cx<-R||cy<-R||cx>=w+R||cy>=h+R)continue;F k=1/(r*r);
  for(int y=cy-R;y<=cy+R;y++)if(y>=0&&y<h)for(int x=cx-R;x<=cx+R;x++)if(x>=0&&x<w){int m=y*w+x;if(zb&&zb[m]<q[6])continue;F dx=x+.5f-q[0],dy=y+.5f-q[1];F g=expf(-(dx*dx+dy*dy)*k);o[3*m]+=q[3]*g;o[3*m+1]+=q[4]*g;o[3*m+2]+=q[5]*g;}}}
