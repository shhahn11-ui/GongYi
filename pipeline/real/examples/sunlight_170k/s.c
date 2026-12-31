#include "v.h"
typedef double D;
// ===== sun (unit radius). g: P(3 double) in separate array, basis r,dn,fw
static F TM;
static inline F fr2(F x,F y,int s){F fx=floorf(x),fy=floorf(y);int i=fx,j=fy;x-=fx;y-=fy;x=x*x*(3-2*x);y=y*y*(3-2*y);return mix(mix(h3(i,j,s),h3(i+1,j,s),x),mix(h3(i,j+1,s),h3(i+1,j+1,s),x),y);}
static F fb2(F x,F y,int s,int o){F a=.5f,r=0,w=0;for(int i=0;i<o;i++){r+=a*fr2(x,y,s+i);w+=a;a*=.52f;F q=x*1.62f-y*1.18f;y=x*1.18f+y*1.62f;x=q;}return r/w;}
static F fb3(V p,int o){F a=.5f,r=0,w=0;for(int i=0;i<o;i++){r+=a*n3(p);w+=a;a*=.5f;p=v3(p.x*1.6f+p.y*1.2f+3.1f,p.y*1.6f-p.x*1.2f+1.7f,p.z*2.03f+5.3f);}return r/w;}
static F fb3l(V p,F fp,int o){F a=.5f,r=0,w=0;for(int i=0;i<o;i++){F k=ss(.7f,.2f,fp);r+=a*(k>0?mix(.5f,n3(p),k):.5f);w+=a;a*=.55f;fp*=2;p=v3(p.x*1.6f+p.y*1.2f+3.1f,p.y*1.6f-p.x*1.2f+1.7f,p.z*2.03f+5.3f);}return r/w;}
// smooth cells: soft distance to cell walls, id random
static F cel(F x,F y,int s,F tw,F*id,F*f1){F fx=floorf(x),fy=floorf(y);int i=fx,j=fy;x-=fx;y-=fy;F px[25],py[25],D2[25];int c=0,bk=0;F best=9;int i0=x>.5f?-1:-2,j0=y>.5f?-1:-2;
 for(int m=j0;m<j0+4;m++)for(int n=i0;n<i0+4;n++,c++){uint32_t q=hh((uint32_t)(i+n)*73856093u^(uint32_t)(j+m)*19349663u^(uint32_t)s*83492791u);F u=(q&1023)*(1/1024.f),v=((q>>10)&1023)*(1/1024.f),z=((q>>20)&1023)*(1/1024.f);
  px[c]=n+.5f+.36f*sinf(6.283f*u+tw*(.6f+v))-x;py[c]=m+.5f+.36f*cosf(6.283f*v+tw*(.6f+u))-y;D2[c]=px[c]*px[c]+py[c]*py[c]-.16f*z;if(D2[c]<best){best=D2[c];bk=c;*id=z;}}
 F S=0;for(int k=0;k<16;k++)if(k!=bk){F dx=px[k]-px[bk],dy=py[k]-py[bk];F e=(D2[k]-best)/(2*sqrtf(dx*dx+dy*dy+1e-5f));if(e<.7f)S+=expf(-e*15);}
 *f1=px[bk]*px[bk]+py[bk]*py[bk];return mx(-logf(S+1e-4f)/15,0);}
#define GS 650.f
static F gran(F x,F y,F fp,F*id,F*lane){F X=x*GS,Y=y*GS;F wx=fr2(X*1.3f+5,Y*1.3f+TM*.12f,31)-.5f,wy=fr2(X*1.3f+TM*.1f,Y*1.3f+9,33)-.5f;F wx2=fr2(X*3.9f,Y*3.9f+TM*.3f,35)-.5f,wy2=fr2(X*3.9f+3,Y*3.9f,37)-.5f;F wx3=0,wy3=0;if(fp*GS<.06f){wx3=fr2(X*11,Y*11+TM*.5f,38)-.5f;wy3=fr2(X*11+4,Y*11,39)-.5f;}F f1;
 F e=cel(X+wx*.62f+wx2*.17f+wx3*.05f,Y+wy*.62f+wy2*.17f+wy3*.05f,3,TM*.12f,id,&f1);F h=ss(.0f,.23f,e)*.80f+.20f*ss(.08f,.50f,e);*lane=e;return h;}
static int NS;static const F*SP; // spots: x y z r
static V pal(F t){t=mx(t,0);static const F k[7][4]={{0,.010f,.0015f,.0004f},{.18f,.10f,.012f,.002f},{.38f,.55f,.085f,.008f},{.56f,1.25f,.33f,.035f},{.74f,2.1f,.86f,.16f},{.92f,3.2f,1.9f,.62f},{1.25f,5.5f,4.4f,2.6f}};
 for(int i=1;i<7;i++)if(t<k[i][0]||i==6){F u=mn((t-k[i-1][0])/(k[i][0]-k[i-1][0]),1.4f);return v3(mix(k[i-1][1],k[i][1],u),mix(k[i-1][2],k[i][2],u),mix(k[i-1][3],k[i][3],u));}return v3(0,0,0);}
void setsp(const F*s,int n){SP=s;NS=n;}
static V surf(V n,F x,F y,F fp,F muu,F hh_,F lane,F id,int isg,F close){
 // large scale activity
 V w=v3(n.x*3+.3f*TM*.02f,n.y*3+4,n.z*3+7);F A=fb3l(w,fp*3,4);V q=v3(n.x*9,n.y*9,n.z*11);F wv=fb3l(ad(q,v3(3,1,8)),fp*9,3)-.5f;
 V q2=v3(n.x*26+wv*5,n.y*26-wv*4,n.z*26+wv*5);F net=fb3l(q2,fp*26,6);F rid=1-fabsf(2*fb3l(v3(q2.x*.62f+9,q2.y*.62f,q2.z*.62f),fp*16,5)-1);
 F fine=fb3l(v3(n.x*140+net*4,n.y*140,n.z*140+TM*.15f),fp*140,5);
 F lat=n.z;F band=expf(-(lat-.33f)*(lat-.33f)*22)+expf(-(lat+.33f)*(lat+.33f)*22);
 F ac=ss(.50f,.72f,A)*band;F t=.50f+(net-.5f)*.50f+(rid-.72f)*.26f+(fine-.5f)*.55f+ac*.36f;
 F fil=ss(.93f,1.0f,1-fabsf(2*fb3l(v3(n.x*2.3f+wv*.7f+2,n.y*2.3f,n.z*3.4f+wv*.7f),fp*3,5)-1)*2.3f);t-=fil*.26f*(1-ac)*(1-close);
 F um=0,pen=0,pl=0;for(int k=0;k<NS;k++){const F*s=SP+4*k;V dq=v3(n.x-s[0],n.y-s[1],n.z-s[2]);F r=sqrtf(dt(dq,dq))/s[3];if(r<9){pl=mx(pl,expf(-r*r*.055f)*(.6f+.8f*rid)*ss(1.6f,2.6f,r));if(r<3){F an=atan2f(dq.x,dq.z);F f=fr2(an*22+wv*3,r*2.2f-TM*.2f,51)*.6f+fr2(an*47,r*3-TM*.3f,53)*.4f;F j=r+(net-.5f)*1.1f+(f-.5f)*.35f;um=mx(um,ss(1.05f,.86f,j));F p=ss(2.15f,1.85f,j)*(1-ss(1.05f,.86f,j));pen=mx(pen,p*(.45f+.55f*(1-f)));}}}
 t+=pl*.30f;
 F gk=ss(.9f,.25f,fp*GS);if(gk>0&&isg){F g=.235f+.56f*hh_+(id-.5f)*.20f*hh_;F rim_=ss(.09f,.17f,lane)*ss(.34f,.20f,lane);g+=rim_*.09f*(.4f+1.2f*fr2(x*GS*4,y*GS*4,63));g+=.16f*ss(.10f,.0f,lane)*ss(.45f,.95f,fb2(x*GS*9,y*GS*9+TM*.15f,61,3))*ss(.3f,.1f,fp*GS*5);F fi=fb2(x*GS*4+hh_*2,y*GS*4+TM*.2f,71,5)-.5f;F fr_=1-fabsf(2*fb2(x*GS*7+hh_*3+fi*3,y*GS*7-TM*.2f,75,4)-1);g+=(fi*.34f+(fr_-.72f)*.17f)*ss(.5f,.1f,fp*GS*6)*(.35f+.65f*hh_);F tc=g+(net-.5f)*.12f;t=mix(t,mix(t+(hh_-.55f)*.42f,tc,close),gk);}
 t=mix(t,.045f+.05f*fine,um*.95f);t=mix(t,t*.52f+.05f,pen*.9f);
 F ld=.34f+.66f*powf(muu,.55f);t*=.62f+.38f*ld;V c=pal(t);c=mu(c,ld);return c;}
// out rgb, zb distance (1e6 = sky)
void sun(F*out,F*zb,int w,int h,F f,const D*P,const F*B,const F*prm){ // prm: time, close(relief), expo-corona, stars, relief amp
 TM=prm[0];F close=prm[1],cor=prm[2],am=prm[3];V a=v3(B[0],B[1],B[2]),b=v3(B[3],B[4],B[5]),fw=v3(B[6],B[7],B[8]);D pr=sqrt(P[0]*P[0]+P[1]*P[1]+P[2]*P[2]);D hc=pr-1;
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){F X=(i+.5f-w*.5f)/f,Y=(j+.5f-h*.5f)/f;V d=nm(ad(fw,ad(mu(a,X),mu(b,Y))));F*o=out+3*(j*w+i);D bb=P[0]*d.x+P[1]*d.y+P[2]*d.z;
  D dl=1.0/sqrt((D)d.x*d.x+(D)d.y*d.y+(D)d.z*d.z);bb*=dl;D top=close>0?am:0;D R2=1+top;D c=(hc-top)*(pr+R2);D ds=bb*bb-c;
  D perp=sqrt(fmax(pr*pr-bb*bb,0));
  if(ds>0&&(bb<0||hc<top)){D t=-bb-sqrt(ds);if(t<0)t=0;D x=P[0]+t*d.x*dl,y=P[1]+t*d.y*dl,z=P[2]+t*d.z*dl;F id=0,lane=0,H=0;F fp=t/f;int isg=fp*GS<.9f;V n;
   if(close>0&&isg){ // relief march through shell
     D r=sqrt(x*x+y*y+z*z);F cs=mx(-(F)((x*d.x+y*d.y+z*d.z)/r),.05f);int N=cs>.6f?14:26;F st=am/cs/N*1.0f;st=mn(st,.0009f);F pd=1;F prv=0;int hit=0;for(int k=0;k<N+6;k++){H=gran(x,z,fp,&id,&lane);D al=sqrt(x*x+y*y+z*z)-1;F dd=al-H*am;if(dd<0){F u=prv/(prv-dd+1e-12f);D t1=t+(u-1)*st;D lo=t-st,hi_=t;for(int b_=0;b_<4;b_++){D xx=P[0]+t1*d.x*dl,yy=P[1]+t1*d.y*dl,zz=P[2]+t1*d.z*dl;H=gran(xx,zz,fp,&id,&lane);if(sqrt(xx*xx+yy*yy+zz*zz)-1-H*am<0)hi_=t1;else lo=t1;t1=.5*(lo+hi_);}t=t1;x=P[0]+t*d.x*dl;y=P[1]+t*d.y*dl;z=P[2]+t*d.z*dl;H=gran(x,z,fp,&id,&lane);hit=1;break;}prv=dd;pd=mx(1,1);t+=st;x+=st*d.x;y+=st*d.y;z+=st*d.z;}
   }else if(isg)H=gran(x,z,fp,&id,&lane);
   n=nm(v3(x,y,z));F mm_=cl(-dt(n,d),0,1);F fpe=fp/mx(sqrtf(mm_),.12f);V s=surf(n,x,z,fpe,mm_,H,lane,id,isg,close);
   F rim=powf(1-mm_,6);s=ad(s,mu(v3(1.0f,.26f,.05f),rim*.55f*cor));o[0]=s.x;o[1]=s.y;o[2]=s.z;zb[j*w+i]=t;}
  else{F e=perp-1;if(bb>0)e=mx(e,.0f)+0;zb[j*w+i]=1e6;V pp=v3(P[0]-bb*d.x*dl,P[1]-bb*d.y*dl,P[2]-bb*d.z*dl);V u=nm(pp);F st=0;if(bb<0||hc<.6){F q=fb3(v3(u.x*7,u.y*7,u.z*7+TM*.05f),4);F q2=fb3(v3(u.x*2.2f+4,u.y*2.2f,u.z*2.2f),3);
     F sp=fb3l(v3(u.x*160,u.y*160,u.z*160+e*300),.5f*(1/f)*pr*160*.5f,3);F ch=expf(-e/(.0045f+.006f*q+.006f*(sp-.4f)));F co=expf(-e/(.05f+.12f*q*q2*2))*.32f*(.4f+1.2f*q)+.075f*powf(1+e,-3.2f)*(.35f+1.8f*ss(.35f,.75f,q2)*(.5f+q));
     o[0]=(ch*1.5f+co*1.0f)*cor;o[1]=(ch*.42f+co*.46f)*cor;o[2]=(ch*.06f+co*.17f)*cor;}else o[0]=o[1]=o[2]=0;
   (void)st;}
 }}
// ===== additive sprites and lines
void splat(F*im,int w,int h,int n,const F*p){for(int q=0;q<n;q++,p+=6){F x=p[0],y=p[1],r=p[2];if(r<1.7f){F s=mx(r,.75f)*.62f;F k=1/(2*s*s),nr=k/PI;int R=ceilf(s*3.2f);int x0=mx(0,floorf(x)-R),x1=mn(w-1,floorf(x)+R),y0=mx(0,floorf(y)-R),y1=mn(h-1,floorf(y)+R);
   for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){F dx=i+.5f-x,dy=j+.5f-y;F g=expf(-(dx*dx+dy*dy)*k)*nr;F*o=im+3*(j*w+i);o[0]+=p[3]*g;o[1]+=p[4]*g;o[2]+=p[5]*g;}}
  else{F nr=1/(PI*r*r);int R=ceilf(r+1);int x0=mx(0,floorf(x)-R),x1=mn(w-1,floorf(x)+R),y0=mx(0,floorf(y)-R),y1=mn(h-1,floorf(y)+R);F ed=mx(1.f,r*.22f);for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){F dx=i+.5f-x,dy=j+.5f-y,d=sqrtf(dx*dx+dy*dy);F g=ss(r+ed*.5f,r-ed*.5f,d)*nr;if(g<=0)continue;F*o=im+3*(j*w+i);o[0]+=p[3]*g;o[1]+=p[4]*g;o[2]+=p[5]*g;}}}}
// segments: x0 y0 r0 x1 y1 r1 rgb(per px length, line brightness)
void segs(F*im,int w,int h,int n,const F*p){for(int q=0;q<n;q++,p+=9){F ax=p[0],ay=p[1],bx=p[3],by=p[4],r=mx(p[2],p[5]);F dx=bx-ax,dy=by-ay,L2=dx*dx+dy*dy+1e-6f;F e=r*3+2;int x0=mx(0,floorf(mn(ax,bx)-e)),x1=mn(w-1,ceilf(mx(ax,bx)+e)),y0=mx(0,floorf(mn(ay,by)-e)),y1=mn(h-1,ceilf(mx(ay,by)+e));
  for(int j=y0;j<=y1;j++){ // row span
    F ya=j+.5f;int a=x0,b=x1;if(fabsf(dy)>1e-3f){F u0=(ya-e-ay)/dy,u1=(ya+e-ay)/dy;if(u0>u1){F t=u0;u0=u1;u1=t;}u0=cl(u0,0,1);u1=cl(u1,0,1);F xa=ax+dx*u0,xb=ax+dx*u1;a=mx(x0,floorf(mn(xa,xb)-e));b=mn(x1,ceilf(mx(xa,xb)+e));}
    for(int i=a;i<=b;i++){F px=i+.5f-ax,py=ya-ay;F u=cl((px*dx+py*dy)/L2,0,1);F ex=px-dx*u,ey=py-dy*u;F rr=mix(p[2],p[5],u);F s2=rr*rr*.5f;F g=expf(-(ex*ex+ey*ey)/(s2*1.f+.12f));if(g<.004f)continue;F*o=im+3*(j*w+i);o[0]+=p[6]*g;o[1]+=p[7]*g;o[2]+=p[8]*g;}}}}
// ===== glowing plasma balls, sorted far->near. b: x y r(px) blur(px) rgb(body) glow alpha seed ; lights in screen space: lx ly lz(px) rgb
void balls(F*im,int w,int h,int n,const F*p,const F*L,F tm){for(int q=0;q<n;q++,p+=10){F x=p[0],y=p[1],r=p[2],bl=mx(p[3],.8f);F R=r+bl;int x0=mx(0,floorf(x-R)),x1=mn(w-1,ceilf(x+R)),y0=mx(0,floorf(y-R)),y1=mn(h-1,ceilf(y+R));F al=p[8]*mn(1,(r*r)/( (r+bl*.5f)*(r+bl*.5f))*1.6f);V l=v3(L[0]-x,L[1]-y,L[2]-p[9]);F ld=sqrtf(dt(l,l));l=mu(l,1/(ld+1e-3f));F at=1/(1+ld*ld/(L[6]*L[6]));
  int tex=r>26;for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){F dx=(i+.5f-x),dy=(j+.5f-y),d=sqrtf(dx*dx+dy*dy);F a=ss(r+bl,r-bl,d)*al;if(a<=.002f)continue;F u=mn(d/r,1);F nz=sqrtf(mx(1-u*u,0));V N=v3(dx/r,dy/r,-nz);F fr=powf(1-nz,2.6f);F tx=1;if(tex){V s=v3(N.x*2.6f+q*7.1f,N.y*2.6f+tm*.5f,N.z*2.6f);F e=fb3(s,4);F rg=1-fabsf(2*fb3(v3(s.x*1.3f+e*2,s.y*1.3f,s.z*1.3f+tm*.4f),4)-1);tx=.45f+1.25f*rg*rg*rg+.5f*(e-.5f);}
   F di=mx(dt(N,l),0)*at;F sp=powf(mx(dt(refl(v3(0,0,1),N),l),0),38)*at;F k=(.10f+.95f*fr+.32f*nz*nz)*tx*p[7];F*o=im+3*(j*w+i);for(int c=0;c<3;c++){F bc=p[4+c];F v=bc*k+bc*di*L[3+c]*1.1f+sp*L[3+c]*.6f+fr*bc*.25f;o[c]=o[c]*(1-a)+v*a;}}}}
// ===== volumetric plasma. out w*h*3 + transmittance. prm: P(3) basis(9) time col hot(3) col dark(3) scale dens steps stepsize glowdir z
void vol(F*out,int w,int h,F f,const F*g){V o=v3(g[0],g[1],g[2]),a=v3(g[3],g[4],g[5]),b=v3(g[6],g[7],g[8]),fw=v3(g[9],g[10],g[11]);F tm=g[12];V hot=v3(g[13],g[14],g[15]),dk=v3(g[16],g[17],g[18]);F den=g[19],st0=g[20];int N=g[21];F thr=g[22],core=g[23],hole=g[24];
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){V d=nm(ad(fw,ad(mu(a,(i+.5f-w*.5f)/f),mu(b,(j+.5f-h*.5f)/f))));F T=1;V C=v3(0,0,0);F jt=fr2(i*.9f,j*.9f,(int)3)*.6f+h3(i,j,9)*.4f;F st=st0,t=st*(.2f+jt);F c0=dt(d,fw);
  for(int k=0;k<N&&T>.02f;k++){V p=mad(o,d,t);F e=fb3(v3(p.x*.7f+11,p.y*.7f,p.z*.7f+tm*.05f),2);V q=v3(p.x+e*1.9f,p.y+tm*.10f,p.z-e*1.5f);F r=fb3(q,t<st0*9?5:4);F dn=ss(thr,thr+.26f,r);if(hole>0)dn*=ss(hole*.5f,hole*1.6f,t*sqrtf(mx(1-c0*c0,0))+.0f+t*.12f);
   F al=1-expf(-dn*den*st);F r2=fb3(ad(q,mu(fw,.45f)),3);F lit=cl(.42f+(r-r2)*g[25],0.f,1.5f);V c=mixv(dk,hot,lit*(.35f+.65f*ss(st0*2,st0*20,t)));C=ad(C,mu(c,al*T));C=ad(C,mu(hot,(1-dn)*st*.018f*T));T*=1-al;t+=st;st*=1.07f;}
  V bg=mu(hot,1.1f+core*powf(mx(c0,0),40)*2.5f);C=ad(C,mu(bg,T));F*u=out+4*(j*w+i);u[0]=C.x;u[1]=C.y;u[2]=C.z;u[3]=T;}}
// ===== planet limb seen from space, screen space. prm: cx cy Rp atm(px) sunx suny lit time
void limb(F*out,F*A,int w,int h,const F*g){F cx=g[0],cy=g[1],Rp=g[2],at=g[3],sx=g[4],sy=g[5],k=g[6],tm=g[7];F san=atan2f(sx-cx,cy-sy);
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){F dx=i+.5f-cx,dy=j+.5f-cy;F r=sqrtf(dx*dx+dy*dy);F e=(r-Rp)/at;F an=atan2f(dx,-dy)-san;F al=an*Rp;F near=expf(-(al*al)/(w*w*.16f)),wide=expf(-(al*al)/(w*w*1.1f));F*o=out+3*(j*w+i);F cv=ss(.6f/at*4,-.6f/at*4,e);
  F x=mx(e,0);F bl=expf(-x*1.25f)*(1-.35f*expf(-x*9)),wh=expf(-x*6.f),rd=expf(-x*15.f);V c=mu(v3(.045f,.20f,.62f),bl*(.25f+wide*1.0f+near*.9f));c=ad(c,mu(v3(.75f,.80f,.85f),wh*(.10f+.35f*wide+near*1.6f)));c=ad(c,mu(v3(1.5f,.50f,.10f),rd*(.18f+.6f*wide+near*2.2f)));
  if(e<0){F s=-e*at/Rp;F mu_=sqrtf(mx(1-(r/Rp)*(r/Rp),0));F X=dx/Rp*30,Yy=-(mu_)*30;F q=fb2(X*1.0f+tm*.02f,Yy*1.0f+3,81,6);F q3=fb2(X*3.1f+q*3,Yy*3.1f,87,5);F cd=ss(.46f,.72f,q*.62f+q3*.42f);F day=expf(-mu_*6.5f);V sea=mu(v3(.012f,.045f,.10f),.35f+day*1.4f);V cc=mixv(v3(.10f,.14f,.24f),v3(1.25f,.62f,.36f),day*(.45f+.55f*wide));V b=mixv(sea,mu(cc,.10f+.95f*day),cd*.85f);F gl=expf(-(dx-(sx-cx)*.9f)*(dx-(sx-cx)*.9f)/(w*w*.02f))*day;b=ad(b,mu(v3(1.4f,.72f,.28f),gl*(.35f+.5f*q3)*(1-cd*.6f)));F hz=expf(e*.55f);b=ad(mu(b,1-.6f*hz),mu(v3(.35f,.36f,.45f),hz*(.25f+.7f*wide)));c=mixv(c,b,cv);}
  o[0]=c.x*k;o[1]=c.y*k;o[2]=c.z*k;A[j*w+i]=mx(cv,cl(wh*.6f+bl*.1f,0,1));}}
// ===== sea stacks, orthographic, px units, z up from waterline yb. col: x y r h lean ; out rgba
static int NCc;static const F*CO_;
static F rdg(V p,int o){F a=.5f,r=0,w=0;for(int i=0;i<o;i++){F n=1-fabsf(2*n3(p)-1);r+=a*n*n;w+=a;a*=.5f;p=v3(p.x*1.6f+p.y*1.2f+3,p.y*1.6f-p.x*1.2f+1,p.z*2.03f+5);}return r/w;}
static F rsd(V p){F d=2000;for(int k=0;k<NCc;k++){const F*c=CO_+5*k;F u=cl(p.z/c[3],0,1);F R=c[2]*(1-.62f*powf(u,.8f));F dx=p.x-c[0]-c[4]*p.z,dy=p.y-c[1];F q=sqrtf(dx*dx+dy*dy*1.1f)-R;q=mx(q,(p.z-c[3])*.9f);if(!k){d=q;continue;}F e=cl(.5f+.5f*(d-q)/14,0,1);d=mix(d,q,e)-14*e*(1-e);}
 if(d<60){V w=v3(p.x*.012f,p.y*.012f,p.z*.012f);F a=fb3(w,4)-.5f;d-=a*62;V s=v3(p.x*.030f+a*2,p.y*.030f,p.z*.013f);d-=(rdg(s,5)-.42f)*30;V t=v3(p.x*.016f,p.y*.016f,p.z*.075f+a*3);d-=(n3(t)-.5f)*13;d-=(rdg(v3(p.x*.11f,p.y*.11f,p.z*.07f),4)-.4f)*7;}return d*.55f;}
void rockr(F*out,int w,int h,F sc,F yb,int n,const F*c,const F*sd){NCc=n;CO_=c;V S=nm(v3(sd[0],sd[1],sd[2]));for(int j=0;j<h;j++)for(int i=0;i<w;i++){F*o=out+4*(j*w+i);V p=v3((i+.5f)/sc,-260,yb-(j+.5f)/sc);if(p.z<-4)continue;F t=0;int hit=0;for(int k=0;k<260&&t<560;k++){V q=mad(p,v3(0,1,0),t);F d=rsd(q);if(d<.35f){hit=1;break;}t+=mx(d,.4f);}if(!hit)continue;V q=mad(p,v3(0,1,0),t);F e=.8f;V N=nm(v3(rsd(v3(q.x+e,q.y,q.z))-rsd(v3(q.x-e,q.y,q.z)),rsd(v3(q.x,q.y+e,q.z))-rsd(v3(q.x,q.y-e,q.z)),rsd(v3(q.x,q.y,q.z+e))-rsd(v3(q.x,q.y,q.z-e))));
 V L=nm(v3(sd[3]-q.x,sd[4],sd[5]-q.z));F nl=mx(dt(N,L),0);F sh=1;if(nl>0){F s=3;for(int k=0;k<40&&s<220;k++){F d=rsd(mad(q,L,s));sh=mn(sh,cl(d/s*7+.2f,0,1));if(sh<.02f)break;s+=mx(d,2.5f);}}F ao=cl(.35f+rsd(mad(q,N,9))/6,.15f,1)*cl(.4f+rsd(mad(q,N,26))/18,.25f,1);F up=.5f+.5f*N.z;F al=.7f+.6f*n3(v3(q.x*.05f,q.y*.05f,q.z*.12f));F wet=ss(26,4,q.z);
 V C=mm(v3(.075f,.045f,.060f),v3(ao*(.45f+.8f*up),ao*(.45f+.8f*up),ao*(.45f+.95f*up)));C=ad(C,mu(v3(2.1f,.80f,.27f),nl*sh*1.15f));C=ad(C,mu(v3(.16f,.075f,.045f),ao*mx(N.x*S.x,0)));C=mu(C,al*(1-.5f*wet));o[0]=C.x;o[1]=C.y;o[2]=C.z;o[3]=1;}}
