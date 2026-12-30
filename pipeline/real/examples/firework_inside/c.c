#include "v.h"
static V vv(const F*c){return v3(c[0],c[1],c[2]);}
static F fbm(V p,int n){F s=0,a=.5f;for(int i=0;i<n;i++){s+=a*n3(p);p=v3(p.x*2.03f+17.1f,p.y*2.03f+3.7f,p.z*2.03f+9.2f);a*=.5f;}return s;}
// ================= night city: river 12<y<shore, blocks of CS metres
#define CS 46.f
static F n2(F x,F y,int k){return n3(v3(x,y,k*13.7f+.5f));}
static inline F shoreN(F x){return 560+55*sinf(x*.0021f+.6f)+18*sinf(x*.0067f);}
static inline F shoreS(F x){return -8+30*sinf(x*.0016f+2.2f)*ss(120,500,fabsf(x));}
static int bld(int i,int j,F*hx,F*hy,F*H){F x=(i+.5f)*CS,y=(j+.5f)*CS;if(y>shoreS(x)-70&&y<shoreN(x)+42)return 0;if(fabsf(x+235)<38&&y>0&&y<1000)return 0;F u=h3(i,j,1);if(u<.13f)return 0;
 F tw=n2(x*.0017f+4,y*.0017f,3);F b=18+42*h3(i,j,2);b+=ss(.44f,.74f,tw)*190*powf(h3(i,j,3),1.5f);if(h3(i,j,4)>.90f)b+=55;b=mn(b,232);if(y>shoreN(x)&&y<shoreN(x)+110)b=mn(b*1.15f,150);*H=b;*hx=11+5.5f*h3(i,j,5);*hy=11+5.5f*h3(i,j,6);return 1;}
static V wcol(F u){return u<.50f?v3(1.f,.72f,.42f):u<.80f?v3(1.f,.88f,.70f):u<.93f?v3(.72f,.86f,1.f):v3(1.f,.50f,.25f);}
static V LP,LC;static F FWc;
static V blit(V p,V n){V l=sb(LP,p);F d2=dt(l,l),d=sqrtf(d2);F k=mx(0,dt(n,l)/d);return mu(LC,(k*.85f+.15f)*(330.f*330.f)/(d2+9000));}
static V facade(V p,V n,int i,int j,F fp,F H){int ax=fabsf(n.x)>.5f;F u=ax?p.y:p.x,v=p.z;F ty=h3(i,j,10);F cw=ty<.3f?1.5f:ty<.7f?2.6f+h3(i,j,7):4.2f,ch=ty<.3f?3.7f:3.0f;F b=h3(i,j,8),pr=.07f+.36f*b*b;if(h3(i,j,9)>.88f)pr=.55f;
 F a=u/cw,c=v/ch;int ia=floorf(a),ic=floorf(c);F fa=a-ia,fc=c-ic;F w=ss(1.15f*ch,.40f*ch,fp);int s=(ax?(n.x>0?1:2):(n.y>0?3:4));F bc=h3(i,j,11);V avg=mu(wcol(bc),pr*.50f);V r=mu(avg,1-w);
 if(w>0){F q=h3(ia*7+i*911+s,ic*3+j*577,21);if(ty<.3f)q=q*.45f+.55f*h3(i*911+s+(ia>>3)*5,ic*3+j*577,24);if(q<pr&&v<H-2.5f){F e=fp/ch*.7f+.03f;F m=ss(.14f-e,.14f+e,fa)*ss(.86f+e,.86f-e,fa)*ss(.22f-e,.22f+e,fc)*ss(.84f+e,.84f-e,fc);F k=h3(ia+i*31,ic+j*17,22);k=.25f+1.7f*k*k;r=ad(r,mu(wcol(h3(ia+i*7,ic+j*5,23)*.6f+bc*.4f),m*k*w));}}
 V al=mu(v3(.10f,.105f,.12f),.6f+.6f*h3(i,j,12));F g=expf(-p.z/16.f);V li=ad(blit(p,n),ad(v3(.020f,.021f,.032f),mu(v3(.16f,.10f,.05f),g)));V z=ad(mu(r,.62f),mm(al,li));F ed=h3(i,j,13);if(ed>.95f&&H>60){F e=ss(1.4f+fp,.4f,fabsf(v-(H-1.5f)));z=ad(z,mu(ed>.983f?v3(.25f,.6f,1.f):ed>.966f?v3(1.f,.75f,.45f):v3(1.f,.25f,.4f),1.5f*e*mn(1,1.6f/(fp+.8f))));}F g2=expf(-p.z/5.f);z=ad(z,mu(v3(1.f,.62f,.30f),.28f*g2*(.4f+.6f*n2(u*.12f,i+j*3.f,4))));return z;}
static V sky(V d){F z=mx(d.z,0);V c=ad(mu(v3(.075f,.048f,.052f),expf(-z*9)),mu(v3(.022f,.026f,.052f),expf(-z*2.2f)));c=ad(c,v3(.0022f,.0030f,.0075f));
 F az=atan2f(d.x,d.y);F r=.030f+.050f*n2(az*3+20,1,5)+.022f*n2(az*9+20,2,5)+.006f*n2(az*40+90,3,5);F m=ss(r+FWc,r-FWc,d.z);c=mixv(c,ad(v3(.012f,.011f,.017f),mu(v3(.05f,.034f,.034f),expf(-mx(d.z,0)*50))),m*.92f);return c;}
// bridge: deck along y at x=BX, z 17..20
#define BX -235.f
static V trace(V o,V d,F*T,int*wat,V*wp){*wat=0;F tb=1e9;V n=v3(0,0,1);int hit=0;V idv=v3(1/(fabsf(d.x)<1e-6f?1e-6f:d.x),1/(fabsf(d.y)<1e-6f?1e-6f:d.y),1/(fabsf(d.z)<1e-6f?1e-6f:d.z));
 F tg=d.z<-1e-6f?-o.z/d.z:1e9;F tm=mn(tg,5200);int bi=0,bj=0;F bH=0;
 // DDA
 if(!(d.z>0&&o.z>260)){int i=floorf(o.x/CS),j=floorf(o.y/CS);int si=d.x>0?1:-1,sj=d.y>0?1:-1;F tx=((i+(d.x>0))*CS-o.x)*idv.x,ty=((j+(d.y>0))*CS-o.y)*idv.y,dx=CS*fabsf(idv.x),dy=CS*fabsf(idv.y);F t=0;
  if(o.z>235&&d.z<0){t=(235-o.z)/d.z;if(t<tm){V p=mad(o,d,t);i=floorf(p.x/CS);j=floorf(p.y/CS);tx=((i+(d.x>0))*CS-o.x)*idv.x;ty=((j+(d.y>0))*CS-o.y)*idv.y;}}
  for(int k=0;k<330&&t<tm;k++){F te=mn(tx,ty);F z0=o.z+d.z*t;if(d.z>0&&z0>235)break;F hx,hy,H;if(bld(i,j,&hx,&hy,&H)){F zl=mn(z0,o.z+d.z*te);if(zl<H){F cx=(i+.5f)*CS,cy=(j+.5f)*CS;F a=(cx-hx-o.x)*idv.x,b=(cx+hx-o.x)*idv.x,c=(cy-hy-o.y)*idv.y,e=(cy+hy-o.y)*idv.y,f=(0-o.z)*idv.z,g=(H-o.z)*idv.z;F x0=mn(a,b),x1=mx(a,b),y0=mn(c,e),y1=mx(c,e),zz0=mn(f,g),zz1=mx(f,g);F n_=mx(x0,mx(y0,zz0)),f_=mn(x1,mn(y1,zz1));if(n_<f_&&n_>0&&n_<tm){tb=n_;hit=1;bi=i;bj=j;bH=H;n=n_==x0?v3(d.x>0?-1:1,0,0):n_==y0?v3(0,d.y>0?-1:1,0):v3(0,0,1);break;}}}
   t=te;if(tx<ty){tx+=dx;i+=si;}else{ty+=dy;j+=sj;}}}
 // bridge deck + piers
 {F B[2][6]={{BX-13,-40,16.5f,BX+13,1000,20},{0}};F a=(B[0][0]-o.x)*idv.x,b=(B[0][3]-o.x)*idv.x,c=(B[0][1]-o.y)*idv.y,e=(B[0][4]-o.y)*idv.y,f=(B[0][2]-o.z)*idv.z,g=(B[0][5]-o.z)*idv.z;F n_=mx(mn(a,b),mx(mn(c,e),mn(f,g))),f_=mn(mx(a,b),mn(mx(c,e),mx(f,g)));if(n_<f_&&n_>0&&n_<mn(tb,tg)){tb=n_;hit=2;n=n_==mn(a,b)?v3(d.x>0?-1:1,0,0):n_==mn(f,g)?v3(0,0,d.z>0?-1:1):v3(0,-1,0);}
  F t=(BX-o.x)*idv.x;if(t>0&&t<mn(tb,tg)){V p=mad(o,d,t);if(p.z<17&&p.z>0&&p.y>10&&p.y<600){F q=p.y/62-floorf(p.y/62)-.5f;F wd=2.6f+3.f*powf(p.z/17,3);if(fabsf(q)*62<wd){tb=t;hit=3;n=v3(-1,0,0);}}}}
 V hz=v3(.058f,.040f,.046f);
 if(hit){*T=tb;V p=mad(o,d,tb);F fp=tb*FWc;V c;if(hit==1){if(n.z>.5f){F rx=p.x-floorf(p.x/CS)*CS-CS*.5f,ry=p.y-floorf(p.y/CS)*CS-CS*.5f,hx,hy,HH_;bld(bi,bj,&hx,&hy,&HH_);F ed=mn(hx-fabsf(rx),hy-fabsf(ry));F par=ss(1.1f+fp,.6f,ed);F un=h3((int)floorf(rx/4.6f+50)+bi*31,(int)floorf(ry/4.6f+50)+bj*17,33);F q1=rx/4.6f-floorf(rx/4.6f),q2=ry/4.6f-floorf(ry/4.6f);F bx=(un>.72f?1:0)*ss(.10f,.16f,mn(mn(q1,1-q1),mn(q2,1-q2)));bx*=ss(5,1,fp)*(ed>2.5f);c=mu(mm(v3(.055f,.057f,.066f),ad(blit(p,n),v3(.05f,.045f,.05f))),(.5f+h3(bi,bj,31))*(1+1.3f*par+1.1f*bx-.5f*(un<.12f)));}else c=facade(p,n,bi,bj,fp,bH);}
  else{V al=hit==2&&n.z>.5f?v3(.055f,.055f,.06f):v3(.12f,.115f,.11f);if(hit==2&&n.z>.5f){F q=fabsf(p.x-BX);F ln=ss(.35f+fp,.1f,fabsf(q-12.2f))+ss(.3f+fp,.1f,fabsf(q-.5f))+ss(.25f+fp,.1f,fabsf(q-6))*(sinf(p.y*.6f)>0);al=ad(al,mu(v3(1,1,1),.4f*mn(ln,1)));}F s=hit==2?ss(-.3f,.3f,sinf(p.y*.2f)):0;c=mm(al,ad(blit(p,n),mu(v3(.55f,.34f,.16f),hit==2?(n.z>.5f?1.9f:.30f+.15f*s):.10f)));}
  F h=1-expf(-tb/5200);return mixv(c,hz,h);}
 if(tg<2.5e4f){*T=tg;V p=mad(o,d,tg);F N=shoreN(p.x),S=shoreS(p.x);if(p.y>S&&p.y<N){*wat=1;*wp=p;return v3(0,0,0);}
  F fp=tg*FWc/mx(.05f,-d.z);F gx=p.x/CS-floorf(p.x/CS+.5f),gy=p.y/CS-floorf(p.y/CS+.5f);F st=mn(fabsf(gx),fabsf(gy))*CS;F ro=ss(9+fp,5,st);ro=mix(ro,.28f,ss(20,120,fp));
  F ds=p.y>N?p.y-N:S-p.y;F pk=ss(64,52,ds);ro*=1-pk;F lx=p.x-7-CS*floorf((p.x-7)/CS+.5f),ly=p.y-7-CS*floorf((p.y-7)/CS+.5f);F pool=1/(1+(lx*lx+ly*ly)/70.f);pool=mix(pool,.20f,ss(8,40,fp));F det=.75f+.5f*n2(p.x*.22f,p.y*.22f,8);
  V c=mu(v3(1.f,.56f,.22f),ro*det*(.075f+.62f*pool)*(.55f+.9f*n2(p.x*.0016f,p.y*.0016f,9)));
  F tr=n2(p.x*.13f,p.y*.13f,4),t2=n2(p.x*.34f,p.y*.34f,5);c=ad(c,mu(v3(.55f,.62f,.26f),pk*(.012f+.10f*pool)*ss(.30f,.75f,.6f*tr+.4f*t2)));
  F e_=fabsf(ds-7);F prom=ss(3.2f+fp,1.6f,e_)*mn(1,3.2f/(1.6f+fp));F px=p.x/24-floorf(p.x/24+.5f);F pp_=1/(1+px*px*30);c=ad(c,mu(v3(1.f,.64f,.30f),prom*(.10f+.42f*mix(pp_,.45f,ss(8,30,fp)))+.10f*pp_*ss(26,6,ds)));
  c=ad(c,mm(v3(.045f,.045f,.05f),ad(blit(p,n),v3(.02f,.02f,.03f))));
  F far=ss(3500,7000,tg);c=mixv(c,mu(v3(1.f,.70f,.42f),.10f*powf(n2(p.x*.004f,p.y*.004f,6),2)*2),far);F h=1-expf(-tg/5200);return mixv(c,hz,h);}
 *T=3e4;return sky(d);}
// out: colour; R: mirror colour on water; M: fresnel mask; N: ripple (2)
void city(F*out,F*zb,F*R,F*M,F*N,int w,int h,F f,const F*g,int ex){V o=vv(g),a=vv(g+3),b=vv(g+6),fw=vv(g+9);LP=vv(g+12);LC=vv(g+15);F tw=g[18];FWc=1/f;
 static const F OX[5]={0,-.36f,.36f,-.14f,.14f},OY[5]={0,.14f,-.14f,-.36f,.36f};
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){int k=j*w+i;V c=v3(0,0,0),r=c;F m=0,z=0;for(int e=0;e<ex;e++){F x=(i+.5f+OX[e]-w*.5f)/f,y=(j+.5f+OY[e]-h*.5f)/f;V d=nm(ad(fw,ad(mu(a,x),mu(b,y))));F t;int wt;V wp;V q=trace(o,d,&t,&wt,&wp);if(!e)z=t*dt(d,fw);
   if(wt){V d2=v3(d.x,d.y,-d.z);F t2;int w2;V wq;V o2=v3(wp.x,wp.y,.05f);V u=trace(o2,d2,&t2,&w2,&wq);r=ad(r,u);F gz=mx(-d.z,.12f);F fr=.045f+.75f*powf(1-gz,5);m+=fr;q=mu(v3(.004f,.007f,.011f),1);q=ad(q,mu(LC,.0025f));
    if(!e){F s=t*FWc;F f1=ss(6,1,s),f2=ss(26,5,s);N[2*k]=(n3(v3(wp.x*.35f,wp.y*.55f,tw*1.3f))-.5f)*f1+(n3(v3(wp.x*.075f,wp.y*.13f,tw*.7f))-.5f)*f2;N[2*k+1]=(n3(v3(wp.x*.35f+50,wp.y*.55f,tw*1.3f))-.5f)*f1+(n3(v3(wp.x*.075f+50,wp.y*.13f,tw*.7f))-.5f)*f2;}}
   c=ad(c,q);}F s=1.f/ex;out[3*k]=c.x*s;out[3*k+1]=c.y*s;out[3*k+2]=c.z*s;R[3*k]=r.x*s;R[3*k+1]=r.y*s;R[3*k+2]=r.z*s;M[k]=m*s;zb[k]=z;}}
// lamps, bridge lights, roof beacons: x y z size r g b
int lamps(F*o,int mxn){int n=0;
#define L_(X,Y,Z,S,R_,G_,B_) if(n<mxn){F*q=o+7*n++;q[0]=X;q[1]=Y;q[2]=Z;q[3]=S;q[4]=R_;q[5]=G_;q[6]=B_;}
 for(int j=-52;j<72;j++)for(int i=-66;i<67;i++){F x=i*CS,y=j*CS;F r2=x*x+(y-300)*(y-300);if(r2>9.4e6f)continue;F N=shoreN(x),S=shoreS(x);if(!(y>S-60&&y<N+20)){F u=h3(i,j,41);if(u<.80f){if(u<.6f)L_(x+7,y+7,9,.55f,1.f,.60f,.26f)else L_(x+7,y+7,9,.55f,.85f,.93f,1.f)}
   if(i%6==0||j%7==0)for(int k=0;k<3;k++){F v=h3(i*3+k,j,42);F s=h3(i,j*3+k,43)*CS;int al=j%7==0;if(v>.5f){L_(x+(al?s:-2),y+(al?-2:s),1,.42f,1.f,.95f,.85f)}else{L_(x+(al?s:2),y+(al?2:s),1,.38f,1.f,.10f,.05f)}}
   F hx,hy,H;if(bld(i,j,&hx,&hy,&H)&&H>105){L_((i+.5f)*CS,(j+.5f)*CS,H+3,.8f,1.f,.07f,.04f)}
   else if(H>45&&h3(i,j,44)>.86f){F q=h3(i,j,45);if(q<.33f){L_((i+.5f)*CS,(j+.5f)*CS-14,H-3,.95f,.25f,.55f,1.f)}else if(q<.66f){L_((i+.5f)*CS,(j+.5f)*CS-14,H-3,.95f,1.f,.25f,.35f)}else L_((i+.5f)*CS,(j+.5f)*CS-14,H-3,.95f,.3f,1.f,.7f)}}}
 for(F x=-1900;x<1900;x+=24){L_(x,shoreN(x)+5,6,.5f,1.f,.70f,.36f)if(fabsf(x)>60)L_(x,shoreS(x)-5,5,.36f,1.f,.70f,.36f)}
 for(F y=-20;y<1000;y+=20){L_(BX-12,y,28,.45f,1.f,.80f,.50f)L_(BX+12,y,28,.45f,1.f,.80f,.50f)}
 for(F y=-20;y<1000;y+=7){L_(BX+13.4f,y,16.2f,.22f,.30f,.62f,1.f)}
 for(int k=0;k<80;k++){F y=-20+1000*h3(k,1,46);int s=k&1;if(s){L_(BX+5,y,21,.4f,1.f,.95f,.85f)}else L_(BX-5,y,21,.36f,1.f,.10f,.05f)}
 return n;}
// smoke lit from bursts: returns premult rgb + alpha at w*h
void smoke(F*out,int w,int h,F f,const F*g,int nb,const F*B,F tw,int NS){V o=vv(g),a=vv(g+3),b=vv(g+6),fw=vv(g+9);
 #pragma GCC ivdep
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){V d=nm(ad(fw,ad(mu(a,(i+.5f-w*.5f)/f),mu(b,(j+.5f-h*.5f)/f))));F A=0;V C=v3(0,0,0);F jt=h3(i,j,3);
  for(int q=0;q<nb;q++){const F*e=B+8*q;V c=v3(e[0]-o.x,e[1]-o.y,e[2]-o.z);F R=e[3];F bt=dt(c,d),dd=dt(c,c)-bt*bt;if(dd>R*R||e[7]<=0)continue;F hh_=sqrtf(R*R-dd),t0=mx(bt-hh_,0),t1=bt+hh_;if(t1<=0)continue;F st=(t1-t0)/NS;
   for(int k=0;k<NS;k++){F t=t0+(k+jt)*st;V p=sb(mu(d,t),c);F r=sqrtf(dt(p,p))/R;V u=v3(p.x/R*2.1f+e[0]*.01f+tw*.05f,p.y/R*2.1f+q*7,p.z/R*2.1f);F den=fbm(u,4)-.40f-.30f*r*r;if(den<=0)continue;den*=e[7]*3.2f*ss(1,.75f,r);F al=1-expf(-den*st/R*2.2f);F l=1/(1+9*r*r);V s=mu(v3(e[4],e[5],e[6]),l);s=ad(s,v3(.004f,.004f,.006f));C=ad(C,mu(s,al*(1-A)));A+=al*(1-A);}}
  int k=j*w+i;out[4*k]=C.x;out[4*k+1]=C.y;out[4*k+2]=C.z;out[4*k+3]=A;}}
// additive sprites: sx sy r(px) flux rgb ; kind by radius: small gaussian, big = bokeh disc
void splat(F*im,int w,int h,int n,const F*p){for(int q=0;q<n;q++,p+=6){F x=p[0],y=p[1],r=p[2];if(r<1.7f){F s=mx(r,.75f)*.62f;F k=1/(2*s*s),nr=k/PI;int R=ceilf(s*3.2f);int x0=mx(0,floorf(x)-R),x1=mn(w-1,floorf(x)+R),y0=mx(0,floorf(y)-R),y1=mn(h-1,floorf(y)+R);
   for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){F dx=i+.5f-x,dy=j+.5f-y;F g=expf(-(dx*dx+dy*dy)*k)*nr;F*o=im+3*(j*w+i);o[0]+=p[3]*g;o[1]+=p[4]*g;o[2]+=p[5]*g;}}
  else{F nr=1/(PI*r*r);int R=ceilf(r+1);int x0=mx(0,floorf(x)-R),x1=mn(w-1,floorf(x)+R),y0=mx(0,floorf(y)-R),y1=mn(h-1,floorf(y)+R);F ed=mx(1.f,r*.16f);for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){F dx=i+.5f-x,dy=j+.5f-y,d=sqrtf(dx*dx+dy*dy);F g=ss(r+ed*.5f,r-ed*.5f,d)*nr;if(g<=0)continue;F*o=im+3*(j*w+i);o[0]+=p[3]*g;o[1]+=p[4]*g;o[2]+=p[5]*g;}}}}
// ================= burning bead (unit radius), camera relative
static V HV;static F HB,HCUT,HT,HF;static V hc1,hc2;
static inline V lay_t(F r){return r>.72f?v3(.62f,.13f,.085f):r>.44f?v3(.20f,.50f,.17f):v3(.10f,.24f,.62f);}
static V fcol[3]={{1.f,.085f,.035f},{.10f,1.f,.13f},{.09f,.24f,1.f}};
static V flc(F rb){V a=mixv(fcol[1],fcol[0],ss(.70f,.76f,rb));return mixv(fcol[2],a,ss(.42f,.48f,rb));}
static F bsd(V p,F rb){F r=sqrtf(dt(p,p));F s=r-rb;if(s<.2f){V q=mu(p,3.4f);s+=.055f*(n3(q)-.5f)+.045f*(n3(mu(p,8.5f))-.5f)+.018f*(n3(mu(p,23.f))-.5f);}
 if(HCUT>0){F c=mn(dt(p,hc1),dt(p,hc2))-(1-HCUT)*1.15f;/*removed where both > 0*/c+=.018f*(n3(mu(p,14.f))-.5f)+.010f*(n3(mu(p,37.f))-.5f);s=mx(s,c);}return s;}
void bead(F*out,F*al,int w,int h,F f,const F*g){V o=vv(g),a=vv(g+3),b=vv(g+6),fw=vv(g+9);HV=vv(g+12);HB=g[15];HCUT=g[16];HT=g[17];HF=g[18];hc1=vv(g+19);hc2=vv(g+22);F step=g[25];V fc=flc(HB);V hot=ad(mu(fc,.75f),v3(.30f,.27f,.24f));
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){int k=j*w+i;V d=nm(ad(fw,ad(mu(a,(i+.5f-w*.5f)/f),mu(b,(j+.5f-h*.5f)/f))));V C=v3(0,0,0);F A=0;
  F bt=-dt(o,d),dd=dt(o,o)-bt*bt;F t=1e9;int hit=0;if(dd<1.2f&&bt>0){t=mx(bt-1.12f,0);for(int s=0;s<110&&t<bt+1.2f;s++){F e=bsd(mad(o,d,t),HB);if(e<.0012f){hit=1;break;}t+=e*.72f;}}
  V sc=v3(0,0,0);if(hit){V p=mad(o,d,t);F e=.004f;F q=bsd(p,HB);V n=nm(v3(bsd(v3(p.x+e,p.y,p.z),HB)-q,bsd(v3(p.x,p.y+e,p.z),HB)-q,bsd(v3(p.x,p.y,p.z+e),HB)-q));F r=sqrtf(dt(p,p));F cutf=ss(.045f,.075f,HB-r);
   /* cut face: granular layers */
   F gr=.5f*n3(mu(p,26.f))+.3f*n3(mu(p,55.f))+.2f*n3(mu(p,110.f));F rr=r+.018f*(n3(mu(p,9.f))-.5f);V al_=mixv(v3(.13f,.125f,.13f),lay_t(rr),.62f);F bd=mn(fabsf(rr-.72f),fabsf(rr-.44f));{F w1=n3(mu(p,19.f)),w2=n3(mu(p,41.f)),w3=n3(mu(p,88.f));F gg=ss(.25f,.75f,.45f*w1+.35f*w2+.2f*w3);al_=mu(al_,(.22f+1.45f*gg*gg)*(.25f+.75f*ss(.003f,.026f,bd)));}if(gr>.66f)al_=ad(al_,mu(v3(.35f,.33f,.30f),(gr-.66f)*3));
   F rim=expf(-(HB-r)*7.5f);V L1=nm(ad(ad(mu(a,-.85f),mu(b,-.35f)),mu(fw,-.25f)));F nl=.16f+1.15f*mx(0,dt(n,L1));V cut=mm(al_,ad(mu(v3(1.f,.94f,.88f),1.05f*nl),mu(fc,1.1f*rim)));cut=ad(cut,mu(hot,2.6f*expf(-(HB-r)*38)));
   V pw=ad(mu(p,3.1f),mu(v3(n3(mu(p,5.f)),n3(ad(mu(p,5.f),v3(8,1,3))),HT*.35f),1.3f));F r1=1-fabsf(2*n3(pw)-1),r2=1-fabsf(2*n3(mu(pw,2.3f))-1),r3=1-fabsf(2*n3(mu(pw,5.1f))-1);F fr=.5f*powf(r1,5)+.36f*powf(r2,5)+.24f*powf(r3,4);F ck=ss(.10f,.62f,fr+.22f*(n3(mu(p,1.7f))-.4f));F nv=mx(0,-dt(n,d));V sf=ad(mu(hot,.04f+2.6f*ck*ck),mu(fc,.16f+.75f*(1-nv)*(1-nv)));F gs=n3(mu(p,48.f));sf=mu(sf,.55f+.9f*gs);sc=mixv(sf,cut,cutf);A=1;}
  /* flame */
  F Tm=hit?t:1e9;V fl=v3(0,0,0);V cc=mu(HV,2.3f);V oc=sb(o,cc);F B2=-dt(oc,d),D2=dt(oc,oc)-B2*B2;F RR=4.2f;if(D2<RR*RR&&HF>0){F hf=sqrtf(RR*RR-D2),t0=mx(B2-hf,0),t1=mn(B2+hf,Tm);if(t1>t0){int NS=mx(6,(t1-t0)/step);F st=(t1-t0)/NS;F jt=h3(i,j,7);
    for(int s=0;s<NS;s++){V p=mad(o,d,t0+(s+jt)*st);F x=dt(p,HV);V pr=mad(p,HV,-x);F rho=sqrtf(dt(pr,pr));F xt=mx(x,0);F wd=mix(HB+.10f,.62f*HB+.12f,ss(0,5.5f,xt));F r=x>0?rho:sqrtf(rho*rho+x*x);F e=(r-wd*(x>0?1:1.f))/(.10f+.10f*xt);if(e>3.5f)continue;
     
     V q=v3(p.x*2.1f-HV.x*HT*1.8f,p.y*2.1f-HV.y*HT*1.8f,p.z*2.1f-HV.z*HT*1.8f);F nn=fbm(q,3)-.44f;e-=nn*(3.f+2.8f*ss(0,3,xt));F den=1/(1+expf(e*3.2f));den*=expf(-xt*.62f)*ss(6.2f,3.6f,xt);if(x>.0f&&r<HB)den*=ss(-.2f,1.2f,xt-.55f);if(HCUT>0){F c=mn(dt(p,hc1),dt(p,hc2))-(1-HCUT)*1.15f;den*=1-.97f*ss(-.12f,.22f,c)*(1-ss(.5f,2.f,x));}if(den<.003f)continue;
     F core=ss(.35f,.95f,den);V c=ad(fc,mu(v3(.55f,.50f,.42f),core*core*.55f));fl=ad(fl,mu(c,den*st*HF*1.25f));}}}
  out[3*k]=sc.x+fl.x;out[3*k+1]=sc.y+fl.y;out[3*k+2]=sc.z+fl.z;al[k]=A;}}
// ================= shell: beads + paper halves. all in shell frame relative to camera; R=1 is 15 cm
static F*SM;static int SMN;static V KL_,KA,KB;
static F shq(V p,F bias){F x=(dt(p,KA)/3.2f*.5f+.5f)*SMN,y=(dt(p,KB)/3.2f*.5f+.5f)*SMN,z=dt(p,KL_);F s=0;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){int X=x+i*2.2f,Y=y+j*2.2f;if(X<0||Y<0||X>=SMN||Y>=SMN){s+=1;continue;}s+=SM[Y*SMN+X]<z+bias?1:0;}return s/9;}
// halves: H[k]: centre(3) normal-of-cut n(3) up u(3) side s(3) alpha
static int hemi(V o,V d,const F*H,F*T,V*N,int*in,V*loc){V c=vv(H),n=vv(H+3);V q=sb(o,c);F b=dt(q,d);int r=0;F best=*T;
 for(int k=0;k<2;k++){F R=k?.945f:1.f;F dd=b*b-dt(q,q)+R*R;if(dd<0)continue;dd=sqrtf(dd);for(int s=0;s<2;s++){F t=-b+(s?dd:-dd);if(t<1e-3f||t>=best)continue;V p=mad(q,d,t);if(dt(p,n)>0)continue;best=t;r=1;*N=mu(p,1/R);*in=k;if(k)*N=mu(*N,-1);*loc=p;}}
 F dn=dt(d,n);if(fabsf(dn)>1e-5f){F t=-dt(q,n)/dn;if(t>1e-3f&&t<best){V p=mad(q,d,t);F r2=dt(p,p);if(r2<1&&r2>.945f*.945f){best=t;r=1;*N=dn<0?n:mu(n,-1);*in=2;*loc=p;}}
  /* packed dark filling disc, recessed */
  F t2=-(dt(q,n)+.030f)/dn;if(H[12]<5&&t2>1e-3f&&t2<best&&dn<0){V p=mad(q,d,t2);F r2=dt(p,p);if(r2<.945f*.945f){best=t2;r=1;*N=n;*in=3;*loc=p;}}}
 *T=best;return r;}
static V paper(V l,V N,const F*H,F*rough){V n=vv(H+3),u=vv(H+6),s=vv(H+9);V p=nm(v3(dt(l,s),dt(l,u),dt(l,n)));F side=fmodf(H[12],10);
 /* pasted kraft strips running over the pole of each half + a belt at the seam */
 F lum=1,ed=0;for(int k=0;k<4;k++){F an=k*.785f+.2f+side;F x=p.x*cosf(an)+p.y*sinf(an);F q=x/.30f+k*.37f;int iq=floorf(q);F fq=q-iq;F v=h3(iq,k,51+(int)side);F e=ss(.0f,.035f,fq)*ss(1.f,.985f,fq);if(v>.35f){lum=mix(lum,.80f+.36f*h3(iq,k,52),.75f);ed=mx(ed,(1-e)*.55f);}}
 F ba=ss(.115f,.105f,fabsf(p.z));F fb=n3(v3(p.x*9,p.y*60,p.z*60))*.5f+n3(v3(p.x*60,p.y*9,p.z*50))*.5f;F gr=fbm(mu(p,22.f),4);V c=mu(v3(.50f,.315f,.165f),lum*(.72f+.35f*fb+.35f*(gr-.4f))*(1-.45f*ed));
 V c2=mu(v3(.62f,.105f,.07f),.75f+.35f*fb);c=mixv(c,c2,ba*.92f);F eb=ss(.012f,0,fabsf(fabsf(p.z)-.110f));c=mu(c,1-.4f*eb);*rough=.55f;return c;}
void shadowmap(F*sm,int n,const F*g,int nb,const F*b,int nh,const F*H){KL_=vv(g);KA=vv(g+3);KB=vv(g+6);for(int i=0;i<n*n;i++)sm[i]=-1e9;F k=n/3.2f*.5f*2*.5f;k=n/(2*3.2f);
 for(int q=0;q<nb;q++){const F*e=b+8*q;V c=vv(e);F r=e[3];F x=(dt(c,KA)/3.2f*.5f+.5f)*n,y=(dt(c,KB)/3.2f*.5f+.5f)*n,z=dt(c,KL_),R=r*k;for(int j=mx(0,y-R);j<=mn(n-1,y+R);j++)for(int i=mx(0,x-R);i<=mn(n-1,x+R);i++){F dx=(i+.5f-x)/k,dy=(j+.5f-y)/k,d=r*r-dx*dx-dy*dy;if(d<0)continue;F Z=z+sqrtf(d);if(Z>sm[j*n+i])sm[j*n+i]=Z;}}
 for(int q=0;q<nh;q++)for(int j=0;j<n;j++)for(int i=0;i<n;i++){F x=((i+.5f)/n-.5f)*2*3.2f,y=((j+.5f)/n-.5f)*2*3.2f;V o=ad(mu(KL_,30),ad(mu(KA,x),mu(KB,y)));F T=1e9;V N,l;int in;if(hemi(o,mu(KL_,-1),H+13*q,&T,&N,&in,&l)){F Z=30-T;if(Z>sm[j*n+i])sm[j*n+i]=Z;}}}
static V shl(V p,V n,V d,V al,F ro,F f0,F ao,F bias,const F*g){F nk=mx(0,dt(n,KL_));F sh=nk>0?shq(ad(p,mu(n,.012f)),bias):0;V rimd=vv(g+9),fil=vv(g+12);F nr=mx(0,dt(n,rimd)),nf=.5f+.5f*dt(n,fil);
 V li=ad(ad(mu(v3(2.5f,2.15f,1.75f),nk*sh),mu(v3(.55f,.75f,1.25f),nr*ao)),mu(v3(.20f,.19f,.26f),nf*ao));li=ad(li,mu(vv(g+15),ao));V c=mm(al,li);V h=nm(sb(KL_,d));F s=ggx(mx(0,dt(n,h)),ro)*nk*sh*.25f;V h2=nm(sb(rimd,d));F s2=ggx(mx(0,dt(n,h2)),ro)*nr*.25f*ao;F fr=f0+(1-f0)*powf(1-mx(0,-dt(n,d)),5)*(1-ro);return ad(c,ad(mu(v3(2.5f,2.15f,1.75f),s*f0),mu(v3(.55f,.75f,1.25f),(s2*f0+fr*.10f*ao))));}
void shell(F*out,F*al,F*zb,int w,int h,F f,const F*cam,const F*g,F*sm,int smn,int nb,const F*b,int nh,const F*H,int ex){V a=vv(cam+3),bb=vv(cam+6),fw=vv(cam+9);V o=vv(cam);SM=sm;SMN=smn;KL_=vv(g);KA=vv(g+3);KB=vv(g+6);
 /* raster beads into id buffer at ex*ex supersample */
 int W=w*ex,HH=h*ex;F fs=f*ex;int*id=malloc(sizeof(int)*W*HH);F*z=malloc(sizeof(F)*W*HH);for(int i=0;i<W*HH;i++){id[i]=-1;z[i]=1e9;}
 for(int q=0;q<nb;q++){const F*e=b+8*q;V c=sb(vv(e),o);F r=e[3];F cz=dt(c,fw);if(cz<r*1.2f)continue;F x=dt(c,a)/cz*fs+W*.5f,y=dt(c,bb)/cz*fs+HH*.5f,R=r/cz*fs*1.25f+2;int x0=mx(0,x-R),x1=mn(W-1,x+R),y0=mx(0,y-R),y1=mn(HH-1,y+R);F cc=dt(c,c);for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){V d=nm(ad(fw,ad(mu(a,(i+.5f-W*.5f)/fs),mu(bb,(j+.5f-HH*.5f)/fs))));F B=dt(c,d);V pe=mad(c,d,-B);F D=r*r-dt(pe,pe);if(D<0)continue;F t=B-sqrtf(D);if(t<z[j*W+i]){z[j*W+i]=t;id[j*W+i]=q;}}}
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){V C=v3(0,0,0);F A=0,Z=1e9;for(int s=0;s<ex*ex;s++){int X=i*ex+s%ex,Y=j*ex+s/ex;V d=nm(ad(fw,ad(mu(a,(X+.5f-W*.5f)/fs),mu(bb,(Y+.5f-HH*.5f)/fs))));F t=z[Y*W+X];int q=id[Y*W+X];int hh=-1,in=0;V N,l;for(int k=0;k<nh;k++){V n_,l_;int i_;if(hemi(o,d,H+13*k,&t,&n_,&i_,&l_)){hh=k;N=n_;in=i_;l=l_;}}
   if(hh<0&&q<0)continue;A+=1;Z=mn(Z,t);V p=mad(o,d,t),c;
   if(hh>=0){F ro=.5f;if(in==3){F r=sqrtf(dt(l,l));V m=mu(l,30.f);F g1=n3(m),g2=n3(mu(l,61.f));V n=nm(ad(N,mu(v3(n3(ad(m,v3(9,0,0)))-.5f,g1-.5f,n3(ad(m,v3(0,9,0)))-.5f),1.5f)));c=shl(p,n,d,mu(v3(.085f,.078f,.075f),.3f+1.4f*g1*g2*1.6f),.5f,.05f,.35f+.4f*g1,.05f,g);(void)r;}
    else{V al_=in==1?mu(v3(.40f,.27f,.16f),.8f+.3f*n3(mu(l,20.f))):in==2?mu(v3(.62f,.45f,.27f),.55f+.6f*n3(v3(dt(l,l)*90,l.x*3,l.y*3))):paper(l,N,H+13*hh,&ro);V m=mu(l,38.f);V n=nm(ad(N,mu(v3(n3(m)-.5f,n3(ad(m,v3(5,5,0)))-.5f,n3(ad(m,v3(0,5,9)))-.5f),.16f)));c=shl(p,n,d,al_,.42f,.05f,in==1?.45f:1,.02f,g);}}
   else{const F*e=b+8*q;V n=mu(sb(p,vv(e)),1/e[3]);V u=mu(n,3.1f);u=ad(u,v3(q*1.7f,q*.9f,q*.3f));F g1=n3(u),g2=n3(mu(u,3.1f)),g3=n3(mu(u,8.f));V n2=nm(ad(n,mu(v3(n3(mu(u,2.6f))-.5f,g2-.5f,n3(ad(mu(u,2.6f),v3(7,7,7)))-.5f),.42f)));n2=nm(ad(n2,mu(v3(g3-.5f,n3(ad(mu(u,8.f),v3(3,3,3)))-.5f,0),.25f)));
    F ao=e[7];F em=b[8*q+7]<0;V al_=mu(vv(e+4),.65f+.35f*g1+.35f*(g3-.3f));if(em){c=vv(e+4);}else c=shl(p,n2,d,al_,.45f,.05f,ao,.02f,g);}
   C=ad(C,c);}
  int k=j*w+i;F iv=1.f/(ex*ex);out[3*k]=C.x*iv;out[3*k+1]=C.y*iv;out[3*k+2]=C.z*iv;al[k]=A*iv;zb[k]=Z;}
 free(id);free(z);}
