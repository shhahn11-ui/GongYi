#include "v.h"
#include <stdio.h>
// splats lit atoms. at: x y z r  cr cg cb em  ox oy oz (blocked direction) . lights: x y z r g b
static inline V vv(const F*c){return v3(c[0],c[1],c[2]);}
void atoms(F*out,F*zb,int w,int h,F f,const F*cam,const F*at,int n,const F*li,int nl,const F*amb){V o=vv(cam),A=vv(cam+3),B=vv(cam+6),D=vv(cam+9);int*id=malloc(w*h*4);for(int i=0;i<w*h;i++){zb[i]=1e6;id[i]=-1;out[3*i]=out[3*i+1]=out[3*i+2]=0;}
 for(int k=0;k<n;k++){const F*a=at+11*k;V q=sb(vv(a),o);F z=dt(q,D);F r=a[3];if(z<r+.3f)continue;V c=v3(dt(q,A),dt(q,B),z);F R=r*f/z*1.02f+1.5f;F cx=c.x/z*f+w*.5f,cy=c.y/z*f+h*.5f;int x0=mx(0,cx-R),x1=mn(w-1,cx+R+1),y0=mx(0,cy-R),y1=mn(h-1,cy+R+1);if(x0>x1||y0>y1)continue;F cc=dt(c,c)-r*r;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){F X=(x+.5f-w*.5f)/f,Y=(y+.5f-h*.5f)/f;F il=1/sqrtf(X*X+Y*Y+1);V d=v3(X*il,Y*il,il);F b=dt(c,d);F q_=b*b-cc;if(q_<0)continue;F t=b-sqrtf(q_);F zz=t*d.z;int i=y*w+x;if(zz<zb[i]){zb[i]=zz;id[i]=k;}}}
 V K1=nm(v3(-.55f,-.75f,.62f)),K2=nm(v3(.8f,-.25f,-.35f));
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){int i=y*w+x;int k=id[i];if(k<0)continue;const F*a=at+11*k;F X=(x+.5f-w*.5f)/f,Y=(y+.5f-h*.5f)/f,z=zb[i];V p=ad(o,mu(ad(ad(mu(A,X),mu(B,Y)),D),z));V n_=mu(sb(p,vv(a)),1/a[3]);V v=nm(sb(o,p));
  F oc=1;{F rad=.55f*f/z;static const F sx[12]={.3f,-.25f,.05f,-.5f,.6f,-.1f,.75f,-.8f,.2f,-.45f,.95f,-.3f},sy[12]={.1f,.3f,-.4f,-.2f,-.45f,.65f,.3f,.35f,-.85f,-.75f,-.1f,.9f};F s=0;F ro=6.283f*h3(x,y,1),c0=cosf(ro),s0=sinf(ro);for(int q=0;q<12;q++){int xx=x+(sx[q]*c0-sy[q]*s0)*rad,yy=y+(sx[q]*s0+sy[q]*c0)*rad;if(xx<0||yy<0||xx>=w||yy>=h)continue;F dz=z-zb[yy*w+xx];if(dz>.06f)s+=ss(1.6f,.3f,dz)*ss(.06f,.25f,dz);}oc=1-s/12*.95f;}
  F bl=cl(1-1.05f*(.45f*sqrtf(a[8]*a[8]+a[9]*a[9]+a[10]*a[10])+.55f*mx(0,n_.x*a[8]+n_.y*a[9]+n_.z*a[10])),.10f,1);oc*=bl;
  V L=mu(v3(.95f,.92f,.95f),mx(0,dt(n_,K1)*.8f+.2f)*(.35f+.65f*oc));L=ad(L,mu(v3(.16f,.22f,.36f),mx(0,dt(n_,K2)*.7f+.3f)));L=ad(L,vv(amb));L=mu(L,oc);V al=vv(a+4);V sp=v3(0,0,0);
  F s1=powf(mx(0,dt(n_,nm(ad(K1,v)))),28);sp=mu(v3(1,1,1),s1*.16f*oc);F nv=cl(dt(n_,v),0,1);F rim=powf(1-nv,3);
  for(int q=0;q<nl;q++){V d=sb(vv(li+6*q),p);F r2=dt(d,d);if(r2>120)continue;V u=mu(d,1/sqrtf(r2+1e-5f));V c=vv(li+6*q+3);F e=mx(0,dt(n_,u)*.75f+.25f)/(r2+.45f);L=ad(L,mu(c,e*(.4f+.6f*oc)));F s2=powf(mx(0,dt(n_,nm(ad(u,v)))),40);sp=ad(sp,mu(c,s2*.22f/(r2+.6f)));}
  V c=ad(mm(al,L),sp);c=ad(c,mu(mm(v3(.5f,.5f,.55f),ad(vv(amb),v3(.10f,.11f,.14f))),rim*oc));c=ad(c,mu(al,a[7]*(.6f+.4f*nv)));F fg=expf(-mx(0,p.y-1.5f)*.38f);c=mu(c,fg);out[3*i]=c.x;out[3*i+1]=c.y;out[3*i+2]=c.z;}
 free(id);}
