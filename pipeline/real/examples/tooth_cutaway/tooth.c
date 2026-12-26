#include "v.h"
// illustrated cut-away molar. world mm, y down
static const F*SD;void setsdf(const F*p){SD=p;}
#define SW 1280
#define SH 2080
static inline void sd3(F x,F y,F*o){F u=(x+8)*80-.5f,v=(y+2)*80-.5f;F cu=cl(u,1,SW-3.01f),cv=cl(v,1,SH-3.01f);F ex=hypotf(u-cu,v-cv)/80;int i=cu,j=cv;F a=cu-i,b=cv-j;const F*p=SD+(j*SW+i)*3,*q=p+SW*3;for(int k=0;k<3;k++)o[k]=(p[k]*(1-a)+p[k+3]*a)*(1-b)+(q[k]*(1-a)+q[k+3]*a)*b-ex;}
static F PXS;// mm per pixel
static F fb(F x,F y,F s,int oc,F seed){F a=0,w=.5f,f=s;for(int i=0;i<oc;i++){F fade=cl(1.6f-1.f*f*PXS*2,0,1);if(fade<=0){a+=w*.5f;}else a+=w*(.5f+fade*(n3(v3(x*f,y*f,seed+i*7.3f))-.5f));w*=.5f;f*=2.03f;}return a/(1-powf(.5f,oc));}
static inline F aa(F d){return cl(.5f+d/(1.3f*PXS),0,1);}
static inline F ln(F d,F w){w=mn(w,3.2f*PXS);return cl(.5f+(w-fabsf(d))/(1.3f*PXS),0,1);} // line of half-width w mm
static inline F post(F x,F n){F q=x*n;F f=floorf(q);return (f+ss(.35f,.65f,q-f))/n;}
// params
enum{T_,EN,DN,WS,RM,INF,DEAD,AB,PUL,CLN,FIL,CRY,GOO,COLD,ACD,NIGHT,BRU,DEMZ};static F P[32];
static F cavd(F x,F y){F n=(fb(x,y,1.7f,4,3)-.5f)*.75f+(fb(x,y,9,3,8)-.5f)*.12f;F e=P[EN],g=P[DN];F d=-9;if(e>0){F dep=1.55f+2.25f*e;F t=cl((y-1.0f)/(dep-1.0f),0,1.3f);F w=(.12f+.42f*e+.55f*g)*(1-.55f*t);F dd=mn(w-fabsf(x+.2f+.10f*sinf(y*3)),(dep-y)*.7f);d=mx(d,dd+n*.42f*e);}
 if(g>0){F q=hypotf((x+.15f)/(2.35f*g+.05f),(y-3.45f-.55f*g)/(1.95f*g+.05f));F dd=(1-q)*(1.95f*g+.05f)*.9f;if(y<3.3f)dd-=(3.3f-y)*.8f;d=mx(d,dd+n*.55f*ss(0,.3f,g));}return d;}
static inline F gumy(F x){F k=x/11.8f;k=k-floorf(k+.5f);k=fabsf(k)*2;return 7.55f-1.35f*ss(.72f,1.f,k)+.18f*sinf(x*.9f);}
static inline F boney(F x){F k=x/11.8f;k=k-floorf(k+.5f);k=fabsf(k)*2;return 10.5f-.7f*ss(.80f,1.f,k)+.12f*sinf(x*2.3f+1);}
static V bgc(F x,F y,F u,F v){ // moody mouth interior, light shafts
 V a=mixv(v3(.005f,.024f,.038f),v3(.016f,.085f,.105f),ss(1.1f,-.2f,v));F s=0;for(int i=0;i<4;i++){F c=.12f+.27f*i+.03f*sinf(P[T_]*.35f+i*2);F q=u-c-(v)*(.16f-.10f*i);s+=ss(.085f,.0f,fabsf(q))*(.6f+.4f*sinf(i*3+P[T_]*.5f));}
 a=ad(a,mu(v3(.05f,.17f,.18f),s*ss(.75f,-.1f,v)*(1-.75f*P[NIGHT])));F n=post(fb(x*.25f,y*.6f,.5f,3,9),5);a=mu(a,.72f+.6f*n);return mixv(a,mm(a,v3(.42f,.45f,.85f)),P[NIGHT]);}
static V toothc(F x,F y,const F*s,int hero,V bg,F*alpha){
 F tw=s[0];F A=aa(tw);*alpha=A;if(A<=0)return bg;F e=.03f;F a[3],b[3];sd3(x+e,y,a);sd3(x,y+e,b);F gx=(a[0]-tw)/e,gy=(b[0]-tw)/e;F dx=(a[1]-s[1])/e,dy=(b[1]-s[1])/e;
 // enamel
 F br=fb(x+.3f*sinf(y),y*.8f,1.1f,3,2);F an=x*7.5f+1.3f*sinf(y*1.1f+x*.4f)+ (x+.2f)*(y-2)*.9f;F fine=ss(.0075f,.0022f,PXS);F rod=.5f+.5f*sinf(an*6.28f*1.0f);F rod2=n3(v3(an*2.3f,y*1.1f,4));V en=mixv(v3(.52f,.78f,.80f),v3(.90f,.97f,.93f),post(cl(.25f+.9f*br+.25f*rod2-.10f*(1-ss(0,1.2f,tw)),0,1),6));
 en=mu(en,1-fine*.13f*ss(.3f,.9f,.5f+.5f*sinf(y*88+an*6+3*n3(v3(x*9,y*9,1)))));en=mixv(en,mm(en,mixv(v3(.42f,.66f,.74f),v3(1.12f,1.10f,1.05f),ss(.10f,.40f,rod))),.30f+.55f*fine);F ink=0;
 {F ed=mn(tw,mx(0,-s[1]));F li=-(gx*.5f+gy*.8f);en=mu(en,1+.35f*expf(-tw/.22f)*cl(-li*-1,-.6f,1));en=mixv(en,v3(1,1,1),.55f*expf(-powf((tw-.28f)/.09f,2))*ss(.1f,.8f,gy*.8f+gx*.5f));(void)ed;}
 // dentine, tubules fan from pulp to the enamel
 F cy=mx(6.6f,y-1.5f)*1.f;F th=y<8.4f?atan2f(x*1.05f,8.4f-y):(x>0?1:-1)*1.5708f+(y-8.4f)*.22f;F q=th*34+.9f*sinf(y*2.1f+x)+1.4f*fb(x,y,.8f,2,5);F tl=.5f+.5f*sinf(q*3.0f);F db=fb(x*1.0f,y*.45f,1.3f,3,6);V de=mixv(v3(.78f,.42f,.135f),v3(1.0f,.76f,.36f),post(cl(.95f*db+.14f,0,1),5));de=mu(de,.86f+.20f*ss(.1f,.6f,tl));de=mu(de,1-.38f*expf(-mx(0,s[1])/.16f)*.8f);de=mu(de,mix(1,.82f,ss(9,20,y)));(void)cy;
 F pd=s[2];de=mu(de,1-.45f*expf(-mx(0,-pd)/.30f));
 // pulp
 F pb=fb(x*1.2f,y*.55f,1.6f,3,1);V pu=mixv(v3(.42f,.035f,.075f),v3(.90f,.18f,.20f),post(cl(pb*1.25f-.10f,0,1),5));F inf=hero?P[INF]:0,dead=hero?P[DEAD]:0;F beat=hero?P[PUL]:0;pu=mixv(pu,mu(v3(1.25f,.16f,.06f),.75f+.6f*pb+.5f*beat),inf*.8f);{V dk=mu(v3(.085f,.060f,.075f),.6f+.9f*pb);pu=mixv(pu,dk,dead);}
 pu=mu(pu,.62f+.55f*ss(0,.55f,pd));
 F hd=aa(s[1]);V c=mixv(en,de,hd);c=mixv(c,pu,aa(pd));c=mixv(c,v3(1.0f,.62f,.45f),ln(pd-.03f,.035f)*(1-.7f*dead));{V glow=mu(v3(1.0f,.30f,.08f),(inf*(.45f+.7f*beat))*expf(-mx(0,-pd)/.55f)*(1-dead));c=ad(c,mu(glow,hd*.8f));}
 c=mixv(c,v3(1.0f,.86f,.55f),ln(s[1],.028f)*.75f*aa(tw-.05f));
 if(hero){ // white spot, repair shimmer, cavity
  F ds=hypotf((x+.2f)*.9f,(y-1.75f)*1.1f);F wsp=P[WS]*ss(1.25f,.45f,ds+(fb(x,y,2.2f,3,12)-.5f)*.7f)*(1-hd);c=mixv(c,mu(v3(1.18f,1.10f,.96f),.80f+.35f*fb(x,y,5,3,3)),wsp*.92f);
  F ds2=P[DEMZ]*ss(.62f,.05f,tw+(fb(x,y,5,3,13)-.5f)*.55f)*ss(1.5f,.9f,fabsf(x+.2f))*(1-hd);if(ds2>0){F hole=ss(.46f,.62f,n3(v3(an*1.9f,y*5.2f,2))*.55f+n3(v3(x*22,y*22,5))*.45f+.22f*ds2-.10f);c=mixv(c,mixv(mu(c,.92f),v3(.05f,.16f,.17f),hole),ds2);}
  c=ad(c,mu(v3(.10f,.62f,.75f),P[RM]*ss(1.6f,.2f,ds)*(1-hd)*(.35f+.65f*ss(.5f,.8f,n3(v3(x*5,y*5-P[T_]*3,3))))));
  F cv=cavd(x,y);if(P[CLN]>0){F q_=mn(1.15f+.10f*(y-1)-fabsf(x+.15f),5.95f-y);F smooth_=mx(q_,(1-hypotf((x+.1f)/2.35f,(y-4.4f)/1.75f))*1.7f);cv=mix(cv,smooth_,P[CLN]);}
  F dz=ss(-.95f,0,cv)*(1-P[CLN]);F nd=fb(x,y,3.2f,4,4);V rot=mixv(v3(.12f,.045f,.018f),v3(.42f,.19f,.055f),post(cl(nd*1.3f-.15f,0,1),5));c=mixv(c,rot,cl(dz*dz*(.75f+.7f*nd),0,1)*(cv<0)*aa(tw)*(1-aa(pd)*.6f));
  F CA=aa(cv);if(CA>0){V in=mixv(mu(bg,.50f),v3(.030f,.014f,.012f),.45f);F rim=expf(-cv/.16f);in=mixv(in,mu(rot,1.1f),rim*.8f*(1-P[CLN]));in=ad(in,mu(v3(.50f,.75f,.12f),P[ACD]*.10f*nd));if(P[CLN]>0)in=mixv(in,mu(v3(.10f,.20f,.24f),1.2f),P[CLN]);c=mixv(c,in,CA);}
  c=mixv(c,mixv(v3(.95f,.55f,.18f),v3(.75f,.95f,.98f),P[CLN]),ln(cv,.030f)*.85f*ss(.02f,.3f,P[EN]+P[DN]+P[CLN]));
  if(P[CLN]>0){F e2=P[CLN]*aa(pd);c=mixv(c,mu(v3(.09f,.16f,.19f),.8f+.5f*pb),e2);F lvl=mix(21,1.2f,P[FIL]);F fy=y+.08f*sinf(x*6+P[T_]*5)-lvl;F in_=mx(pd,cv);F fa=aa(in_)*aa(fy);F canal=ss(9.0f,9.8f,y);V gp=mixv(mu(v3(.80f,.90f,.93f),.78f+.35f*fb(x,y,1.6f,3,2)),mu(v3(1.0f,.42f,.24f),.75f+.5f*fb(x*2,y*.6f,2,3,2)),canal);gp=mu(gp,.75f+.4f*ss(0,.25f,in_));c=mixv(c,gp,fa);c=mixv(c,v3(1,.95f,.8f),fa*expf(-fabsf(fy)/.10f)*(P[FIL]>0&&P[FIL]<1));}
  // cold signal running along the tubules
  if(P[COLD]>0){F l=ss(.78f,.98f,tl)*hd*aa(-pd)*(cv<0);F sec=ss(1.0f,.3f,fabsf(x+.15f)/1.5f)*ss(6.6f,5.8f,y);F r=(y-4.0f)/2.0f;F ph=P[T_]*2.4f;ph-=floorf(ph);F w=expf(-powf((r-ph*1.25f)/.20f,2));c=ad(c,mu(v3(1.5f,1.05f,.35f),l*sec*P[COLD]*(w*1.5f+.22f)));}
 }
 F cy_=ss(7.6f,8.6f,y);c=mixv(c,v3(.62f,.36f,.18f),ss(.20f,.12f,tw)*cy_*.7f);
 c=mixv(c,mixv(v3(.80f,1.0f,.98f),v3(1.0f,.80f,.50f),cy_),ln(tw-.035f,.040f)*.9f*(1-(hero?ss(0,.05f,cavd(x,y)):0)));
 return c;}
static V flesh(F x,F y,V bg,F gd){ // gum + bone
 V c=bg;F G=aa(gd);if(G>0){F fbv=fb(x*.7f+.4f*sinf(y),y*1.6f,1.5f,4,21);V g=mixv(v3(.48f,.075f,.10f),v3(1.0f,.36f,.31f),post(cl(fbv*1.35f-.12f,0,1),6));F st=.5f+.5f*sinf((y+1.2f*fb(x,y,.7f,2,3))*16+sinf(x*2));g=mu(g,.88f+.16f*st);g=mu(g,1-.35f*ss(0,2.5f,gd));F ce=ss(.42f,.10f,gd);{F u=x*4.2f,w=gd*7;F k=n3(v3(u*2,w*2,4));g=mixv(g,mixv(v3(1.0f,.52f,.42f),v3(.70f,.13f,.15f),ss(.55f,.75f,k)),ce*.75f);}c=mixv(bg,g,G);c=mixv(c,v3(1.0f,.72f,.58f),ln(gd-.04f,.045f));}
 F bd=y-boney(x);F B=aa(bd);if(B>0){F f1=fb(x*1.0f,y*1.0f,1.05f,3,31);F hole=ss(.50f,.60f,f1+.10f*(fb(x,y,4,2,1)-.5f)-.25f*ss(.9f,.2f,bd));V bo=mixv(v3(.66f,.44f,.24f),v3(1.0f,.84f,.58f),post(cl(fb(x,y,2.4f,3,14)*1.2f-.1f,0,1),5));V ma=mixv(v3(.30f,.045f,.055f),v3(.62f,.14f,.10f),fb(x,y,3,3,8));bo=mixv(bo,ma,hole);bo=mixv(bo,v3(1.0f,.86f,.60f),.5f*expf(-powf((f1-.50f)/.018f,2)));c=mixv(c,mu(bo,mix(1,.62f,ss(2,12,bd))),B);c=mixv(c,v3(1.0f,.88f,.66f),ln(bd-.05f,.05f));}
 return c;}
void draw(F*out,int w,int h,F cx,F cy,F sc,F rot,const F*p){memcpy(P,p,sizeof P);PXS=1/sc;F cr=cosf(rot),sr=sinf(rot);
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){F X=(i+.5f-w*.5f)/sc,Y=(j+.5f-h*.5f)/sc;F x=cx+X*cr-Y*sr,y=cy+X*sr+Y*cr;F u=(i+.5f)/w,v=(j+.5f)/h;V bg=bgc(x*.6f+cx*.4f,y*.6f+cy*.4f,u,v);F k=floorf(x/11.8f+.5f);F lx=x-k*11.8f;if(((int)k)&1)lx=-lx;F s[3];sd3(lx,y,s);
  F gd=y-gumy(x);V c=flesh(x,y,bg,gd);
  // ligament around the root, soft shadow of the tooth
  F bon=ss(0,.3f,y-boney(x));if(gd>0){F lg=ss(-.42f,-.30f,s[0]);c=mixv(c,mixv(v3(.55f,.10f,.12f),v3(1.0f,.50f,.36f),ss(.35f,.65f,n3(v3(lx*3,y*9,2)))),lg*(.35f+.65f*bon));c=mixv(c,v3(.16f,.02f,.03f),.55f*expf(-mx(0,-s[0])/.10f));}else c=mu(c,1-.35f*expf(-mx(0,-s[0])/.45f));
  int hero=k==0;
  if(hero&&P[AB]>0){F r=1.75f*P[AB];F d=r-hypotf((x+3.62f)*1.05f,(y-21.15f)*.95f)+(fb(x,y,1.6f,3,5)-.5f)*.55f*P[AB];F AA_=aa(d);F q=fb(x+.2f*sinf(P[T_]*1.3f),y-.15f*P[T_],1.8f,3,6);V pu=mixv(v3(.62f,.52f,.10f),v3(1.0f,.93f,.45f),post(q,5));pu=mu(pu,.75f+.4f*ss(0,.8f,d)+.18f*P[PUL]);c=mixv(c,mu(c,.6f),ss(-.9f,0,d)*.4f);c=mixv(c,v3(1.0f,.16f,.09f),ss(-.75f,0,d)*(.65f+.2f*P[PUL]));c=mixv(c,pu,AA_);c=mixv(c,v3(1.0f,.80f,.50f),ln(d,.05f));}
  F al;V t=toothc(lx,y,s,hero,bg,&al);if(!hero)t=mu(mixv(t,v3(.10f,.20f,.24f),.42f),.72f);c=mixv(c,t,al);
  F nx=u-.5f,ny=v-.5f;F vg=1-.62f*ss(.18f,.95f,nx*nx*1.6f+ny*ny*2.0f)-.10f;c=mu(c,vg);c=mixv(c,mm(c,v3(.52f,.60f,.98f)),P[NIGHT]*.65f);F*o=out+3*(j*w+i);o[0]=c.x;o[1]=c.y;o[2]=c.z;}}
