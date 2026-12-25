#include <math.h>
#include <stdlib.h>
typedef float F;
// radial strand: per row v0..v1 centre x (texels), half width hw(texels), level + thick*profile ; tone. H max-composite
void strand(F*H,F*T,int w,int h,int r0,int n,const F*cx,const F*hw,const F*lv,F th,F tone){
 for(int i=0;i<n;i++){int y=r0+i;if(y<0||y>=h)continue;F W=hw[i];if(W<=.3f)continue;int a=ceilf(cx[i]-W),b=floorf(cx[i]+W);for(int x=a;x<=b;x++){F q=(x-cx[i])/W;q=1-q*q;if(q<=0)continue;F z=lv[i]+th*sqrtf(q);int k=y*w+((x%w)+w)%w;if(z>H[k]){H[k]=z;T[k]=tone;}}}}
// general tube on a plane, polyline n pts x,y,r ; out max height profile, id value
void tube(F*H,F*T,int w,int h,int n,const F*p,F tone,F k0){
 for(int i=0;i+1<n;i++){const F*a=p+3*i,*b=a+3;F R=fmaxf(a[2],b[2])+1.5f;int x0=floorf(fminf(a[0],b[0])-R),x1=ceilf(fmaxf(a[0],b[0])+R),y0=floorf(fminf(a[1],b[1])-R),y1=ceilf(fmaxf(a[1],b[1])+R);if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=w)x1=w-1;if(y1>=h)y1=h-1;F dx=b[0]-a[0],dy=b[1]-a[1],L=dx*dx+dy*dy+1e-9f;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){F t=((x-a[0])*dx+(y-a[1])*dy)/L;t=t<0?0:t>1?1:t;F ex=x-a[0]-dx*t,ey=y-a[1]-dy*t,r=a[2]+(b[2]-a[2])*t;F rr=r<.7f?.7f:r;F q=1-(ex*ex+ey*ey)/(rr*rr);if(q<=0)continue;F z=sqrtf(q)*r*k0*(r<.7f?r/.7f:1);int k=y*w+x;if(z>H[k]){H[k]=z;T[k]=tone;}}}}
