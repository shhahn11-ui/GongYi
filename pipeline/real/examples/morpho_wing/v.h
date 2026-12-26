#include <math.h>
#include <string.h>
#include <stdlib.h>
#include <stdint.h>
typedef float F;typedef unsigned char u8;typedef struct{F x,y,z;}V;
#define PI 3.14159265f
static inline V v3(F a,F b,F c){V r={a,b,c};return r;}
static inline V ad(V a,V b){return v3(a.x+b.x,a.y+b.y,a.z+b.z);}static inline V sb(V a,V b){return v3(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V mu(V a,F k){return v3(a.x*k,a.y*k,a.z*k);}static inline V mm(V a,V b){return v3(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline F dt(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline V nm(V a){return mu(a,1/sqrtf(dt(a,a)+1e-20f));}
static inline V mad(V a,V d,F t){return v3(a.x+d.x*t,a.y+d.y*t,a.z+d.z*t);}static inline V mixv(V a,V b,F t){return ad(mu(a,1-t),mu(b,t));}
static inline V refl(V d,V n){return mad(d,n,-2*dt(d,n));}
static inline V refr(V d,V n,F e){F c=-dt(n,d),k=1-e*e*(1-c*c);if(k<0)return refl(d,n);return nm(mad(mu(d,e),n,e*c-sqrtf(k)));}
static inline F cl(F x,F a,F b){return x<a?a:x>b?b:x;}static inline F ss(F a,F b,F x){F t=cl((x-a)/(b-a),0,1);return t*t*(3-2*t);}
static inline F mn(F a,F b){return a<b?a:b;}static inline F mx(F a,F b){return a>b?a:b;}static inline F mix(F a,F b,F t){return a+(b-a)*t;}
static inline uint32_t hh(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static inline F h3(int i,int j,int k){return hh((uint32_t)i*73856093u^(uint32_t)j*19349663u^(uint32_t)k*83492791u)*(1.f/4294967296.f);}
static F n3(V p){F fx=floorf(p.x),fy=floorf(p.y),fz=floorf(p.z);int i=fx,j=fy,k=fz;F x=p.x-fx,y=p.y-fy,z=p.z-fz;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);
#define Q(a,b,c) h3(i+a,j+b,k+c)
 return ((Q(0,0,0)*(1-x)+Q(1,0,0)*x)*(1-y)+(Q(0,1,0)*(1-x)+Q(1,1,0)*x)*y)*(1-z)+((Q(0,0,1)*(1-x)+Q(1,0,1)*x)*(1-y)+(Q(0,1,1)*(1-x)+Q(1,1,1)*x)*y)*z;}
static inline F ggx(F nh,F r){F a=r*r;a*=a;F d=nh*nh*(a-1)+1;return a/(3.1416f*d*d+1e-7f);}
