#include "v.h"
#include <stdio.h>
// rainbow world. metres, z up, +y = azimuth of the antisolar point. drops: mm, hero drop radius 1 at the origin.
static F TM,FW,BOWK,LODF;static V SUN,AS,CO;static float*BOW;static int BN;
static F*HM;static u8*MK;static float*ENV;static int EW,EH;
#define HN 4096
#define HC 4.f
#define HX0 (-8192.f)
#define HY0 (-3000.f)
void setbow(F*b,int n){BOW=b;BN=n;}void setmap(F*h,u8*m){HM=h;MK=m;}void setenv_(F*e,int w,int h){ENV=e;EW=w;EH=h;}
void setsun(F el){SUN=v3(0,-cosf(el),sinf(el));AS=mu(SUN,-1);}
static inline F n2(F x,F y,int s){F fx=floorf(x),fy=floorf(y);int i=fx,j=fy;x-=fx;y-=fy;x=x*x*x*(x*(x*6-15)+10);y=y*y*y*(y*(y*6-15)+10);return mix(mix(h3(i,j,s),h3(i+1,j,s),x),mix(h3(i,j+1,s),h3(i+1,j+1,s),x),y);}
static F fb(F x,F y,int s,int o){F a=.5f,r=0,w=0;for(int i=0;i<o;i++){r+=a*n2(x,y,s+i);w+=a;a*=.5f;F q=x*1.62f-y*1.18f;y=x*1.18f+y*1.62f;x=q;}return r/w;}
static inline F knoll(F x,F y){F r=(x*x*.35f+y*y)/(95.f*95.f);return 46.f*expf(-r)+.22f*sinf(x*.31f+1)*sinf(y*.27f)*expf(-r*3);}
static inline F rivx(F y){return -120+330*sinf(y/640+.35f)*ss(100,1500,y)+130*sinf(y/247)*ss(150,900,y)+y*.05f;}
static F H0(F x,F y){F rx=rivx(y),dr=fabsf(x-rx);F v=ss(420,2600,dr+.10f*mx(0,y-4500)+.9f*mx(0,-y-300));F q=fb(x/1500+3,y/1500+7,11,6);F rd=1-fabsf(2*fb(x/2300+9,y/2300+1,31,6)-1);rd*=rd;F h=v*(40+210*q+330*rd*v);h+=ss(6500,12500,y)*(120+620*rd);
 h+=9*fb(x/300,y/300,51,3)*ss(80,400,dr);h+=knoll(x,y);F w=26+10*sinf(y/190);h-=5.f*ss(w+22,w-6,dr);return h;}
void bake(F*h,u8*m){for(int j=0;j<HN;j++)for(int i=0;i<HN;i++){F x=HX0+i*HC,y=HY0+j*HC;h[j*HN+i]=H0(x,y);}
 for(int j=0;j<HN;j++)for(int i=0;i<HN;i++){F x=HX0+i*HC,y=HY0+j*HC,z=h[j*HN+i];F n=fb(x/260,y/260,71,5);F f=ss(26,60,z-46*expf(-(x*x*.35f+y*y)/(120.f*120.f))+70*(n-.5f));F dr=fabsf(x-rivx(y));f=mx(f,ss(.60f,.66f,n)*ss(60,90,dr));f=mx(f,ss(24,10,fabsf(dr-58))*ss(.45f,.55f,fb(x/70,y/70,91,3)));F r=hypotf(x*.6f,y);f*=ss(95,150,r);if(dr<44)f=0;m[j*HN+i]=(u8)(255*cl(f,0,1));}}
static inline F smp(F x,F y,F*fr){F u=(x-HX0)/HC,v=(y-HY0)/HC;u=cl(u,1,HN-3);v=cl(v,1,HN-3);int i=u,j=v;u-=i;v-=j;const F*h=HM+j*HN+i;if(fr){const u8*m=MK+j*HN+i;*fr=mix(mix(m[0],m[1],u),mix(m[HN],m[HN+1],u),v)*(1/255.f);}return mix(mix(h[0],h[1],u),mix(h[HN],h[HN+1],u),v);}
static inline F gh(F x,F y,F*fr){F r=x*x+y*y;if(r<220*220.f){smp(x,y,fr);return H0(x,y);}return smp(x,y,fr);}
// trees: domes on a jittered grid. returns extra height, id, crown shading
static F tree(F x,F y,F fr,F fp,F*id,F*rr){F b=0;*id=0;*rr=1;const F C=9.5f;F w=ss(C*.75f,C*.25f,fp);F mean=fr*8.5f;if(w<=0){*id=n2(x/40,y/40,5);*rr=.5f;return mean;}
 F u=x/C,v=y/C;int i0=(int)floorf(u-.5f),j0=(int)floorf(v-.5f);for(int j=j0;j<j0+2;j++)for(int i=i0;i<i0+2;i++){F q=h3(i,j,61);if(q>fr*1.15f)continue;F a=h3(i,j,62),e=h3(i,j,63);F X=(i+.5f+.5f*(a-.5f))*C,Y=(j+.5f+.5f*(e-.5f))*C;F R=C*(.42f+.26f*h3(i,j,64));F d2=((x-X)*(x-X)+(y-Y)*(y-Y))/(R*R);if(d2>1)continue;F h=(6.5f+6.f*h3(i,j,65))*(.12f+.88f*powf(1-d2,.42f));if(h>b){b=h;*id=h3(i,j,66);*rr=d2;}}
 if(b>0&&fp<2.2f){F k=ss(2.2f,.5f,fp);b+=k*(2.4f*(n2(x*.75f,y*.75f,7)-.5f)+1.5f*(n2(x*1.9f,y*1.9f,8)-.5f));if(fp<.4f)b+=.7f*(n2(x*5,y*5,9)-.5f);}
 return mix(mean,b,w);}
// houses in hamlets
static F house(F x,F y,F fp,int*hid,F*u_,F*v_){*hid=0;F vm=n2(x/420+5,y/420+3,95);if(vm<.70f||fabsf(x-rivx(y))<75)return 0;const F C=27;F a=.5f;F X=x*.8776f+y*.4794f,Y=-x*.4794f+y*.8776f;(void)a;int i=(int)floorf(X/C),j=(int)floorf(Y/C);F q=h3(i,j,96);if(q>.40f)return 0;F u=X-(i+.5f)*C-3*(h3(i,j,97)-.5f),v=Y-(j+.5f)*C-3*(h3(i,j,98)-.5f);F lx=5.5f+2.5f*h3(i,j,99),ly=3.6f+1.2f*h3(i,j,100);if(q<.27f){F s=u;u=v;v=s;}if(fabsf(u)>lx||fabsf(v)>ly)return 0;*hid=1+(int)(h3(i,j,101)*1000);*u_=u/lx;*v_=v/ly;return 3.2f+2.6f*(1-fabsf(v)/ly);}
static F cloudtex(F x,F y,F lod){int o=lod>2.f?3:lod>.6f?4:6;F wx=fb(x*.5f+4,y*.5f,201,3)-.5f,wy=fb(x*.5f,y*.5f+9,211,3)-.5f;return fb(x+2.2f*wx,y+2.2f*wy,221,o);}
static V sky(V o,V d){F z=mx(d.z,0);F q=(1750-o.z)/(z+.055f);F X=o.x+d.x*q+TM*9,Y=o.y+d.y*q;F c=cloudtex(X/2100+2,Y/2700+5,q/9000);F c2=cloudtex(X/2100+2,Y/2700+5-.16f,q/9000);F s=cl((c-c2)*3.2f+.5f,0,1);F th=ss(.30f,.68f,c);
 V dk=v3(.030f,.040f,.058f),lt=v3(.155f,.175f,.210f);V k=mixv(lt,dk,th);k=ad(k,mu(v3(.150f,.118f,.085f),s*s*(.35f+.65f*(1-th))));
 F sd=dt(d,SUN);F gl=ss(-.1f,1.f,sd);{V w=mixv(v3(.42f,.50f,.62f),v3(1.5f,1.12f,.72f),gl*gl);F br=ss(.62f,.40f,c);k=mixv(k,mixv(mu(k,1+3*gl),w,br),ss(-.15f,.55f,sd));}
 F az=atan2f(d.x,d.y);F st=n2(az*9,d.z*1.1f+3,240)*.6f+n2(az*26,d.z*1.5f,241)*.4f;V hz=mixv(v3(.125f,.150f,.180f),v3(.215f,.215f,.215f),st);hz=mixv(hz,v3(.70f,.55f,.38f),ss(0.f,1.f,sd));k=mixv(k,hz,expf(-z*z*30)*.85f);return k;}
static F fb3(V p,int o){F a=.5f,r=0,w=0;for(int i=0;i<o;i++){r+=a*n3(p);w+=a;a*=.48f;p=v3(p.y*2.03f+7.1f,p.z*2.03f+3.3f,p.x*2.03f+1.7f);}return r/w;}
static inline F dens(V p,int o){F u=(p.z-1450)/2300;if(u<0||u>1)return 0;F cv=n2(p.x/3600+7,p.y/3600+2,260)*.62f+n2(p.x/1500+3,p.y/1500+8,261)*.38f;F th=.80f-.62f*cv+.34f*u*u+.55f*ss(.10f,0,u);V q=v3((p.x+TM*14)/760,p.y/760,p.z/560);F s=fb3(q,o);return mx(0,s-th)*4.2f;}
static V sky(V o,V d);
static V skyv(V o,V d){V bg=sky(o,d);if(d.z<.012f)return bg;F t0=mx(0,(1450-o.z)/d.z),t1=(3750-o.z)/d.z;if(t0>30000)return bg;t1=mn(t1,t0+9000);F sd=dt(d,SUN);
 F az=atan2f(d.x,d.y);V deck=mixv(v3(.085f,.112f,.155f),v3(.19f,.225f,.275f),cloudtex(o.x/9000+d.x/(d.z+.25f)*.8f+3,d.y/(d.z+.25f)*.8f,2.5f));deck=mixv(deck,v3(1.3f,1.0f,.68f),ss(-.1f,1.f,sd)*.8f);V hz=mixv(v3(.150f,.178f,.210f),v3(.215f,.215f,.215f),n2(az*9,d.z*1.1f+3,240));hz=mixv(hz,v3(.70f,.55f,.38f),ss(0.f,1.f,sd));bg=mixv(deck,hz,expf(-d.z*d.z*34)*.85f);
 F T=1;V c=v3(0,0,0);const int N=30;F dtm=(t1-t0)/N;F j=h3((int)(d.x*91000),(int)(d.z*91000),(int)(TM*30));F t=t0+dtm*j;for(int i=0;i<N&&T>.03f;i++,t+=dtm){V p=mad(o,d,t);F q=dens(p,t<9000?5:4);if(q<=0)continue;F sh=dens(mad(p,SUN,190),3)+.7f*dens(mad(p,SUN,520),3);F li=expf(-sh*1.5f);F u=(p.z-1450)/2300;F a=1-expf(-q*dtm*.0042f);
   V k=ad(mu(v3(.62f,.50f,.37f),li*(.35f+.65f*ss(0,.25f,u))),mu(v3(.052f,.068f,.095f),.55f+1.3f*u));k=ad(k,mu(v3(1.6f,1.1f,.6f),mx(0,sd)*li));F f=1-expf(-t/14000);k=mixv(k,hz,f*.85f);c=ad(c,mu(k,T*a));T*=1-a;}
 return ad(c,mu(bg,T));}
static V hazec(V d);static F*SKB=0;static int SW,SH;static F SF;static V SA,SB_,SD;
static V skyb(V o,V d){if(!SKB)return skyv(o,d);F z=dt(d,SD);if(z<.05f)return skyv(o,d);F u=dt(d,SA)/z*SF+SW*.5f-.5f,v=dt(d,SB_)/z*SF+SH*.5f-.5f;u=cl(u,0,SW-1.01f);v=cl(v,0,SH-1.01f);int i=u,j=v;u-=i;v-=j;const F*p=SKB+3*(j*SW+i),*q=p+3*SW;V r;F*c=(F*)&r;for(int k=0;k<3;k++)c[k]=mix(mix(p[k],p[3+k],u),mix(q[k],q[3+k],u),v);return r;}
static void mksky(V o,V a,V b,V fw,int w,int h,F f){SKB=0;SW=w/2+6;SH=h/2+6;SF=f*.5f;SA=a;SB_=b;SD=fw;F*B=calloc(SW*SH*3,sizeof(F)),*C=calloc(SW*SH*3,sizeof(F));for(int j=0;j<SH;j++)for(int i=0;i<SW;i++){V d=nm(ad(fw,ad(mu(a,(i+.5f-SW*.5f)/SF),mu(b,(j+.5f-SH*.5f)/SF))));V q=d.z<-.03f?hazec(d):skyv(o,d);memcpy(B+3*(j*SW+i),&q,12);}
 static const F K[7]={.035f,.11f,.215f,.28f,.215f,.11f,.035f};for(int ps=0;ps<2;ps++){for(int j=0;j<SH;j++)for(int i=0;i<SW;i++)for(int c=0;c<3;c++){F v=0,w_=0;for(int k=-3;k<4;k++){int x=ps?i:i+k,y=ps?j+k:j;if(x<0||y<0||x>=SW||y>=SH)continue;F q=B[3*(y*SW+x)+c];if(q<=0)continue;v+=K[k+3]*q;w_+=K[k+3];}C[3*(j*SW+i)+c]=w_>0?v/w_:0;}F*t=B;B=C;C=t;}free(C);SKB=B;}
static V hazec(V d){V q=nm(v3(d.x,d.y,.03f));V c=mixv(v3(.165f,.182f,.200f),v3(.70f,.55f,.38f),ss(0.f,1.f,dt(q,SUN)));return c;}
static V bow(V o,V d,F T){F c=cl(dt(d,AS),-1,1);if(c<.45f)return v3(0,0,0);F a=acosf(c)*57.29578f;F u=a/70*(BN-1);int i=mn(u,BN-2);u-=i;const F*b=BOW+3*i;V r=v3(mix(b[0],b[3],u),mix(b[1],b[4],u),mix(b[2],b[5],u));
 F L=mn(T,d.z>.02f?mn(5000,(1700-o.z)/d.z):5000)-170;if(L<0)L=0;F k=1-expf(-L/620);F az=atan2f(d.x,d.y);F w=.80f+.35f*n2(az*5+1,d.z*4,250);return mu(r,k*BOWK*w);}
// ---- people
static V PP[2];static F PG[2];static int NP=0;
static inline F cap(V p,V a,V b,F r0,F r1){V pa=sb(p,a),ba=sb(b,a);F h=cl(dt(pa,ba)/dt(ba,ba),0,1);V q=mad(pa,ba,-h);return sqrtf(dt(q,q))-mix(r0,r1,h);}
static inline F smn(F a,F b,F k){F h=mx(k-fabsf(a-b),0)/k;return mn(a,b)-h*h*k*.25f;}
static F person(V p,int w,int*M){F b=1e9;
#define T_(e,m) {F q_=e;if(q_<b){b=q_;*M=m;}}
 V u=nm(v3(w?-.10f:.12f,-.62f,.80f)),ap=v3(w?-.03f:.03f,-.20f,1.74f);V c=mad(ap,u,-.66f);V q=sb(p,c);F up=dt(q,u);V a=nm(v3(1,0,-u.x/u.z)),e=v3(u.y*a.z-u.z*a.y,u.z*a.x-u.x*a.z,u.x*a.y-u.y*a.x);F th=atan2f(dt(q,e),dt(q,a));F cs=fabsf(cosf(4*th));F R=.66f-.020f*(1-cs)*ss(.66f,.3f,up);F l=sqrtf(dt(q,q));F sh=fabsf(l-R)-.004f;sh=mx(sh*.9f,(.245f-.045f*cs+.02f)-up);T_(sh,1)
 T_(cap(p,mad(ap,u,.05f),mad(ap,u,-.80f),.008f,.008f),2)
 F sw=.012f*sinf(TM*1.7f+w*2);
 V t=v3(p.x-sw*p.z,p.y*1.25f,p.z);F ct=cap(t,v3(0,0,1.24f),v3(0,0,.66f),.115f,.225f);ct=mx(ct+.012f*sinf(atan2f(t.x,t.y)*9)*ss(1.1f,.6f,p.z),.62f-p.z);T_(ct*.8f,3)
 T_(cap(p,v3(0,.01f,1.40f),v3(0,.0f,1.43f),.105f,.105f),4)T_(cap(p,v3(0,-.075f,1.36f),v3(0,-.13f,1.08f),.085f,.055f),4)
 for(int s=-1;s<2;s+=2){F fy=s*.05f;T_(cap(p,v3(s*.085f,0,.70f),v3(s*.09f,fy,.25f),.055f,.045f),5)T_(smn(cap(p,v3(s*.09f,fy,.30f),v3(s*.09f,fy,.06f),.068f,.06f),cap(p,v3(s*.09f,fy,.05f),v3(s*.10f,fy+.13f,.045f),.055f,.05f),.04f),6)}
 return b;}
static int pmarch(V o,V d,int w,F*T,int*M){V c=v3(PP[w].x,PP[w].y,PG[w]+.95f);V oc=sb(o,c);F b=dt(oc,d),q=dt(oc,oc)-1.15f*1.15f;F D=b*b-q;if(D<0)return 0;D=sqrtf(D);F t=mx(-b-D,0),e=-b+D;if(e<0)return 0;V po=v3(o.x-PP[w].x,o.y-PP[w].y,o.z-PG[w]);for(int i=0;i<110&&t<e;i++){F h=person(mad(po,d,t),w,M);if(h<.0006f+.0002f*t){*T=t;return 1;}t+=h*.9f;}return 0;}
static F pshadow(V p){F s=1;for(int w=0;w<NP;w++){V q=v3(p.x-PP[w].x,p.y-PP[w].y,p.z-PG[w]);F t=-q.y/SUN.y;if(t<-.3f||t>9)continue;t=mx(t,0);F x=q.x+SUN.x*t,z=q.z+SUN.z*t;F e=.012f+t*.010f;F a=hypotf(x/.60f,(z-1.38f)/.47f)-1;F d=a*.5f;F c=mx(fabsf(x)-mix(.22f,.12f,cl((z-.64f)/.6f,0,1)),mx(.62f-z,z-1.3f));F l=mx(fabsf(fabsf(x)-.09f)-.055f,z-.7f);d=mn(d,mn(c,l));s*=ss(-e,e,d);}return s;}
static const V LC={3.3f,2.45f,1.55f},AC={.34f,.42f,.54f};
static V pshade(V o,V d,int w,F t,int m){V po=v3(o.x-PP[w].x,o.y-PP[w].y,o.z-PG[w]);V p=mad(po,d,t);F h=.0015f;int k;F a=person(v3(p.x+h,p.y-h,p.z-h),w,&k),b=person(v3(p.x-h,p.y-h,p.z+h),w,&k),c=person(v3(p.x-h,p.y+h,p.z-h),w,&k),e=person(v3(p.x+h,p.y+h,p.z+h),w,&k);V n=nm(v3(a-b-c+e,-a-b+c+e,-a+b-c+e));
 V al=v3(.05f,.05f,.055f);F ro=.6f,f0=.04f;if(m==1){al=w?v3(.62f,.035f,.040f):v3(.54f,.250f,.006f);ro=.55f;V u=nm(v3(w?-.10f:.12f,-.62f,.80f)),ap=v3(w?-.03f:.03f,-.20f,1.74f);V c_=mad(ap,u,-.66f);V q=sb(p,c_);V A=nm(v3(1,0,-u.x/u.z)),E=v3(u.y*A.z-u.z*A.y,u.z*A.x-u.x*A.z,u.x*A.y-u.y*A.x);F th=atan2f(dt(q,E),dt(q,A))*4/PI;F s=fabsf(th-floorf(th)-.5f);F r=.66f*sqrtf(mx(0,1-powf(dt(q,u)/.66f,2)));al=mu(al,1-.45f*ss(.010f,.004f,(0.5f-s)*r*.78f+0));al=mu(al,.93f+.14f*n3(mu(p,9)));}
 else if(m==3){al=w?v3(.10f,.13f,.10f):v3(.045f,.085f,.17f);F q=n3(v3(p.x*260,p.y*260,p.z*90));al=mu(al,.75f+.5f*q);}else if(m==4){al=v3(.022f,.013f,.010f);ro=.4f;}else if(m==5)al=v3(.030f,.028f,.034f);else if(m==6){al=w?v3(.05f,.10f,.22f):v3(.70f,.10f,.05f);ro=.18f;}
 F nl=dt(n,SUN);F sh=1;if(m!=1){V q=mad(p,n,.01f);F tt=.02f;int kk;for(int i=0;i<22&&tt<1.6f;i++){F hh_=person(mad(q,SUN,tt),w,&kk);sh=mn(sh,12*hh_/tt);if(sh<.02f){sh=0;break;}tt+=cl(hh_,.01f,.2f);}sh=cl(sh,0,1);}
 F ao;{int kk;F q=person(mad(p,n,.10f),w,&kk)/.10f,q2=person(mad(p,n,.03f),w,&kk)/.03f;ao=.25f+.45f*cl(q,0,1)+.3f*cl(q2,0,1);}
 V li=ad(mu(LC,mx(0,nl)*sh),mu(AC,(.6f+.4f*n.z)*ao));if(m==1)li=ad(li,mu(LC,.08f));V o_=mm(al,li);F nv=cl(-dt(n,d),0,1);F fr=f0+.9f*powf(1-nv,5)*(1-ro);V r=refl(d,n);o_=ad(o_,mu(sky(o,v3(r.x,r.y,fabsf(r.z))),fr*ao));V H=nm(sb(SUN,d));o_=ad(o_,mu(LC,ggx(mx(0,dt(n,H)),ro)*.035f*mx(0,nl)*sh));return o_;}
// ---- near meadow, real blades
#define GC .085f
#define NB 5
static int grass(V o,V d,F t0,F t1,F*T,V*C){F dl=sqrtf(d.x*d.x+d.y*d.y)+1e-6f;V D=mu(d,1/dl);t0*=dl;t1*=dl;F px=D.y,py=-D.x;// horizontal param
 int i=(int)floorf((o.x+D.x*t0)/GC),j=(int)floorf((o.y+D.y*t0)/GC);int si=D.x>0?1:-1,sj=D.y>0?1:-1;F ix=1/(fabsf(D.x)+1e-9f),iy=1/(fabsf(D.y)+1e-9f);F tx=(((i+(si>0))*GC)-o.x)/(D.x+(D.x>=0?1e-9f:-1e-9f)),ty=(((j+(sj>0))*GC)-o.y)/(D.y+(D.y>=0?1e-9f:-1e-9f));F t=t0;
 F gx=1e9,gy=0,g0=0,sx=0,sy=0;
 for(int n=0;n<520&&t<t1;n++){F te=mn(tx,ty);F X=(i+.5f)*GC,Y=(j+.5f)*GC;if(fabsf(X-gx)+fabsf(Y-gy)>.5f){gx=X;gy=Y;g0=knoll(X,Y);sx=(knoll(X+.3f,Y)-g0)/.3f;sy=(knoll(X,Y+.3f)-g0)/.3f;}F gz=g0+sx*(X-gx)+sy*(Y-gy);
  F za=o.z+D.z*t-gz,zb=o.z+D.z*te-gz;F lo=mn(za,zb);if(lo<.62f){F best=1e9;V bc=v3(0,0,0);F pat=n2(X*.55f,Y*.55f,300),wd=sinf(TM*1.6f+X*.7f+Y*.4f)*.5f+.5f*sinf(TM*2.7f+X*1.9f);
   for(int k=0;k<NB;k++){uint32_t q=hh((uint32_t)i*73856093u^(uint32_t)j*19349663u^(uint32_t)(k+5)*83492791u);F a=(q&1023)/1023.f,b=((q>>10)&1023)/1023.f,c=((q>>20)&1023)/1023.f;q=hh(q+77);F e=(q&1023)/1023.f,g=((q>>10)&1023)/1023.f,s=((q>>20)&1023)/1023.f;
    F h=(.15f+.24f*s*s+.13f*pat);int fl=(k==0&&s>.955f);if(fl)h=.36f+.16f*c;F bx=(i+a)*GC,by=(j+b)*GC,lx=(c-a+.35f*wd)*GC,ly=(e-b)*GC;if(fl){lx*=.5f;ly*=.5f;}
    F tb=(bx-o.x)*D.x+(by-o.y)*D.y;F z=o.z+D.z*tb-gz;F u=cl(z/h,0,1);u*=u;tb+=(lx*D.x+ly*D.y)*u;z=o.z+D.z*tb-gz;if(tb<t0||tb>=best||z<-.02f)continue;
    if(fl){F zz=z-h;F off=(bx+lx-o.x-D.x*tb)*px+(by+ly-o.y-D.y*tb)*py;F ang=atan2f(zz*1.5f,off);F r=hypotf(off,zz*1.5f);F R=.026f*(.80f+.20f*cosf(ang*8+a*6));if(r<R){best=tb;V pc=g<.4f?v3(.80f,.78f,.74f):g<.75f?v3(.80f,.30f,.48f):v3(.85f,.60f,.10f);bc=r<.008f?v3(.75f,.42f,.03f):mu(pc,.65f+.45f*r/R);bc=mu(bc,1);bc.x=-bc.x;continue;}}
    if(z>h)continue;u=z/h;F off=(bx+lx*u*u-o.x-D.x*tb)*px+(by+ly*u*u-o.y-D.y*tb)*py;F w=(.0021f+.0021f*g)*(1-u*u*.92f)*(fl?.5f:1);w=mx(w,tb*FW*.33f*(1-u*.8f));if(fabsf(off)<w){best=tb;V al=mixv(v3(.060f,.135f,.018f),v3(.20f,.27f,.045f),.55f*g+.45f*pat);if(s<.10f)al=v3(.33f,.27f,.11f);F md=1-.25f*ss(.25f,0,fabsf(off)/w);F n_=.55f+.45f*sinf(a*40+e*9+off/w*1.1f);F oc=.24f+.86f*u;bc=v3(al.x*oc*n_*md,al.y*oc*n_*md,al.z*oc*n_*md);bc=ad(bc,mu(v3(.10f,.10f,.10f),.35f*oc*powf(n_,12)));}}
   if(best<1e8f){int f=bc.x<0;if(f)bc.x=-bc.x;V p=mad(o,D,best);F sh=pshadow(p);*T=best/dl;V li=ad(mu(LC,.80f*sh),mu(AC,.60f));*C=mm(bc,li);return 1;}
   if(zb<0){*T=te/dl;*C=v3(.010f,.014f,.006f);return 1;}}
  if(tx<ty){tx+=GC*ix;i+=si;}else{ty+=GC*iy;j+=sj;}t=te;}
 return 0;}
static V parcel(F x,F y,F fp,F*rough){F W=700;int i0=(int)floorf(x/W),j0=(int)floorf(y/W);F bd=1e9;int bi=0,bj=0;for(int j=j0-1;j<=j0+1;j++)for(int i=i0-1;i<=i0+1;i++){F X=(i+h3(i,j,401))*W,Y=(j+h3(i,j,402))*W;F d=(x-X)*(x-X)+(y-Y)*(y-Y);if(d<bd){bd=d;bi=i;bj=j;}}
 F a=h3(bi,bj,403)*3.14f,c=cosf(a),s=sinf(a);F u=x*c+y*s,v=-x*s+y*c;F pw=44,pl=108;int r=(int)floorf(v/pw);F uu=u+pl*h3(r,bi,404);int q=(int)floorf(uu/pl);F fu=uu-q*pl,fv=v-r*pw;F e=mn(mn(fu,pl-fu),mn(fv,pw-fv));F k=h3(q,r+bi*7,405+bj);
 V c0=k<.30f?v3(.090f,.165f,.034f):k<.54f?v3(.130f,.205f,.050f):k<.60f?v3(.40f,.34f,.060f):k<.76f?v3(.190f,.215f,.080f):k<.84f?v3(.150f,.112f,.072f):v3(.062f,.125f,.038f);
 F rw=ss(3.f,.8f,fp);F st=.5f+.5f*sinf(v*2.4f);c0=mu(c0,1-.28f*rw*st);c0=mu(c0,.62f+.76f*fb(x/34,y/34,410,5));F ed=ss(2.2f+fp*.7f,.8f,e);V rd=k>.5f?v3(.24f,.22f,.18f):v3(.05f,.10f,.03f);*rough=ed;return mixv(c0,rd,ed*ss(14,3,fp)*.85f);}
static V wtrace(V o,V d,F*zo){F t=0,T=1e9;int hit=0;V col;int pm=0,pw=-1;F pt=1e9;
 if(o.z<400)for(int w=0;w<NP;w++){F q;int m;if(pmarch(o,d,w,&q,&m)&&q<pt){pt=q;pm=m;pw=w;}}
 F top=760;if(o.z>top){if(d.z>=-.001f)t=1e9;else t=(top-o.z)/d.z;}
 // near grass
 F rn=hypotf(o.x,o.y);if(rn<40&&o.z<160&&d.z<.25f){F q=0;int in=0;for(int i=0;i<60&&q<75;i++){V p=mad(o,d,q);F h=p.z-knoll(p.x,p.y);if(h<.63f){in=1;break;}q+=mx(.02f,(h-.6f)*.8f);}if(in&&q<38){F gt;V gc;F lim=mn(38,pt);if(grass(o,d,q,lim,&gt,&gc)&&gt<pt){*zo=gt;F far=ss(20,36,gt);if(far<.999f){V p=mad(o,d,gt);F g=n2(p.x*.55f,p.y*.55f,300);V av=mm(mixv(v3(.060f,.115f,.018f),v3(.115f,.165f,.032f),g),ad(mu(LC,.62f*pshadow(p)),mu(AC,.5f)));return ad(mixv(gc,av,far*.9f),bow(o,d,gt));}}}}
 if(pw>=0){*zo=pt;return pshade(o,d,pw,pt,pm);}
 F lt=t;F id=0,rr=1,fr=0,te=0;int hid=0;F hu=0,hv=0;V p=o;F g=0,hh_=0;
 if(t<1e8f)for(int i=0;i<420&&t<26000;i++){p=mad(o,d,t);if(p.z>top&&d.z>0)break;F fp=t*FW*1.2f;g=gh(p.x,p.y,&fr);F ab=p.z-g;te=0;hid=0;if(ab<18){if(fr>.02f)te=tree(p.x,p.y,fr,fp,&id,&rr);else if(ab<6.5f)te=house(p.x,p.y,fp,&hid,&hu,&hv);ab-=te;}
  if(ab<.02f+.0004f*t){hit=1;break;}lt=t;if(i==419&&ab<4){hit=1;break;}F s=ab*(ab>40?.75f:.42f);F mi=.05f+t*FW*1.0f/mx(.12f,-d.z*1.2f);t+=mx(s,mi*(fr>.02f?.6f:1.5f));}
 if(hit){F lo=lt,hi=t;for(int k=0;k<6;k++){F m=(lo+hi)*.5f;V q=mad(o,d,m);F f2;F G=gh(q.x,q.y,&f2);F E=0,a_,b_;int hd;F u,v;if(f2>.02f)E=tree(q.x,q.y,f2,m*FW*1.2f,&a_,&b_);else E=house(q.x,q.y,1,&hd,&u,&v);if(q.z<G+E)hi=m;else lo=m;}t=hi;p=mad(o,d,t);g=gh(p.x,p.y,&fr);te=0;hid=0;F fp=t*FW;if(fr>.02f)te=tree(p.x,p.y,fr,fp*1.2f,&id,&rr);else te=house(p.x,p.y,fp,&hid,&hu,&hv);
  F e=mx(fp*.8f,.12f);F e2=mx(e,HC);V n0=nm(v3(gh(p.x-e2,p.y,0)-gh(p.x+e2,p.y,0),gh(p.x,p.y-e2,0)-gh(p.x,p.y+e2,0),2*e2));V n=n0;V al;F ro=.9f,wet=0;(void)ro;F dr=fabsf(p.x-rivx(p.y));F rw=26+10*sinf(p.y/190);
  F cs=ss(.36f,.62f,fb(p.x/1300+TM*.004f,p.y/1300,500,3));cs=mix(.30f,1.f,cs);if(p.y<700&&fabsf(p.x)<900)cs=mix(1.f,cs,ss(150,700,hypotf(p.x,p.y)));F ao=1;
  if(fr>.02f&&te>1.f){F a,b;F w=ss(9.5f*.75f,2.4f,fp);F ee=mx(fp*.9f,.30f);F dx=tree(p.x-ee,p.y,fr,fp*1.2f,&a,&b)-tree(p.x+ee,p.y,fr,fp*1.2f,&a,&b),dy=tree(p.x,p.y-ee,fr,fp*1.2f,&a,&b)-tree(p.x,p.y+ee,fr,fp*1.2f,&a,&b);n=nm(v3(n0.x+cl(dx/(2*ee),-2.2f,2.2f)*w,n0.y+cl(dy/(2*ee),-2.2f,2.2f)*w,n0.z));
   al=mixv(v3(.028f,.075f,.014f),v3(.110f,.170f,.026f),id);if(id>.975f)al=v3(.19f,.16f,.035f);F tx=n2(p.x*1.1f,p.y*1.1f,520);al=mu(al,mix(1,.55f+.9f*tx,ss(4,.6f,fp)));al=mu(al,.8f+.4f*n2(p.x/170,p.y/170,521));ao=mix(.62f,.22f+.78f*cl((te-3)/9.f,0,1),w);}
  else if(hid){static const V RF[5]={{.30f,.12f,.07f},{.10f,.14f,.21f},{.16f,.16f,.17f},{.27f,.16f,.09f},{.22f,.21f,.20f}};if(te>3.25f||fp>.8f){al=RF[hid%5];F sg=hv>0?1:-1;n=nm(v3(-.4794f*sg*.6f,.8776f*sg*.6f,1));if(h3(hid,1,1)<.0f)n=n0;}else{al=v3(.55f,.52f,.46f);n=v3(0,-1,0);}}
  else{F ed=0;al=parcel(p.x,p.y,fp,&ed);F hy=ss(24,45,g);F r_=hypotf(p.x*.6f,p.y);hy=mx(hy,ss(130,80,r_));V md=mixv(v3(.060f,.115f,.018f),v3(.125f,.170f,.034f),fb(p.x*.4f,p.y*.4f,300,3));al=mixv(al,md,hy);if(dr<rw+26)al=mixv(al,mixv(v3(.30f,.27f,.21f),v3(.08f,.14f,.03f),ss(rw+8,rw+24,dr)),ss(rw+26,rw+18,dr));
   F b1=(n2(p.x*1.7f,p.y*1.7f,530)-.5f)*ss(1.2f,.2f,fp);n=nm(ad(n,v3(b1*.5f,b1*.4f,0)));al=mu(al,1+b1*.6f);
   if(dr<rw+1.5f)wet=ss(rw+1.5f,rw,dr);}
  F nl=mx(0,dt(n,SUN));if(te<1)nl=mx(nl,(dt(n,SUN)+.42f)*.40f);F bk=.16f*mx(0,.6f-nl);V li=ad(mu(LC,(nl*1.25f+bk+.10f)*cs*(.45f+.55f*ao)),mu(AC,(.55f+.45f*n.z)*ao*.85f));if(t<60)li=mu(li,.55f+.45f*pshadow(p));col=mm(al,li);
  if(wet>0){F k=ss(6,.6f,fp);V nw=nm(v3(.05f*k*(n2(p.x*.5f,p.y*.8f+TM,540)-.5f)+.03f*k*(n2(p.x*2,p.y*2.6f+TM*2,541)-.5f),.05f*k*(n2(p.x*.6f+TM*.5f,p.y*.6f,542)-.5f),1));V r=refl(d,nw);r.z=fabsf(r.z)+.01f;r=nm(r);F fr_=.03f+.97f*powf(1-mx(0,-dt(d,nw)),5);V w=mm(v3(.055f,.075f,.060f),li);V sk=sky(p,r);sk=ad(sk,mu(bow(p,r,5000),.7f));fr_=mx(fr_,.34f);w=ad(mu(w,1-fr_),mu(sk,fr_*1.25f));col=mixv(col,w,wet);}
  F fg=1-expf(-mx(0,t-150)/5600);F st=n2(atan2f(d.x,d.y)*11,3,240);col=mixv(col,mu(hazec(d),.85f+.3f*st),fg*.92f);T=t;*zo=t;}
 else{*zo=2e4;col=skyb(o,d);T=1e5;}
 F bk=1;col=ad(mu(col,bk),bow(o,d,T));return col;}
// ---- raindrops
static F BA=1,GR_,RS,EXC,BEAM,HEROK,HAZEB,DBOW,GLN,BGENV,PDR;static V WP;
static V envl(V d){F u=(atan2f(d.x,d.y)/(2*PI)+.5f)*EW-.5f,v=(acosf(cl(d.z,-1,1))/PI)*EH-.5f;v=cl(v,0,EH-1.01f);F fu=floorf(u);int i=(int)fu,j=v;u-=fu;v-=j;int a=((i%EW)+EW)%EW,b=(a+1)%EW;const F*p=ENV+3*(j*EW),*q=j+1<EH?p+3*EW:p;V r;F*c=(F*)&r;for(int k=0;k<3;k++)c[k]=mix(mix(p[3*a+k],p[3*b+k],u),mix(q[3*a+k],q[3*b+k],u),v);return r;}
static V envs(V d,F sg){V c=envl(d);F s=dt(d,SUN);if(s>.9f)c=ad(c,mu(v3(1,.82f,.60f),sg*(50*expf((s-1)*1100)+1.6f*expf((s-1)*110))));return c;}
#define NL 18
static V LP[NL][6],LCOL[NL];static F LL[NL][5];static F ANG[NL];
// rays: points sun side start, entry, back, exit, far
void setrays(const F*n,const F*c,F b){V up=nm(sb(v3(0,0,1),mu(AS,AS.z)));for(int i=0;i<NL;i++){V e=ad(mu(AS,-sqrtf(1-b*b)),mu(up,b));V d=AS;V r=refr(d,e,1/n[i]);V p1=mad(e,r,-2*dt(e,r));V r2=refl(r,mu(p1,-1));V p2=mad(p1,r2,-2*dt(p1,r2));F ci=dt(r2,p2),k=1-n[i]*n[i]*(1-ci*ci);V o=nm(ad(mu(r2,n[i]),mu(p2,-(n[i]*ci-sqrtf(mx(k,0))))));LP[i][0]=mad(e,d,-60);LP[i][1]=e;LP[i][2]=p1;LP[i][3]=p2;LP[i][4]=mad(p2,o,60);LCOL[i]=v3(c[3*i],c[3*i+1],c[3*i+2]);ANG[i]=acosf(dt(o,mu(AS,-1)))*57.29578f;}}
void getrays(F*o){for(int i=0;i<NL;i++){memcpy(o+i*16,LP[i],15*sizeof(F));o[i*16+15]=ANG[i];}}
static F segd(V o,V d,F t0,F t1,V a,V b,F*sb_){V u=sb(b,a);F L=sqrtf(dt(u,u));u=mu(u,1/L);V w=sb(o,a);F B=dt(d,u),D=dt(d,w),E=dt(u,w),q=1-B*B;F s=q>1e-5f?(E-B*D)/q:E;s=cl(s,0,L);F t=B*s-D;t=cl(t,t0,t1);s=cl(E+B*t,0,L);V x=sb(mad(o,d,t),mad(a,u,s));*sb_=s;return dt(x,x);}
static V glow(V o,V d,F t0,F t1,int in){V c=v3(0,0,0);if(BEAM<=0)return c;static const F DL[5]={0,2.2f,1.95f,1.95f,3};F w0=.0145f;
 for(int k=in?1:0;k<=(in?2:3);k+=in?1:3){for(int i=0;i<NL;i++){if(k==0&&i)break;F s;F q=segd(o,d,t0,t1,LP[i][k],LP[i][k+1],&s);if(q>.30f)continue;F st=k==0?-60+s:k==1?s:k==2?1.93f+s:3.86f+s;F fr=ss(BEAM,BEAM-.5f,st);if(fr<=0)continue;F wd=k==0?.026f:w0+(k==3?.006f*s:0);F g=expf(-q/(wd*wd))+.10f*expf(-q/(wd*wd*14))+.018f*expf(-q/(wd*wd*160));F fl=.86f+.14f*sinf(s*9-TM*7+i);F a=k==0?2.0f*expf(-(60-s)*.02f):k==1?.17f:k==2?.19f:.27f*expf(-s*.05f);V cc=k==0?v3(1.f,.95f,.86f):k==1?mixv(v3(1,.95f,.86f),LCOL[i],.75f):LCOL[i];c=ad(c,mu(cc,g*fr*a*fl*BA));}}
 return c;}
static V drop(V o,V d,F t,V c,F R,int hero,F ft){V oc=sb(o,c);V w_=mad(oc,d,-dt(oc,d));V n=nm(mad(w_,d,-sqrtf(mx(R*R-dt(w_,w_),0))));V p=mad(c,n,R);F nv=cl(-dt(n,d),0,1);F fr=.02f+.98f*powf(1-nv,5);V rf=envs(refl(d,n),hero?1:.02f);V r=refr(d,n,1/1.333f);F L=-2*dt(n,r);V q=mad(n,r,L);F ci=dt(r,q),k=1-1.333f*1.333f*(1-ci*ci);V o2=nm(ad(mu(r,1.333f),mu(q,-(1.333f*ci-sqrtf(mx(k,0))))));F f2=.02f+.98f*powf(1-cl(dt(o2,q),0,1),5);V th=envs(o2,0);V r3=refl(r,mu(q,-1));V q3=mad(q,r3,-2*dt(q,r3));F c3=dt(r3,q3),k3=1-1.333f*1.333f*(1-c3*c3);V o3=nm(ad(mu(r3,1.333f),mu(q3,-(1.333f*c3-sqrtf(mx(k3,0))))));V bk=envs(o3,0);
 V x=mu(ad(mu(th,1-f2),mu(bk,f2)),(1-fr));x=ad(x,mu(rf,fr*(hero?1:.8f)));x=mu(x,mix(1.f,.62f,ss(.35f,.0f,nv)));
 if(hero)x=ad(x,glow(mad(p,n,-.001f),r,0,L,1));
 F gl=GLN*(hero?HEROK:1);if(gl>0){V dc=nm(sb(c,o));F cs=cl(dt(dc,AS),-1,1),a=hero?42.12f:acosf(cs)*57.29578f;if(a<60){F u=a/70*(BN-1);int i=u;u-=i;const F*b=BOW+3*i;V bc=v3(mix(b[0],b[3],u),mix(b[1],b[4],u),mix(b[2],b[5],u));V eo=nm(mad(d,AS,-dt(d,AS)));V vd=mu(d,-1);V m=nm(ad(mu(nm(mad(eo,vd,-dt(eo,vd))),.80f),mu(vd,.60f)));F s=dt(n,m);F sz=mix(26,5,ss(6,1.2f,R/(t*FW)));F g=expf((s-1)*sz*2.2f)*5.5f+.55f*nv;x=ad(mu(x,1-.55f*cl(gl*(a>38.5f&&a<43.5f),0,1)),mu(bc,gl*g*3.2f));}}
 (void)ft;return x;}
static V GWV;static V bgc(V d){V c;if(BGENV>=1)return envl(d);F z;c=wtrace(WP,d,&z);return BGENV>0?mixv(c,envl(d),BGENV):c;}
static V dtrace(V o,V d,F*zo){F T=1e9;V col;int hit=0;
 {F b=dt(o,d);V w_=mad(o,d,-b);F D=1-dt(w_,w_);if(D>0){F t=-b-sqrtf(D);if(t>0){T=t;hit=1;}}}
 // field of drops
 int hf=0;V hc=v3(0,0,0);F hr=0;if(RS>0){F t=.01f;F tm=mn(T,PDR);int I[3],s[3];F tx[3],dt_[3];const F*O=(const F*)&o,*D=(const F*)&d;for(int k=0;k<3;k++){I[k]=(int)floorf(O[k]/GR_);s[k]=D[k]>0?1:-1;F q=fabsf(D[k])<1e-7f?1e-7f:fabsf(D[k]);dt_[k]=GR_/q;tx[k]=((D[k]>0?(I[k]+1)*GR_-O[k]:O[k]-I[k]*GR_))/q;}
  for(int n=0;n<420&&t<tm;n++){uint32_t q=hh((uint32_t)I[0]*73856093u^(uint32_t)I[1]*19349663u^(uint32_t)I[2]*83492791u);if((q&1023)<(GR_<10?44:160)){F r=.42f+.55f*((q>>10)&1023)/1023.f;F a=((q>>20)&1023)/1023.f;q=hh(q+9);F b=(q&1023)/1023.f,c=((q>>10)&1023)/1023.f;F m=1.05f/GR_;V C=v3((I[0]+mix(m,1-m,a))*GR_,(I[1]+mix(m,1-m,b))*GR_,(I[2]+mix(m,1-m,c))*GR_);F dh=sqrtf(dt(C,C));V oc=sb(o,C);F dc=sqrtf(dt(oc,oc));r*=RS*ss(EXC,EXC*1.5f,dh)*(GR_<10?ss(90,240,dc):ss(9,22,dc));if(r>.02f){F B=dt(oc,d);V w_=mad(oc,d,-B);F D_=r*r-dt(w_,w_);if(D_>0){F t2=-B-sqrtf(D_);if(t2>0&&t2<T){T=t2;hf=1;hc=C;hr=r;break;}}}}
   int k=tx[0]<tx[1]?(tx[0]<tx[2]?0:2):(tx[1]<tx[2]?1:2);t=tx[k];tx[k]+=dt_[k];I[k]+=s[k];}}
 V bg;F z=1e4;if(!hit&&!hf){bg=bgc(d);(void)z;col=bg;*zo=1e4;}
 else{V c=hf?hc:v3(0,0,0);F R=hf?hr:1;col=drop(o,d,T,c,R,!hf,0);*zo=T;if(hf){F f=ss(PDR,PDR*.55f,T);if(f<1){bg=bgc(d);col=mixv(bg,col,f);}}}
 GWV=glow(o,d,0,mn(T,80),0);return col;}
void bakeenv(F*e,int w,int h,const F*o,int j0,int j1,int st){FW=2*PI/w;V O=v3(o[0],o[1],o[2]);for(int j=j0;j<j1;j+=st)for(int i=0;i<w;i++){F a=((i+.5f)/w-.5f)*2*PI,b=(j+.5f)/h*PI;F z;V q=wtrace(O,v3(sinf(a)*sinf(b),cosf(a)*sinf(b),cosf(b)),&z);F*p=e+3*(j*w+i);p[0]=q.x;p[1]=q.y;p[2]=q.z;}}
static int EX=2;void setx(int n){EX=n;}
static inline F lum(const F*p){F l=.3f*p[0]+.6f*p[1]+.1f*p[2];return l/(l+.35f);}
static V vv(const F*c){return v3(c[0],c[1],c[2]);}
F ground(F x,F y){return knoll(x,y);}
void setp(const F*g){TM=g[0];BOWK=g[1];NP=(int)g[2];for(int w=0;w<2;w++){PP[w]=v3(g[3+2*w],g[4+2*w],0);PG[w]=knoll(PP[w].x,PP[w].y)-.02f;}GR_=g[7];RS=g[8];EXC=g[9];BEAM=g[10];HEROK=g[11];GLN=g[12];BGENV=g[13];PDR=g[14];WP=vv(g+15);BA=g[18];}
void frame(F*out,F*zb,F*gb,int w,int h,F f,int mode,const F*g){V o=vv(g),a=vv(g+3),b=vv(g+6),fw=vv(g+9);FW=1/f;CO=o;setp(g+12);if(!mode||BGENV<1)mksky(mode?WP:o,a,b,fw,w,h,f);
 for(int ps=0;ps<=(EX>0);ps++){u8*mk=0;if(ps){mk=calloc(w*h,1);for(int j=1;j<h-1;j++)for(int i=1;i<w-1;i++){int k=j*w+i;F l=lum(out+3*k),m=0;int nb[4]={k-1,k+1,k-w,k+w};for(int q=0;q<4;q++){F e=fabsf(lum(out+3*nb[q])-l);if(e>m)m=e;}mk[k]=m>.05f;}}
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){int k=j*w+i;if(ps&&!mk[k])continue;for(int e=0;e<(ps?EX:1);e++){static const F OX[4]={-.36f,.36f,-.14f,.14f},OY[4]={.14f,-.14f,-.36f,.36f};F ox=ps?OX[e]:0,oy=ps?OY[e]:0;F x=(i+.5f+ox-w*.5f)/f,y=(j+.5f+oy-h*.5f)/f;V d=nm(ad(fw,ad(mu(a,x),mu(b,y))));F z=1e3;V q=mode?dtrace(o,d,&z):wtrace(o,d,&z);if(!ps){out[3*k]=q.x;out[3*k+1]=q.y;out[3*k+2]=q.z;zb[k]=z*dt(d,fw);if(mode){gb[3*k]=GWV.x;gb[3*k+1]=GWV.y;gb[3*k+2]=GWV.z;}}else{F n=e+1;F Q[3]={q.x,q.y,q.z};for(int m=0;m<3;m++){F u=mx(out[3*k+m],0),v=mx(Q[m],0);u=u/(1+u);v=v/(1+v);u=(u*n+v)/(n+1);out[3*k+m]=u/(1.0001f-u);}}}}free(mk);}if(SKB){free(SKB);SKB=0;}}
