#include "v.h"
// ---- textures, float, mipmapped
typedef struct{F*m[12];int w,h,c,n,wrap;}Tx;static Tx X[8];
void settex(int id,const F*d,int w,int h,int c,int wrap){Tx*t=X+id;t->w=w;t->h=h;t->c=c;t->wrap=wrap;t->m[0]=(F*)d;int k=1;for(;k<9&&(h>>k)>=8;k++){int W=w>>k,H=h>>k;F*o=malloc((size_t)W*H*c*4);const F*p=t->m[k-1];int pw=w>>(k-1);for(int j=0;j<H;j++)for(int i=0;i<W;i++)for(int q=0;q<c;q++)o[((size_t)j*W+i)*c+q]=.25f*(p[((size_t)(2*j)*pw+2*i)*c+q]+p[((size_t)(2*j)*pw+2*i+1)*c+q]+p[((size_t)(2*j+1)*pw+2*i)*c+q]+p[((size_t)(2*j+1)*pw+2*i+1)*c+q]);t->m[k]=o;}t->n=k;}
static inline void tap1(const Tx*t,F u,F v,int k,F*o){int w=t->w>>k,h=t->h>>k,c=t->c;u=u*w-.5f;v=v*h-.5f;F fu=floorf(u),fv=floorf(v);int i=fu,j=fv;u-=fu;v-=fv;int i1=i+1,j1=j+1;if(t->wrap){i=((i%w)+w)%w;i1=((i1%w)+w)%w;}else{i=i<0?-1-i:i>=w?2*w-1-i:i;i1=i1<0?-1-i1:i1>=w?2*w-1-i1:i1;i=i<0?0:i>=w?w-1:i;i1=i1<0?0:i1>=w?w-1:i1;j=j<0?-1-j:j>=h?2*h-1-j:j;j1=j1<0?-1-j1:j1>=h?2*h-1-j1:j1;}j=j<0?0:j>=h?h-1:j;j1=j1<0?0:j1>=h?h-1:j1;
 const F*a=t->m[k]+((size_t)j*w+i)*c,*b=t->m[k]+((size_t)j*w+i1)*c,*d=t->m[k]+((size_t)j1*w+i)*c,*e=t->m[k]+((size_t)j1*w+i1)*c;F A=(1-u)*(1-v),B=u*(1-v),C=(1-u)*v,D=u*v;for(int q=0;q<c;q++)o[q]=a[q]*A+b[q]*B+d[q]*C+e[q]*D;}
static inline void tap(const Tx*t,F u,F v,F l,F*o){l=cl(l,0,t->n-1.01f);int k=l;l-=k;tap1(t,u,v,k,o);if(l>.04f){F q[4];tap1(t,u,v,k+1,q);for(int i=0;i<t->c;i++)o[i]+=(q[i]-o[i])*l;}}
static inline F tapq(const Tx*t,F u,F v,int k,int q){F o[4];tap1(t,u,v,cl(k,0,t->n-1),o);return o[q];}
enum{IR,SK,VE,SCN,R0,R1,R2};
static F PH=0,RP,BL,IN,PG,ETA,TM,FW,LG,AMB,KEYI,HAZE,SUNB,RL,SPK;
static V KL,KC,SKY; // key light direction (towards light), colour, sky fill
static V scn(F u,F v,F l){F o[3];tap(X+SCN,u,v,l,o);return v3(o[0],o[1],o[2]);}
static V env(V d,F l){F a=1/(1+fabsf(d.z)+1e-3f);F x=d.x*a,y=d.y*a;if(d.z>0){F r=1/(x*x+y*y+1e-4f);x*=r;y*=r;}V c=scn(.5f+x*.56f,.505f+y*.56f,l);if(PH>0){F o7[3];tap(X+7,.5f+x*.56f,.505f+y*.56f,l*.7f,o7);c=mixv(c,v3(o7[0],o7[1],o7[2]),PH);}c=v3(mn(c.x,2.4f),mn(c.y,1.6f),mn(c.z,1.f));F r=sqrtf(x*x+y*y);c=mixv(c,v3(.09f,.045f,.03f),ss(.75f,1.05f,r));return c;}
// ---- outer surface
#define CZ 6.59f
#define CR 7.8f
static inline F Ze(F x,F y){F r2=x*x+y*y,z;if(r2<100)z=12-sqrtf(144-r2);else{F r=sqrtf(r2);z=5.3668f+(r-10)*1.05f;}
 if(r2<44){F c=CZ-sqrtf(CR*CR-r2);F k=.12f,h=cl(.5f+.5f*(z-c)/k,0,1);z=mix(z,c,h)-k*h*(1-h);}return z;}
static inline void lid(F x,F y,F*u,F*l){ // signed distance outside upper / lower margin
 F a=x+.6f,q=a*a;F yu=-5.35f+q*.0215f+q*q*.000035f,yl=5.85f-q*.0205f-q*q*.00002f-.05f*x;F m=4.9f-q*.012f;yu+=(m-yu)*BL;yl+=(m-yl)*BL*.985f;F su=.043f*a*(1-BL)-.024f*a*BL,sl=-.041f*a*(1-BL)-.024f*a*BL;*u=(yu-y)/sqrtf(1+su*su);*l=(y-yl)/sqrtf(1+sl*sl);}
static inline F bumpk(F x,F y,int k){return tapq(X+SK,.5f+x/36,.5f+y/36,k,0);}
static inline F prof(F d,F w){F q=cl(d/w,0,1);return sqrtf(q*(2-q));}
static F Hz(F x,F y,int k,F bm){F u,l;lid(x,y,&u,&l);F z=Ze(x,y);F d=mx(u,l);if(d<=0)return z;F c=0;
 if(u>l){F ck=7.0f-2.5f*BL+.35f*sinf(x*.21f+1);F g=u-ck;z-=1.75f*prof(u,1.25f)+.10f*mn(u,6)*0+.55f*ss(1.5f,6,u);z+=(1-.75f*BL)*(.95f*expf(-g*g/(.35f*.35f))*0+.62f*expf(-sqrtf(g*g+.02f)/.42f)*ss(18,7,fabsf(x)));z-=2.6f*ss(-.2f,6.f,g)*(1-.55f*BL);z-=.10f*sinf(u*2.1f+.3f*x)*ss(1.5f,3,u)*ss(6.5f,5,u);}
 else{F g=l-3.3f-.02f*x*x*.3f;z-=1.45f*prof(l,1.15f)+.9f*ss(1,7,l);z+=.22f*expf(-g*g/.18f)+.18f*expf(-(l-6.2f+.06f*x)*(l-6.2f+.06f*x)/.25f)+.12f*expf(-(l-4.7f-.05f*x)*(l-4.7f-.05f*x)/.06f);z-=.9f*ss(5,11,l);}
 c=bm>0?bm*(bumpk(x,y,k)-.5f)*ss(.1f,1.4f,d):0;return z-c;}
// ---- iris
static inline F zb(F r){return 2.12f+.42f*cl((r-1.2f)/4.9f,0,1);}
#define IA .38f
static inline F at2(F y,F x){F ax=fabsf(x),ay=fabsf(y),a=mn(ax,ay)/(mx(ax,ay)+1e-12f),s=a*a,r=((-.0464964749f*s+.15931422f)*s-.327622764f)*s*a+a;if(ay>ax)r=1.57079637f-r;if(x<0)r=3.14159274f-r;return y<0?-r:r;}
static inline F ihz(F x,F y,int k){F r=sqrtf(x*x+y*y);F v=(r-RP)/(6.12f-RP);if(v<0)return 9;if(v>1)v=1;return zb(r)+IA*(1-tapq(X+IR,at2(y,x)/(2*PI),v,k,0));}
static V irisc(V o,V d,F t,V p){F r=sqrtf(p.x*p.x+p.y*p.y),v=cl((r-RP)/(6.12f-RP),0,1),th=at2(p.y,p.x)/(2*PI);F fp=t*FW/fabsf(d.z);F l=log2f(mx(fp/(2*PI*r/8192),1e-3f)*.62f);int k=cl(l+.5f,0,7);F c[4];tap(X+IR,th,v,l,c);
 F e=mx(fp*.8f,.0026f);F gx=(ihz(p.x+e,p.y,k)-ihz(p.x-e,p.y,k))/(2*e),gy=(ihz(p.x,p.y+e,k)-ihz(p.x,p.y-e,k))/(2*e);gx=cl(gx,-5,5);gy=cl(gy,-5,5);F fb=.5f;{F am=ss(.0060f,.0012f,fp);if(am>0){F a_=th*2*PI*3.4f,w_=3;F f1=n3(v3(a_*190+w_,v*34,w_)),f2=n3(v3(a_*430,v*60,w_+5));fb=.5f+am*((f1-.5f)*.9f+(f2-.5f)*.7f);F s_=(n3(v3(a_*190+w_+.35f,v*34,w_))-f1)*1.6f*am;gx+=-s_*p.y/r;gy+=s_*p.x/r;}}V n=nm(v3(gx,gy,-1));
 F h=c[0],x=cl(h*1.15f-.14f+(c[1]-.5f)*.34f+(fb-.5f)*.55f,0,1);V al=x<.45f?mixv(v3(.040f,.013f,.005f),v3(.33f,.125f,.026f),ss(0,.45f,x)):mixv(v3(.33f,.125f,.026f),v3(.82f,.46f,.150f),ss(.45f,1,x));
 F pz=ss(.42f,.22f,v);al=mm(al,mixv(v3(1,1,1),v3(1.12f,.76f,.50f),pz));F oz=ss(.52f,.95f,v);al=mm(al,mixv(v3(1,1,1),v3(.46f,.52f,.52f),oz));al=mu(al,1-.80f*ss(.84f,1,v));
 F pg=c[3];V pc=v<.06f?v3(.030f,.012f,.006f):v3(.10f,.035f,.012f);al=mixv(al,pc,cl(pg,0,1)*.92f);
 V L=nm(v3(KL.x*.72f,KL.y*.72f,KL.z));F nl=mx(0,dt(n,L));F sh=1;{F st=.035f;for(int i=1;i<=9;i++){F s=st*i*(1+.12f*i);F X_=p.x+L.x*s,Y_=p.y+L.y*s,Z_=p.z+L.z*s;F q=Z_-ihz(X_,Y_,k+1);if(q>4)break;if(q>0)sh=mn(sh,1-ss(0,.10f,q));}}
 F ca=.62f+.95f*ss(-.9f,.9f,-(p.x*KL.x+p.y*KL.y)/(6*.74f));V key=mu(KC,KEYI*ca*(nl*(.12f+.88f*sh)*.85f+.12f));V amb=mu(SKY,AMB*(.25f+.75f*c[2]));V col=mm(al,ad(mu(key,.35f+.65f*c[2]),amb));
 V H=nm(sb(L,d));F s=ggx(mx(0,dt(n,H)),.42f)*nl*sh*.014f;col=ad(col,mu(KC,KEYI*s*ca));(void)o;return col;}
// ---- inside of the eye
static const V CC={0,0,12};
#define RR 11.2f
static F TX_=0,TY_=0;
static V lensg(F x,F y,F s,F ph,V d){F r=sqrtf(x*x+y*y)+1e-4f;if(r>4.7f)return v3(0,0,0);F a=at2(y*s,x)-PI/6;F k=floorf(a/(2*PI/3)+.5f);F b=a-k*(2*PI/3);F bx=r*cosf(b),by=r*sinf(b);
 F co=by/(.42f*bx+.55f);F A=n3(v3(co*70+k*31,ph,2)),B=n3(v3(co*210+k*77,ph,r*.6f)),C=n3(v3(co*22+k*13,ph,5));F g=.35f*A*A*A+.5f*B*B*B*B+.10f*C;F ang=fabsf(b);F ds=r*sinf(PI/3-ang);F su=expf(-(ds/.035f)*(ds/.035f))+.35f*expf(-(ds/.16f)*(ds/.16f));
 F hl=.25f+1.5f*powf(.5f+.5f*cosf(a+k*1.7f-TM*.9f+r*.5f),6);F e=ss(4.7f,3.6f,r);(void)d;return mu(v3(1.f,.70f,.40f),(g*hl*ss(0,.8f,r)+su*.55f)*e);}
static V interior(V o,V d,F bias){V add=v3(0,0,0);
 F zb_=7.05f-(o.x*o.x+o.y*o.y)/13;
 if(o.z<zb_&&LG>-1){ // still in front of / inside the lens
  F t=(2.95f-o.z)/d.z;if(t>0){V p=mad(o,d,t);F r2=p.x*p.x+p.y*p.y;t=(2.95f+r2/21-o.z)/d.z;p=mad(o,d,t);add=ad(add,mu(lensg(p.x,p.y,1,1,d),LG*ss(0,.5f,t)));V n=nm(v3(p.x/10.5f,p.y/10.5f,-1));d=refr(d,n,1/1.10f);o=p;}
  t=(7.05f-o.z)/d.z;V p=mad(o,d,t);F r2=p.x*p.x+p.y*p.y;t=(7.05f-mn(r2,30)/13-o.z)/d.z;p=mad(o,d,t);
  if(t>0){for(int q=1;q<3;q++){V m=mad(o,d,t*q/3.f);F z=(m.z-2.95f)/4.1f;if(z>.05f)add=ad(add,mu(lensg(m.x*1.2f,m.y*1.2f,q==1?1:-1,3+q*4,d),LG*.38f*ss(.1f,.8f,t*q/3)));}
   add=ad(add,mu(lensg(p.x,p.y,-1,9,d),LG*.9f*ss(0,.8f,t)));V n=nm(v3(-p.x/6.5f,-p.y/6.5f,-1));d=refr(d,n,1.10f);o=p;bias+=3.2f*ss(0,2.2f,t);}}
 V oc=sb(o,CC);F b=dt(oc,d),q=dt(oc,oc)-RR*RR,t=-b+sqrtf(mx(0,b*b-q));V p=mad(oc,d,t);F r=sqrtf(p.x*p.x+p.y*p.y)+1e-9f;F ang=at2(r,p.z);F s=ang*RR/r;F x=p.x*s-TX_,y=p.y*s-TY_;V N=mu(p,-1/RR);
 F fp=t*FW/mx(.12f,-dt(d,N))*.75f;F c[4]={0,0,0,0},gx=0,gy=0;F W[3];F R_=mx(fabsf(x),fabsf(y));F w2=ss(.56f,.42f,R_)*ss(.0009f,.00035f,fp),w1=ss(3.45f,2.8f,R_)*ss(.0052f,.0024f,fp);W[2]=w2;W[1]=(1-w2)*w1;W[0]=(1-w2)*(1-w1);static const F EX[3]={16,3.6f,.60f};
 for(int i=0;i<3;i++){if(W[i]<.004f)continue;F E=1/(2*EX[i]),u=.5f+x*E,v=.5f+y*E;if(u<0)u=-u;if(u>1)u=2-u;if(v<0)v=-v;if(v>1)v=2-v;F l=log2f(mx(1e-3f,fp*4096*E))+bias;F q4[4];tap(X+R0+i,u,v,l,q4);for(int m=0;m<4;m++)c[m]+=W[i]*q4[m];int k=cl(l+.5f,0,8);F e=(1<<k)/4096.f;F g=W[i]/(2*e*2*EX[i]);gx+=g*(tapq(X+R0+i,u+e,v,k,3)-tapq(X+R0+i,u-e,v,k,3));gy+=g*(tapq(X+R0+i,u,v+e,k,3)-tapq(X+R0+i,u,v-e,k,3));}
 V n=nm(ad(N,v3(cl(gx,-2,2)*-.7f,cl(gy,-2,2)*-.7f,0)));V P=ad(p,CC);V Lp=v3(-4.5f,-5.5f,7);V L=sb(Lp,P);F L2=dt(L,L);L=nm(L);F nl=mx(0,dt(n,L)*.75f+.25f);
 F vg=mix(1,.10f,ss(.35f,1.75f,ang));V al=v3(c[0]*1.12f,c[1]*.82f,c[2]*.72f);V col=mu(al,(nl*1.15f*60/(L2+30)+.18f)*vg*RL);V v=mu(d,-1);V H=nm(ad(L,v));F sp=ggx(mx(0,dt(n,H)),.30f)*.030f+ggx(mx(0,dt(n,nm(ad(v,nm(sb(v3(1.5f,-1,3),P)))))),.42f)*.012f;col=ad(col,mu(v3(1,.86f,.66f),sp*SPK*RL*vg));
 if(PG>0){F fx=x+1.0f,fy=y+.9f;F u=.5f-fx/10.4f,w=.47f-fy/10.4f;F rr=sqrtf(fx*fx+fy*fy);F m=ss(5.1f,4.5f,rr);V s_=scn(u,w,log2f(mx(1,fp*2048/10.4f))+1.0f+bias*.6f);s_=v3(mn(s_.x,5),mn(s_.y,4),mn(s_.z,3));F lu=.4f*al.x+.6f*al.y+.35f;F vv=.45f+1.1f*cl(al.y*4.5f,0,1);col=mixv(col,mu(col,.22f),PG*.8f);col=ad(col,mu(mm(s_,v3(1.05f,.92f,.80f)),m*PG*vv*lu*1.25f));}
 col=ad(mu(col,1-HAZE*.25f),mu(v3(.42f,.12f,.035f),HAZE*.22f*vg*RL));return ad(mu(col,IN),add);}
static V eyeball(V o,V d,F t,V p,F du,F dl,F*z){F r=sqrtf(p.x*p.x+p.y*p.y);F e=.012f;V n=nm(v3((Ze(p.x+e,p.y)-Ze(p.x-e,p.y))/(2*e),(Ze(p.x,p.y+e)-Ze(p.x,p.y-e))/(2*e),-1));
 F ed=mn(-du,-dl);F men=ss(.42f,.0f,ed);V nw=n;if(men>0){F s=-du<-dl?1:-1;nw=nm(ad(n,v3(0,s*men*1.3f,0)));}
 F jx=n3(v3(p.x*1.7f,p.y*1.7f,1))-.5f,jy=n3(v3(p.x*1.7f,p.y*1.7f,7))-.5f;F sw=ss(5.6f,7.5f,r);nw=nm(ad(nw,v3(jx*(.02f+.10f*sw),jy*(.02f+.10f*sw),0)));V R=refl(d,nw);F nv=mx(.02f,-dt(d,nw));F fr=.026f+.974f*powf(1-nv,5);V rf=env(R,1.2f+1.5f*sw);F ls=mx(0,dt(R,KL));rf=ad(rf,mu(v3(1,.86f,.66f),SUNB*(70*powf(ls,2600)+2.2f*powf(ls,120))));F ao=.30f+.70f*ss(.1f,3.2f,-du);ao*=.55f+.45f*ss(0,1.2f,-dl);
 V c=v3(0,0,0);F lim=ss(5.45f,6.45f,r+.10f*(n3(v3(p.x*2,p.y*2,3))-.5f));
 if(lim<1){F ee=mix(1,1/1.376f,ETA);V di=refr(d,n,ee);*z=t;F t0=(2.10f-p.z)/di.z,t1=(3.02f-p.z)/di.z;if(t0<0)t0=0;F pt=t0;int hit=0;F pd=1,te=t0;int k=cl(log2f(mx((t+t0)*FW/.0032f,1))+.3f,0,6);for(int i=0;i<=34;i++){te=t0+(t1-t0)*i/34.f;V q=mad(p,di,te);F D=ihz(q.x,q.y,k)-q.z;if(D<0){F lo=pt,hi=te;for(int j=0;j<5;j++){F m=(lo+hi)*.5f;V w=mad(p,di,m);if(ihz(w.x,w.y,k)-w.z<0)hi=m;else lo=m;}te=hi;hit=1;break;}pt=te;pd=D;}(void)pd;
  if(hit)c=irisc(p,di,t+te,mad(p,di,te));else c=interior(p,di,0);c=mu(c,mix(1,ao,.75f));}
 if(lim>0){F ve=tapq(X+VE,.5f+p.x/36,.5f+p.y/36,(int)cl(log2f(t*FW*3072/36),0,5),0);V al=mixv(v3(.74f,.66f,.585f),v3(.52f,.085f,.055f),cl(ve*.62f,0,.75f));al=mm(al,mixv(v3(1,1,1),v3(1.04f,.86f,.80f),ss(8,13,fabsf(p.x))));al=mixv(al,v3(.16f,.105f,.085f),ss(7.0f,5.9f,r)*.85f);F nl=dt(n,KL);V D=v3(mx(0,nl*.8f+.2f),mx(0,nl*.85f+.15f),mx(0,nl*.9f+.1f));V s=mm(al,ad(mu(mm(KC,D),KEYI*.62f),mu(SKY,AMB*.8f)));s=mm(s,mixv(v3(.42f,.24f,.18f),v3(1,1,1),ao));c=mixv(c,s,lim);}
 F ef=ss(.05f,1.2f,-du);c=ad(c,mu(rf,(fr+.022f*(1-sw)+.05f*PH*(1-sw))*(.25f+.75f*ef)*cl(ETA*1.4f,0,1)*(1+1.2f*men)));*z=t;return c;}
static V skin(V o,V d,F t,V p,F du,F dl){F D=mx(du,dl);F fp=t*FW;int k=cl(log2f(fp*3072/36)+.2f,0,6);F e=mx(.012f,fp*.8f),E=.22f;const F B=.12f;
 V n=nm(v3((Hz(p.x+e,p.y,k,B)-Hz(p.x-e,p.y,k,B))/(2*e),(Hz(p.x,p.y+e,k,B)-Hz(p.x,p.y-e,k,B))/(2*e),-1)),ns=nm(v3((Hz(p.x+E,p.y,3,.03f)-Hz(p.x-E,p.y,3,.03f))/(2*E),(Hz(p.x,p.y+E,3,.03f)-Hz(p.x,p.y-E,3,.03f))/(2*E),-1));
 F s[4];tap(X+SK,.5f+p.x/36,.5f+p.y/36,k,s);V al=v3(.60f,.355f,.255f);al=mu(al,.82f+.36f*s[1]);F red=ss(3.2f,.3f,D)*.6f+.5f*ss(.45f,.75f,n3(v3(p.x*.35f,p.y*.35f,4)));al=mm(al,mixv(v3(1,1,1),v3(1.02f,.80f,.76f),red));al=mm(al,mixv(v3(1,1,1),v3(.55f,.42f,.34f),s[2]*.6f));al=mm(al,mixv(v3(1,1,1),v3(.72f,.55f,.48f),s[3]*.6f));al=mu(al,1-.35f*ss(.45f,.20f,s[0]));
 F wt=ss(.95f,.35f,D);al=mixv(al,v3(.58f,.33f,.27f),wt*.7f);
 F ck=7.0f-2.5f*BL+.35f*sinf(p.x*.21f+1);F ao=1;if(du>dl){F g=du-ck;ao=1-(1-.7f*BL)*.70f*expf(-g*g/.22f)*ss(18,8,fabsf(p.x));}else ao=1-.25f*expf(-(dl-3.3f)*(dl-3.3f)/.4f);
 F nl=dt(n,KL),nr=dt(ns,KL);V D3=v3(mx(0,mix(nl,nr,.62f)*.80f+.20f),mx(0,mix(nl,nr,.35f)*.87f+.13f),mx(0,mix(nl,nr,.2f)*.91f+.09f));V c=mm(al,mu(mm(KC,D3),KEYI*.80f));F up=.5f-.5f*n.y;c=ad(c,mm(al,mu(ad(mu(SKY,up),mu(v3(.36f,.25f,.19f),1-up)),AMB)));c=mm(c,mixv(v3(.40f,.20f,.14f),v3(1,1,1),ao));
 V v=mu(d,-1),H=nm(ad(KL,v));F nh=mx(0,dt(n,H)),nv=mx(.1f,dt(n,v));F sp=(ggx(nh,.36f)*.65f+ggx(nh,.55f)*.6f)*mx(0,nl)*.028f/(nv)*(.6f+.6f*s[0])*ao;c=ad(c,mu(KC,KEYI*sp));if(wt>0){V R=refl(d,n);F fr=.03f+.97f*powf(1-nv,5);c=ad(c,mu(env(R,3.f),wt*fr*.9f));c=ad(c,mu(KC,KEYI*wt*ggx(nh,.22f)*mx(0,nl)*.02f));}(void)o;return c;}
static V trace(V o,V d,F*z){
 if(o.z>=Ze(o.x,o.y)||o.x*o.x+o.y*o.y>400){ // already behind the cornea
  if(o.z<3.05f){F t0=mx(0,(2.10f-o.z)/d.z),t1=(3.02f-o.z)/d.z;int hit=0;F pt=t0,te=t0;int k=cl(log2f(mx((t0+.1f)*FW/.0032f,1)),0,6);if(d.z>.02f)for(int i=0;i<=44;i++){te=t0+(t1-t0)*i/44.f;V q=mad(o,d,te);F D=ihz(q.x,q.y,k)-q.z;if(D<0&&i>0){F lo=pt,hi=te;for(int j=0;j<6;j++){F m=(lo+hi)*.5f;V w=mad(o,d,m);if(ihz(w.x,w.y,k)-w.z<0)hi=m;else lo=m;}te=hi;hit=1;break;}pt=te;}
   if(hit){*z=te;return irisc(o,d,te,mad(o,d,te));}}
  *z=20;return interior(o,d,0);}
 F t=mx(0,(-6.5f-o.z)/d.z),pt=t;V p=mad(o,d,t);int hit=0;for(int i=0;i<110;i++){p=mad(o,d,t);F D=Hz(p.x,p.y,3,0)-p.z;if(D<.0015f){hit=1;if(D<0){F lo=pt,hi=t;for(int j=0;j<9;j++){F m=(lo+hi)*.5f;V w=mad(o,d,m);if(Hz(w.x,w.y,3,0)-w.z<0)hi=m;else lo=m;}t=(lo+hi)*.5f;p=mad(o,d,t);}break;}pt=t;t+=mx(D*.42f/d.z,.002f);if(t>90)break;}
 *z=t;if(!hit)return v3(.1f,.05f,.03f);F u,l;lid(p.x,p.y,&u,&l);if(mx(u,l)>0)return skin(o,d,t,p,u,l);return eyeball(o,d,t,p,u,l,z);}
static int EX=2;void setx(int n){EX=n;}
static inline F lum(const F*p){F l=.3f*p[0]+.6f*p[1]+.1f*p[2];return l/(l+.35f);}
void outer(F x,F y,F b,F*o){F s=BL;BL=b;lid(x,y,o,o+1);o[2]=Hz(x,y,3,0);o[3]=Ze(x,y);BL=s;}
void frame(F*out,F*zbuf,int w,int h,F f,const F*c){V o=v3(c[0],c[1],c[2]);TM=c[6];RP=c[7];BL=c[8];IN=c[9];PG=c[10];ETA=c[11];LG=c[12];AMB=c[13];KEYI=c[14];HAZE=c[15];SUNB=c[16];RL=c[17];SPK=c[18];TX_=c[19];TY_=c[20];PH=c[21];FW=1/f;KL=nm(v3(-.50f,-.56f,-.66f));KC=v3(1.f,.80f,.60f);SKY=v3(.50f,.46f,.56f);
 V fw=nm(v3(c[3],c[4],1)),rt=nm(v3(fw.z,0,-fw.x)),dn=v3(fw.y*rt.z-fw.z*rt.y,fw.z*rt.x-fw.x*rt.z,fw.x*rt.y-fw.y*rt.x);F cr=cosf(c[5]),sr=sinf(c[5]);V a=ad(mu(rt,cr),mu(dn,sr)),b=ad(mu(rt,-sr),mu(dn,cr));
 for(int ps=0;ps<=(EX>0);ps++){u8*mk=0;if(ps){mk=calloc(w*h,1);for(int j=1;j<h-1;j++)for(int i=1;i<w-1;i++){int k=j*w+i;F l=lum(out+3*k),m=0;int nb[4]={k-1,k+1,k-w,k+w};for(int q=0;q<4;q++){F e=fabsf(lum(out+3*nb[q])-l);if(e>m)m=e;}mk[k]=m>.05f;}}
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){int k=j*w+i;if(ps&&!mk[k])continue;for(int e=0;e<(ps?EX:1);e++){F ox=ps?(e?.36f:-.36f):0,oy=ps?(e?-.22f:.22f):0;F x=(i+.5f+ox-w*.5f)/f,y=(j+.5f+oy-h*.5f)/f;V d=nm(ad(fw,ad(mu(a,x),mu(b,y))));F z;V q=trace(o,d,&z);if(!ps){out[3*k]=q.x;out[3*k+1]=q.y;out[3*k+2]=q.z;zbuf[k]=z*dt(d,fw);}else{F n=e+1;F Q[3]={q.x,q.y,q.z};for(int m=0;m<3;m++){F u=out[3*k+m],v=mx(Q[m],0);u=u/(1+u);v=v/(1+v);u=(u*n+v)/(n+1);out[3*k+m]=u/(1.0001f-u);}}}}free(mk);}}
// anti-aliased tapered hairs: per point screen x,y,radius px,depth ; blended over
void hairs(F*o,const F*zb,int w,int h,const F*p,const int*cnt,const F*col,int n){F*cv=calloc(w*h,4);int off=0;for(int q=0;q<n;q++){const F*P=p+4*off;int m=cnt[q];off+=m;int X0=w,X1=-1,Y0=h,Y1=-1;for(int s=0;s+1<m;s++){const F*a=P+4*s,*b=a+4;if(a[3]<.05f||b[3]<.05f)continue;F R=mx(a[2],b[2])+1;int x0=mx(0,floorf(mn(a[0],b[0])-R)),x1=mn(w-1,ceilf(mx(a[0],b[0])+R)),y0=mx(0,floorf(mn(a[1],b[1])-R)),y1=mn(h-1,ceilf(mx(a[1],b[1])+R));if(x0>x1||y0>y1)continue;if(x0<X0)X0=x0;if(x1>X1)X1=x1;if(y0<Y0)Y0=y0;if(y1>Y1)Y1=y1;F dx=b[0]-a[0],dy=b[1]-a[1],L=dx*dx+dy*dy+1e-6f;for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){F t=cl(((x+.5f-a[0])*dx+(y+.5f-a[1])*dy)/L,0,1);F ex=x+.5f-a[0]-dx*t,ey=y+.5f-a[1]-dy*t;F r=mix(a[2],b[2],t),z=mix(a[3],b[3],t);if(zb[y*w+x]<z-.25f)continue;F ds=sqrtf(ex*ex+ey*ey);F c=r<.6f?r/.6f*cl(1.1f-ds,0,1):cl(r+.5f-ds,0,1);F*k=cv+y*w+x;if(c>*k)*k=c;}}
 const F*C=col+4*q;for(int y=Y0;y<=Y1;y++)for(int x=X0;x<=X1;x++){F c=cv[y*w+x];if(c>0){cv[y*w+x]=0;c*=C[3];F*O=o+3*(y*w+x);for(int m=0;m<3;m++)O[m]=O[m]*(1-c)+C[m]*c;}}}free(cv);}
