#include "v.h"
// record player, mm. origin = needle contact, record top z=0, record centre (-R0,0,0), groove runs along y, camera looks +y
#define R0 118.f
#define PI_T .098f   // groove pitch
static F GR_,BL,FW,TM,S,GL,SX,SZ,WARP,SPIN,BLURL,HAIR,DARKR;static V CO;static const u8*LAB;static int LW;
void setlab(const u8*p,int w){LAB=p;LW=w;}
static inline F bx3(V p,V c,V h,F r){F X=fabsf(p.x-c.x)-h.x+r,Y=fabsf(p.y-c.y)-h.y+r,Z=fabsf(p.z-c.z)-h.z+r;F a=mx(X,0),b=mx(Y,0),e=mx(Z,0);return sqrtf(a*a+b*b+e*e)+mn(mx(X,mx(Y,Z)),0)-r;}
static inline F cyl(V p,V c,F R,F z0,F z1,F r){F q=hypotf(p.x-c.x,p.y-c.y)-R+r,Z=fabsf(p.z-(z0+z1)*.5f)-(z1-z0)*.5f+r;return hypotf(mx(q,0),mx(Z,0))+mn(mx(q,Z),0)-r;}
static inline F cap(V p,V a,V b,F r0,F r1){V pa=sb(p,a),ba=sb(b,a);F h=cl(dt(pa,ba)/dt(ba,ba),0,1);V q=mad(pa,ba,-h);return sqrtf(dt(q,q))-mix(r0,r1,h);}
static inline F smn(F a,F b,F k){F h=mx(k-fabsf(a-b),0)/k;return mn(a,b)-h*h*k*.25f;}
// ---- sound written in the groove: lateral edges of one groove (g) at arc length s
static F n1(F x,int s){F f=floorf(x);int i=f;F u=x-f;u=u*u*(3-2*u);return mix(h3(i,s,7),h3(i+1,s,7),u);}
static inline F at(F k){k*=BL;return 1/(1+k*k*.35f);}
void sig(int g,F s,F*l,F*r){F a=h3(g,1,1)*50,b=h3(g,2,1)*50,q=h3(g,3,1);
 F e1=.35f+.65f*n1(s*1.1f+a,g),e2=n1(s*2.3f+b,g+99);e2*=e2;F e3=ss(.45f,.8f,n1(s*3.1f+a*2,g+7)),e4=ss(.45f,.8f,n1(s*2.7f+b*2,g+17));
 F m=at(7)*.0125f*e1*sinf(s*(6.2f+2*q)+a+1.1f*sinf(s*2.1f+b))+at(26)*.0098f*(.35f+.65f*e2)*sinf(s*(23+6*q)+b+.8f*sinf(s*5+a));
 F hl=at(100)*.0024f*e3*sinf(s*(94+20*q)+a*3+sinf(s*13))+at(47)*.0016f*(1-e4)*sinf(s*47+b*2),hr=at(100)*.0024f*e4*sinf(s*(104-20*q)+b*3+sinf(s*11))+at(39)*.0018f*(1-e3)*sinf(s*39+a*2);
 *l=m+hl;*r=m+hr;}
#define HWD .027f
static inline void rs(F x,F y,F*rr,F*s){F X=x+R0,r=sqrtf(X*X+y*y);*rr=(2*R0*x+x*x+y*y)/(r+R0);*s=atan2f(y,X)*R0+S;}
static inline F gh(F x,F y){F rr,s;rs(x,y,&rr,&s);int g=(int)floorf(rr/PI_T+.5f);F u=rr-g*PI_T,l,r;sig(g,s,&l,&r);
 F a=-(u-(l-HWD)),b=u-(r+HWD);F k=.0055f,h=mx(k-fabsf(a-b),0)/k;F v=mx(a,b)+h*h*k*.25f;/* rounded floor */
 k=.0042f;h=mx(k-fabsf(v),0)/k;v=mn(v,0)-h*h*k*.25f;return v;}
// ---- objects. ids: 1 diamond 2 cantilever 3 cartridge body 4 white part 5 headshell 6 chrome 7 platter 8 plinth 9 table 10 spindle 11 hair 12 knob
static int WITHREC,EXACT;
static F H1,H2,H3; // phases, worked out in double outside
static inline V hairp(F y){return v3(-.30f+.10f*sinf(y*.9f+H1)+.05f*sinf(y*2.3f+H2),y,.0335f*HAIR+.010f*(1+sinf(y*1.7f+H3)));}
static F map(V p,int*M){F b=1e9;*M=0;int near=dt(p,p)<4.f;
#define T(d,m) {F q_=d;if(q_<b){b=q_;*M=m;}}
 V q=v3(p.x,p.y-20,p.z-9);F bs=sqrtf(dt(q,q))-33;
 if(bs>6&&!EXACT){b=bs;*M=3;}
 else{
  F st=mx(fabsf(p.x),mx(fabsf(p.y),fabsf(p.z-.3f)))-.7f;
  if(st>.4f){T(st,1)}else{V a=v3(p.x-SX,p.y,p.z-SZ);F rho=hypotf(a.x,a.y);const F sa=.4226f,ca=.9063f;F al=rho*sa+a.z*ca;F co=al<0?sqrtf(dt(a,a))-.018f:rho*ca-a.z*sa-.018f;
   F sq=mx(fabsf(a.x+a.y),fabsf(a.x-a.y))*.70711f-.115f;F d=mx(co,mx(sq,a.z-.42f));T(d,1)
  }
  {V a=v3(SX,-.17f,SZ+.50f),e=v3(0,7,2.7f);F d=cap(p,a,e,.150f,.36f);d=mx(d,-(p.y+.27f+(p.z-.5f)*.12f));T(d,2)}
  if(near){T(3.f,3)goto NEAR;}F cb=bx3(p,v3(0,20,9.5f),v3(24,21,11),0);if(cb>1.5f&&!EXACT){T(cb,3)}else{
  T(bx3(p,v3(0,15.5f,8.9f),v3(7.2f,10.5f,4.6f),1.1f),3)
  {F d=bx3(p,v3(0,10.6f,3.6f),v3(2.7f,5.f,1.5f),.6f);d=mx(d,-(p.y-5.6f)*.8f-(p.z-3.6f)*.6f);T(d,4)}
  T(bx3(p,v3(0,20,14.5f),v3(8.8f,20,.95f),.6f),5)
  T(cap(p,v3(8,9,14.7f),v3(15,6,15.2f),.9f,.8f),6)T(cap(p,v3(15,6,15.2f),v3(21,3.5f,18.5f),.8f,.8f),6)
  T(cyl(p,v3(5.6f,14,0),1.7f,14,16.4f,.3f),6)T(cyl(p,v3(-5.6f,14,0),1.7f,14,16.4f,.3f),6)
  }
 }
 {F ab=cap(p,v3(0,38,15),v3(-104,254,24),19,24);if(ab>8&&!EXACT){T(ab,6)}else{
  F d=cap(p,v3(0,36,14.8f),v3(-5,66,17),4.6f,4.6f);d=smn(d,cap(p,v3(-5,66,17),v3(-87,213,24),4.6f,4.6f),6);T(d,6)T(cap(p,v3(0,38,14.8f),v3(-.9f,45,15.4f),6.4f,6.4f),5)
  T(cap(p,v3(-95,234,24.6f),v3(-108,264,25.6f),15,15),12)T(cap(p,v3(-80,197,23),v3(-92,227,24.5f),9,9),5)}
  T(cyl(p,v3(-87,213,0),20,-20,13,2.5f),6)}
 V c=v3(p.x+R0,p.y,p.z);F rh=hypotf(c.x,c.y);
 {F d=cyl(p,v3(-R0,0,0),153.5f,-16,-1.7f,1.f);if(d<3){F a=atan2f(c.y,c.x)-SPIN;F u=a*153.5f/5.2f;u=(u-floorf(u+.5f))*5.2f;F z=p.z+8.6f;F e=hypotf(hypotf(u,z*.9f),rh-153.5f)-1.9f;d=mx(d,-e);}T(d,7)}
 T(cyl(p,v3(-R0,0,0),3.55f,-2,9.f,1.6f),10)
 if(WITHREC)T(cyl(p,v3(-R0,0,0),150,-1.5f,0,.4f),13)
 {F ct=.7986f,sn=.6018f;V r=v3(c.x*ct+c.y*sn,-c.x*sn+c.y*ct,c.z);T(bx3(r,v3(12,0,-41),v3(222,182,23),9),8)
  T(cyl(r,v3(190,-140,0),13,-20,-9,1.6f),12)T(cyl(r,v3(190,-105,0),5.5f,-20,-14,1.f),6)}
 T(p.z+82,9)
 NEAR:;if(near&&WITHREC)T(p.z,13)
 if(HAIR>0&&p.z<.05f&&p.z>-.02f&&fabsf(p.x)<3&&fabsf(p.y)<4){F rr,s;rs(p.x,p.y,&rr,&s);const F cy=.085f;int gi=(int)floorf(rr/PI_T),si=(int)floorf(s/cy);F u=rr-(gi+.5f)*PI_T,w=s-(si+.5f)*cy;F d=mn(PI_T*.5f-fabsf(u),cy*.5f-fabsf(w))+.012f;F hq=h3(gi,si,31);
  if(hq<.34f){F r=.0022f+.0062f*powf(h3(gi,si,32),2.2f);F X=u-.016f*(h3(gi,si,33)-.5f),Y=w-.05f*(h3(gi,si,34)-.5f),Z=p.z-r*.38f;Y*=.6f+.4f*h3(gi,si,35);F e=(sqrtf(X*X+Y*Y+Z*Z)-r*(.75f+.5f*n3(v3(X/r*1.3f+gi,Y/r*1.3f+si,Z/r*1.3f))))*.7f;d=mn(d,e);}
  T(d,14)}
 if(HAIR>0&&p.z<.6f&&p.z>-.1f&&p.x<.3f&&p.x>-1.1f){V h=hairp(p.y);V t=nm(v3(.09f*cosf(p.y*.9f+H1)+.115f*cosf(p.y*2.3f+H2),1,.017f*cosf(p.y*1.7f+H3)));V w=sb(p,h);w=mad(w,t,-dt(w,t));T((sqrtf(dt(w,w))-.0345f*HAIR)*.9f,11)}
 else if(HAIR>0){F d=hypotf(mx(fabsf(p.x+.4f)-.5f,0),mx(p.z-.12f,0))+.1f;if(d<b&&p.x<.8f)T(d,11)}
 return b;}
static V grad(V p,F h){int m;F a=map(v3(p.x+h,p.y-h,p.z-h),&m),b=map(v3(p.x-h,p.y-h,p.z+h),&m),c=map(v3(p.x-h,p.y+h,p.z-h),&m),d=map(v3(p.x+h,p.y+h,p.z+h),&m);return nm(v3(a-b-c+d,-a-b+c+d,-a+b-c+d));}
// ---- room light
static inline F bxs(V d,V n,V a,V b,F u0,F v0,F hu,F hv,F r){F z=dt(d,n);if(z<.02f)return 0;F u=dt(d,a)/z-u0,v=dt(d,b)/z-v0;return ss(hu+r,hu-r,fabsf(u))*ss(hv+r,hv-r,fabsf(v))*ss(.02f,.2f,z)*(hu/(hu+.5f*r))*(hv/(hv+.5f*r));}
static V WN,WA,WB,LN,LA,LB;
static V env(V d,F r){F e=.018f+.9f*r*r+.25f*r;V c=mixv(v3(.030f,.024f,.026f),v3(.055f,.050f,.062f),ss(-.2f,.9f,d.z));if(d.z<0)c=mixv(c,v3(.022f,.014f,.010f),ss(0,-.25f,d.z));
 F w=0;for(int i=0;i<2;i++)for(int j=0;j<2;j++)w+=bxs(d,WN,WA,WB,(i-.5f)*.56f,(j-.5f)*.50f,.255f,.225f,e);c=ad(c,mu(v3(9.2f,9.6f,10.6f),mn(w,1.1f)));
 c=ad(c,mu(v3(15.f,8.0f,4.2f),bxs(d,LN,LA,LB,0,0,.17f,.30f,e)));
 c=ad(c,mu(v3(3.0f,3.0f,3.2f),bxs(d,v3(0,-.35f,.9367f),v3(1,0,0),v3(0,.9367f,.35f),0,0,.9f,.10f,e+.03f)));
 {F az=atan2f(d.x,d.y),el=d.z;F k=.030f+e*.8f;for(int i=0;i<13;i++){F a=-1.25f+i*.21f+.08f*h3(i,5,5),z=.13f+.16f*h3(i,6,5);F da=az-a,dz=el-z;F q=da*da+dz*dz;if(q>k*k*9)continue;F g=ss(k,k*.72f,sqrtf(q))*(.030f*.030f)/(k*k);V cc=i%3==0?v3(1.f,.42f,.30f):i%3==1?v3(1.f,.75f,.42f):v3(.40f,.95f,.80f);c=ad(c,mu(cc,g*3.2f));}}
 return c;}
static F shadow(V p,V d,F t,F k,F mxt){F r=1;EXACT=t>.05f;int m;for(int i=0;i<34&&t<mxt;i++){F h=map(mad(p,d,t),&m);if(m==1)h=mx(h,.004f);if(h<.0004f*t){EXACT=0;return 0;}r=mn(r,k*h/t);t+=cl(h,.02f*t+1e-4f,40);}EXACT=0;r=cl(r,0,1);return r*r*(3-2*r);}
static F aoc(V p,V n,F s){F a=0;EXACT=s>.5f;int m;F w=0;for(int i=0;i<5;i++){F h=map(mad(p,n,s),&m);F k=1.f/(1+i*.35f);a+=k*cl(h/s,0,1);w+=k;s*=2.3f;}EXACT=0;return a/w;}
static int march(V o,V d,F t,F tm,F*T,int*M,int N,F pf){for(int i=0;i<N&&t<tm;i++){F h=map(mad(o,d,t),M);if(h<pf*t+1e-6f){*T=t;return 1;}t+=h*.94f;}return 0;}
typedef struct{V al;F ro,f0,me;}MT;
static MT mater(V p,V n,int m){MT q={{.5f,.5f,.5f},.3f,.04f,0};
 if(m==2){q.al=v3(1.f,.74f,.38f);q.ro=.22f;q.me=1;}else if(m==3){q.al=v3(.80f,.105f,.070f);q.ro=.12f;q.f0=.05f;if(p.y>5&&p.y<5.2f)q.al=q.al;if(fabsf(p.z-8.3f)<.28f){q.al=v3(.85f,.80f,.72f);}}
 else if(m==4){q.al=v3(.80f,.76f,.68f);q.ro=.25f;}else if(m==5){q.al=v3(.020f,.020f,.023f);q.ro=.28f;q.f0=.06f;}else if(m==6){q.al=v3(.90f,.90f,.92f);q.ro=.07f;q.me=1;}
 else if(m==7){q.al=v3(.80f,.79f,.78f);q.ro=.20f;q.me=1;}else if(m==8){q.al=v3(.74f,.69f,.60f);q.ro=.20f;q.f0=.045f;}
 else if(m==9){F y=p.y*.6f+p.x*.8f,x=p.x*.6f-p.y*.8f;F pl=floorf(y/92);F g=n3(v3(x*.012f+pl*7,y*.32f,pl))*.6f+n3(v3(x*.05f,y*1.3f,pl+4))*.4f;F e=ss(.0f,.9f,fabsf(y/92-floorf(y/92)-.5f)<.492f?1:0);q.al=mu(mixv(v3(.060f,.030f,.018f),v3(.16f,.085f,.048f),g),(.3f+.7f*e)*(.8f+.4f*h3((int)pl,3,3)));q.ro=.52f;q.f0=.02f;}
 else if(m==10){q.al=v3(.9f,.9f,.9f);q.ro=.08f;q.me=1;}else if(m==11){q.al=v3(.085f,.046f,.028f);q.ro=.42f;q.f0=.05f;}else if(m==14){q.al=v3(.40f,.385f,.37f);q.ro=.6f;}else if(m==12){q.al=v3(.075f,.075f,.082f);q.ro=.22f;q.f0=.06f;}
 return q;}
static V KD,KL;
static V recavg(V p,V d,F fp,int refl_);
// colour of what a mirror ray sees, cheap
static V lit(V p,V n,V d,int m,F t,int rec);
static V bounce(V o,V d,F r,F pf,int rec){F t;int m;F tr=1e9;if(d.z<-1e-4f){tr=-o.z/d.z;V q=mad(o,d,tr);if(tr<1e-3f*0||hypotf(q.x+R0,q.y)>150)tr=1e9;}
 if(rec>0&&march(o,d,pf*4,mn(tr,900),&t,&m,40,mx(pf,.0012f))){V p=mad(o,d,t);if(m==1)return ad(v3(.12f,.10f,.08f),mu(env(refl(d,grad(p,.002f)),.3f),.35f));V n=grad(p,.002f*t+.0008f);return lit(p,n,d,m,t,0);}
 if(tr<1e8f){V q=mad(o,d,tr);F r_=hypotf(q.x+R0,q.y);if(r_<50)return v3(.30f,.07f,.05f);V w=v3(d.x,d.y,-d.z);return mu(env(w,.25f),.055f);}
 return env(d,r);}
static V lit(V p,V n,V d,int m,F t,int rec){MT q=mater(p,n,m);F fp=t*FW;if(m==7&&n.z<.5f){F a=n3(v3(p.z*9,1,1))-.5f;n=nm(v3(n.x,n.y,n.z+.10f*a));}
 if(m==3||m==4||m==8||m==5){F k=m==5?.05f:.012f,sc=m==8?.35f:3.2f;F fa=ss(.6f/sc,.1f/sc,fp);if(fa>0)n=nm(ad(n,mu(v3(n3(mu(p,sc))-.5f,n3(ad(mu(p,sc),v3(9,3,1)))-.5f,n3(ad(mu(p,sc),v3(2,7,5)))-.5f),k*fa)));}
 if(m==2){F fa=ss(.03f,.004f,fp);n=nm(ad(n,mu(v3(n3(v3(p.x*60,p.y*4,p.z*60))-.5f,0,n3(v3(p.x*60+9,p.y*4,p.z*60))-.5f),.05f*fa)));}
 F eps=mx(fp*1.5f,1e-4f);V po=mad(p,n,eps*2);WITHREC=1;F ao=rec?aoc(p,n,mx(eps*3,.004f*(m>=7?300:m==2||m==11?4:80))):.7f;F sh=1,sl=1;F nk=dt(n,KD),nl=dt(n,KL);
 if(rec){if(nk>-.1f)sh=shadow(po,KD,eps*2,4.5f,600);if(nl>-.1f)sl=shadow(po,KL,eps*2,6.f,600);}
 V li=ad(ad(mu(v3(1.55f,1.62f,1.80f),mx(0,nk*.85f+.15f)*sh),mu(v3(1.30f,.70f,.37f),mx(0,nl*.9f+.1f)*sl)),mu(v3(.135f,.115f,.12f),(.55f+.45f*n.z)*ao));li=mu(li,1);
 V c=mu(mm(q.al,li),q.me>0?.10f:1.f);F nv=cl(-dt(n,d),0,1),fr=powf(1-nv,5);V r=refl(d,n);WITHREC=0;V e=rec&&q.ro<.4f?bounce(po,r,q.ro,mx(FW*2,.002f),1):env(r,q.ro);WITHREC=0;
 F oc=.25f+.75f*ao;V f=q.me>0?mixv(q.al,v3(1,1,1),fr):v3(q.f0+(1-q.f0)*fr*(1-q.ro*.8f),q.f0+(1-q.f0)*fr*(1-q.ro*.8f),q.f0+(1-q.f0)*fr*(1-q.ro*.8f));c=ad(c,mu(mm(e,f),oc));
 if(m==9)c=mu(c,.42f);if(m==11){V tg=v3(.15f,1,0);tg=nm(tg);F th=dt(tg,nm(sb(KD,d)));c=ad(c,mu(v3(.9f,.62f,.42f),.55f*powf(mx(0,1-th*th),30)*sh));F q_=(p.y+S)*95+2.2f*n3(v3(p.x*60,p.y*20+S*20,p.z*60));F sc=q_-floorf(q_);c=mu(c,.80f+.28f*sc*sc);}
 return c;}
static V diamond(V o,V d,F t,F pf){V p=mad(o,d,t),n=grad(p,.0006f);F nv=cl(-dt(n,d),0,1),fr=.17f+.83f*powf(1-nv,5);V c=mu(bounce(mad(p,n,.0015f),refl(d,n),.03f,pf,1),fr);F th=1-fr;V r=refr(d,n,1/2.42f);V tr=v3(1,.93f,.78f);V ab=v3(1,1,1);
 V q=mad(p,n,-.002f);for(int k=0;k<5;k++){F s=.001f;int m;for(int i=0;i<40;i++){V a=mad(q,r,s);V b=v3(a.x,a.y,a.z);F h;{WITHREC=0;V z=v3(b.x-SX,b.y,b.z-SZ);F rho=hypotf(z.x,z.y);F al=rho*.4226f+z.z*.9063f;F co=al<0?sqrtf(dt(z,z))-.018f:rho*.9063f-z.z*.4226f-.018f;F sq=mx(fabsf(z.x+z.y),fabsf(z.x-z.y))*.70711f-.115f;h=mx(co,mx(sq,z.z-.42f));}if(h>-.0004f)break;s+=mx(-h*.95f,.0005f);}(void)m;
  V a=mad(q,r,s);ab=mm(ab,v3(expf(-s*.15f),expf(-s*.30f),expf(-s*.75f)));V z=v3(a.x-SX,a.y,a.z-SZ);V nn;{F rho=hypotf(z.x,z.y)+1e-9f,al=rho*.4226f+z.z*.9063f;F co=al<0?sqrtf(dt(z,z))-.018f:rho*.9063f-z.z*.4226f-.018f;F u=fabsf(z.x+z.y)*.70711f-.115f,v=fabsf(z.x-z.y)*.70711f-.115f,w=z.z-.42f;if(co>=u&&co>=v&&co>=w)nn=al<0?nm(z):v3(z.x/rho*.9063f,z.y/rho*.9063f,-.4226f);else if(w>u&&w>v)nn=v3(0,0,1);else if(u>v)nn=mu(v3(1,1,0),z.x+z.y>0?.70711f:-.70711f);else nn=mu(v3(1,-1,0),z.x-z.y>0?.70711f:-.70711f);if(w>-.006f)
   {c=ad(c,mu(mm(ab,mm(v3(.75f,.52f,.26f),env(refl(r,nm(v3(.25f*sinf(a.x*60),.25f*sinf(a.y*60),1))),.35f))),th*.35f));th*=.65f;}}
  F ci_=dt(r,nn),k2=1-2.42f*2.42f*(1-ci_*ci_);if(k2>0){V o2=nm(mad(mu(r,2.42f),nn,-(2.42f*ci_-sqrtf(k2))));F f2=.17f+.83f*powf(1-sqrtf(k2),5);V e=bounce(mad(a,nn,.002f),o2,.04f,pf,k<2);c=ad(c,mu(mm(ab,e),th*(1-f2)*.95f));th*=f2;if(th<.04f)break;}
  r=refl(r,nn);q=mad(a,nn,-.0015f);}
 (void)tr;c=mu(c,1.5f);F hz=cl((p.z-SZ)/.45f,0,1);return ad(ad(c,mu(ab,th*.05f)),mu(v3(.42f,.27f,.12f),.10f+.25f*hz*hz+.35f*powf(1-nv,3)));}
static F rnz(F r,F fp){F s=0,a=.5f,f=.55f;for(int i=0;i<6;i++){F w=ss(.9f/f,.25f/f,fp);if(w<=0)break;s+=a*w*(n1(r*f,40+i)-.5f);f*=2.3f;a*=.82f;}return s;}
// far look: a disc of unresolved 45 degree walls = streaky circular highlight
static V recavg(V p,V d,F fp,int R){F X=p.x+R0,Y=p.y,r=hypotf(X,Y);V er=v3(X/r,Y/r,0),et=v3(-Y/r,X/r,0);F a=atan2f(Y,X)-SPIN;
 F wob=WARP*(.006f*sinf(a+1)+.0035f*sinf(2*a+2.f)+.0018f*sinf(5*a));V n0=nm(ad(v3(0,0,1),ad(mu(et,wob),mu(er,wob*.7f))));
 F nz=rnz(r,fp);F gr=ss(61.5f,62.5f,r)*ss(146.6f,146.f,r);for(int i=0;i<4;i++){F g=79.f+i*17.3f+3*h3(i,8,8);gr*=1-.80f*ss(.75f+fp,.35f,fabsf(r-g));}
 if(r<50.f){F q=.5f+.5f*X/50.f,w=0;(void)q;(void)w;F c0=cosf(SPIN),s0=sinf(SPIN);F u=(X*c0+Y*s0)/50.f,v=(-X*s0+Y*c0)/50.f;F tx=(u*.5f+.5f)*(LW-1),ty=(.5f-v*.5f)*(LW-1);int ix=cl(tx,0,LW-2),iy=cl(ty,0,LW-2);tx-=ix;ty-=iy;V c=v3(0,0,0);for(int b=0;b<4;b++){const u8*z=LAB+3*((iy+(b>>1))*LW+ix+(b&1));F k=((b&1)?tx:1-tx)*((b>>1)?ty:1-ty);c=ad(c,mu(v3(z[0]*(1/255.f),z[1]*(1/255.f),z[2]*(1/255.f)),k));}c=mm(c,c);
  V po=mad(p,v3(0,0,1),.3f);WITHREC=0;F sh=shadow(po,KD,.5f,4.5f,600),sl=shadow(po,KL,.5f,6,600);c=mm(c,ad(ad(mu(v3(1.5f,1.6f,1.8f),KD.z*sh),mu(v3(1.3f,.7f,.37f),KL.z*sl)),v3(.13f,.11f,.12f)));F fr=.035f+.6f*powf(1+dt(d,n0),5);return ad(c,mu(env(refl(d,n0),.28f),fr));}
 static const F PH[12]={-.80f,-.66f,-.50f,-.34f,-.19f,-.07f,.07f,.19f,.34f,.50f,.66f,.80f},PW[12]={.10f,.13f,.10f,.075f,.07f,.08f,.08f,.07f,.075f,.10f,.13f,.10f};
 V c=v3(0,0,0);F jt=.05f*nz;for(int i=0;i<12;i++){F ph=PH[i]+jt;V n=ad(mu(n0,cosf(ph)),mu(er,sinf(ph)));V rr=refl(d,n);if(rr.z<.02f)continue;F fr=.055f+.945f*powf(1-cl(-dt(n,d),0,1),5);c=ad(c,mu(env(rr,.11f),.62f*fr*PW[i]*mx(.15f,1+2.4f*nz)));}
 F fr=.045f+.955f*powf(1-cl(-dt(n0,d),0,1),5);V rf=R?env(refl(d,n0),.05f):bounce(mad(p,v3(0,0,1),.02f),refl(d,n0),.05f,mx(FW,.002f),1);
 WITHREC=0;F ao=.35f+.65f*aoc(p,v3(0,0,1),4.f);c=ad(mu(c,gr*1.05f*ao),mu(rf,fr*mix(.8f,.34f,gr)));return ad(c,mu(v3(.0045f,.004f,.0045f),ao));}
static int groove(V o,V d,F t0,F*T,F pf,int N){F t=t0;for(int i=0;i<N;i++){V p=mad(o,d,t);if(p.z>.0008f&&d.z>0)return 0;F h=p.z-gh(p.x,p.y);if(h<pf*t+2e-6f){*T=t;return 1;}t+=h*(d.z>0?.50f:.60f)+1e-6f;}*T=t;return d.z<0;}
static V gnrm(V p,F e){return nm(v3(gh(p.x-e,p.y)-gh(p.x+e,p.y),gh(p.x,p.y-e)-gh(p.x,p.y+e),2*e));}
static V gsh(V p,V d,F fp,int rec){F e=mx(.0005f,fp*.6f);V n=gnrm(p,e);F rr,s;rs(p.x,p.y,&rr,&s);
 F fa=ss(.006f,.0012f,fp);{F a=n1(p.z*1300+2*n1(s*9,5),11)-.5f,a2=n1(p.z*3300+n1(s*17,6),12)-.5f,b=n3(v3(p.x*300,s*60,p.z*300+5))-.5f,c=n3(v3(p.x*500,s*500,p.z*500))-.5f;F wl=ss(-.001f,-.004f,p.z);F sg=n.x>0?1:-1;n=nm(ad(n,v3(((.13f*a+.10f*a2)*wl*sg+.03f*b)*fa,.012f*c*fa,((-.13f*a-.10f*a2)*wl)*fa)));}
 V r=refl(d,n);F nv=cl(-dt(n,d),0,1),fr=.055f+.945f*powf(1-nv,5)*.33f;V po=mad(p,n,.0006f+fp*.3f);V L;F T;int m;
 F dep=cl(-p.z/.028f,0,1);
 if(r.z<.02f&&p.z>-.0004f&&0)L=v3(0,0,0);
 else{int hit=0;if(p.z<-.0006f||r.z<0)hit=groove(po,r,.0004f,&T,.002f,rec?26:14);
  if(hit){V q=mad(po,r,T);if(rec)L=gsh(q,r,fp+T*.02f,0);else L=mu(env(refl(r,gnrm(q,.001f)),.3f),.05f);}
  else{WITHREC=0;L=bounce(po,r,.24f+.05f*dep,.004f,rec);}}
 V c=mu(L,fr);F open=1-.72f*dep;F shd=1;if(rec){WITHREC=0;shd=.25f+.75f*aoc(p,v3(0,0,1),.012f);}
 // a little light scattered in the plastic itself, so form reads in the dark
 F k1=mx(0,dt(n,KD)),k2=mx(0,dt(n,KL));c=ad(c,mu(ad(ad(mu(v3(.030f,.031f,.036f),k1),mu(v3(.034f,.017f,.010f),k2)),v3(.0045f,.0042f,.005f)),open*shd));
 if(GL+GR_>0&&rec>=0){int g=(int)floorf(rr/PI_T+.5f);if(g==0){F l,rq,l2,r2;sig(0,s,&l,&rq);sig(0,s+.004f,&l2,&r2);F w=ss(.0005f,.005f,-p.z);F sl=n.x>0?(l2-l):(r2-rq);F wv=.35f+1.6f*ss(-.0012f,.0012f,sl);V col=n.x>0?v3(.05f,.95f,.70f):v3(1.f,.22f,.12f);c=ad(c,mu(col,(n.x>0?GL:GR_)*w*wv*(.05f+.34f*powf(1-nv,3)+.55f*expf(-(p.z+.003f)*(p.z+.003f)/.000006f))));}}
 return c;}
static V trace(V o,V d,F*zo){F tr=1e9;if(d.z<-1e-7f){tr=-o.z/d.z;V q=mad(o,d,tr);if(hypotf(q.x+R0,q.y)>150)tr=1e9;}F lim=mn(tr+(tr<3?.25f:0),2500),t=1e9;int m=0;WITHREC=0;
 int inside=o.z<0;F tg=1e9;V gc=v3(0,0,0);F fpg=0;int ghit=0;
 if((inside||tr<1e8f)){F t0=inside?0:tr;fpg=t0*FW/mx(.12f,-d.z)*.55f;if(fpg<PI_T*.55f){if(groove(o,d,t0,&tg,FW*.35f,inside||t0<.5f?170:70)){ghit=1;if(tg>8&&!inside)tg=tr;}else if(!inside&&tr<1e8f){tg=tr;}}else tg=tr;}
 int hit=march(o,d,0,mn(mn(lim,tg+1e-4f),2500),&t,&m,150,FW*.35f);
 if(hit&&t<tg){*zo=t;if(m==1)return diamond(o,d,t,mx(FW,.002f));V p=mad(o,d,t);return lit(p,grad(p,mx(t*FW,2e-4f)),d,m,t,1);}
 if(tg<1e8f){*zo=tg;V p=mad(o,d,tg);F fp=tg*FW;F f2=fpg>0||inside?mx(fpg,fp):fp;F w=ghit?1-ss(PI_T*.13f,PI_T*.50f,f2):0;F rr_=hypotf(p.x+R0,p.y);if(rr_>146||rr_<62)w=0;V c=v3(0,0,0);if(w>0)c=mu(gsh(p,d,fp,1),w);if(w<1){V q=mad(o,d,tr<1e8f?tr:tg);c=ad(c,mu(recavg(q,d,f2,0),1-w));}return c;}
 *zo=2500;V bg=env(d,.10f);F lb=mx(bg.x,mx(bg.y,bg.z));return mu(bg,1/(1+lb*.16f));}
static int EX=2;void setx(int n){EX=n;}
static inline F lum(const F*p){F l=.3f*p[0]+.6f*p[1]+.1f*p[2];return l/(l+.35f);}
static V vv(const F*c){return v3(c[0],c[1],c[2]);}
void frame(F*out,F*zb,int w,int h,F f,const F*g){V o=vv(g),a=vv(g+3),b=vv(g+6),fw=vv(g+9);g+=12;TM=g[0];S=g[1];SPIN=g[2];GL=g[3];SX=g[4];SZ=g[5];WARP=g[6];HAIR=g[7];BL=g[8];H1=g[9];H2=g[10];H3=g[11];GR_=g[12];FW=1/f;CO=o;
 WN=nm(v3(-.42f,.80f,.50f));WA=nm(v3(.80f,.42f,0));WB=nm(v3(WN.y*WA.z-WN.z*WA.y,WN.z*WA.x-WN.x*WA.z,WN.x*WA.y-WN.y*WA.x));LN=nm(v3(.88f,.18f,.42f));LA=nm(v3(-.18f,.88f,0));LB=nm(v3(LN.y*LA.z-LN.z*LA.y,LN.z*LA.x-LN.x*LA.z,LN.x*LA.y-LN.y*LA.x));KD=WN;KL=LN;
 for(int ps=0;ps<=(EX>0);ps++){u8*mk=0;if(ps){mk=calloc(w*h,1);for(int j=1;j<h-1;j++)for(int i=1;i<w-1;i++){int k=j*w+i;F l=lum(out+3*k),m=0;int nb[4]={k-1,k+1,k-w,k+w};for(int q=0;q<4;q++){F e=fabsf(lum(out+3*nb[q])-l);if(e>m)m=e;}mk[k]=m>.05f;}}
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){int k=j*w+i;if(ps&&!mk[k])continue;for(int e=0;e<(ps?EX:1);e++){static const F OX[4]={-.36f,.36f,-.14f,.14f},OY[4]={.14f,-.14f,-.36f,.36f};F ox=ps?OX[e]:0,oy=ps?OY[e]:0;F x=(i+.5f+ox-w*.5f)/f,y=(j+.5f+oy-h*.5f)/f;V d=nm(ad(fw,ad(mu(a,x),mu(b,y))));F z=1e3;V q=trace(o,d,&z);if(!ps){out[3*k]=q.x;out[3*k+1]=q.y;out[3*k+2]=q.z;zb[k]=z*dt(d,fw);}else{F n=e+1;F Q[3]={q.x,q.y,q.z};for(int m=0;m<3;m++){F u=mx(out[3*k+m],0),v=mx(Q[m],0);u=u/(1+u);v=v/(1+v);u=(u*n+v)/(n+1);out[3*k+m]=u/(1.0001f-u);}}}}free(mk);}}
