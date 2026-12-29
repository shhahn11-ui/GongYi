#include "v.h"
// phone on a table, mm. origin = one red light of the screen (rind of the lemon slice). z=0 light layer, z=GT glass top. camera looks +y / down
#define P_ .055f
#define GT .70f
static const F*MP[12];static int MW[12],MH[12],NM_;static F OX,OY;/* screen centre in world */static int I0,J0;
void setimg(int k,const F*p,int w,int h){MP[k]=p;MW[k]=w;MH[k]=h;if(k+1>NM_)NM_=k+1;}
void setorg(F x,F y,int i,int j){OX=x;OY=y;I0=i;J0=j;}
static F FW,TM,AMP,NG,ROOM,RIN,MESHZ,HERO;
static inline F mxx(V a){return mx(a.x,mx(a.y,a.z));}
static inline F smn(F a,F b,F k){F h=mx(k-fabsf(a-b),0)/k;return mn(a,b)-h*h*k*.25f;}
static V tx1(int k,F x,F y){x=x/(1<<k)-.5f;y=y/(1<<k)-.5f;int w=MW[k],h=MH[k];F fx=floorf(x),fy=floorf(y);int i=fx,j=fy;x-=fx;y-=fy;V c=v3(0,0,0);for(int b=0;b<4;b++){int a=i+(b&1),e=j+(b>>1);if(a<0||e<0||a>=w||e>=h)continue;const F*p=MP[k]+3*(e*w+a);F q=((b&1)?x:1-x)*((b>>1)?y:1-y);c=ad(c,mu(v3(p[0],p[1],p[2]),q));}return c;}
static V img(F u,F v,F fpx){/* lattice coords */F x=I0+u+.5f,y=J0-v+.5f;F l=cl(log2f(mx(fpx,1)),0,NM_-1.01f);int k=l;return mixv(tx1(k,x,y),tx1(k+1,x,y),l-k);}
static inline V tex(int i,int j){int a=I0+i,b=J0-j;if(a<0||b<0||a>=MW[0]||b>=MH[0])return v3(0,0,0);const F*p=MP[0]+3*(b*MW[0]+a);return v3(p[0],p[1],p[2]);}
// nearest light: signed distance (mm), kind 0 R 1 G 2 B, cell
#define RR .0172f
#define RB .0196f
static F lamp(F x,F y,int*K,int*I,int*J,V*loc){F u=x/P_,v=y/P_;int i=(int)floorf(u+.5f),j=(int)floorf(v+.5f);F a=(u-i)*P_,b=(v-j)*P_;int B=(i+j)&1;F r=B?RB:RR;F s=(sqrtf(a*a+9e-6f)+sqrtf(b*b+9e-6f)-r-.0012f)*.7071f;
 int i2=(int)floorf(u),j2=(int)floorf(v);F c=(u-i2-.5f)*P_,d=(v-j2-.5f)*P_;F q=((i2+j2)&1)?1:-1;F p=(c+q*d)*.7071f,w=(c-q*d)*.7071f;F e=sqrtf(p*p/(.0128f*.0128f)+w*w/(.0098f*.0098f));F s2=(e-1)*.0110f;
 if(s<s2){*K=B?2:0;*I=i;*J=j;*loc=v3(a,b,0);return s;}*K=1;*I=i2;*J=j2;*loc=v3(c,d,0);return s2;}
static const F FR=.094f,FG=.130f,FB=.121f;
static V lampcol(int k,int i,int j){V c=tex(i,j);F g=k==0?c.x/FR:k==1?c.y/FG:c.z/FB;g*=.94f+.12f*h3(i,j,k);return k==0?v3(g,g*.018f,g*.004f):k==1?v3(g*.05f,g,g*.03f):v3(g*.03f,g*.055f,g*1.15f);}
static V KD,KL,WN,WA,WB,LN,LA,LB;
static inline F bxs(V d,V n,V a,V b,F u0,F v0,F hu,F hv,F r){F z=dt(d,n);if(z<.02f)return 0;F u=dt(d,a)/z-u0,v=dt(d,b)/z-v0;return ss(hu+r,hu-r,fabsf(u))*ss(hv+r,hv-r,fabsf(v))*ss(.02f,.2f,z)*(hu/(hu+.5f*r))*(hv/(hv+.5f*r));}
static V env(V d,F r){F e=.02f+.9f*r*r+.25f*r;V c=mixv(v3(.020f,.017f,.020f),v3(.040f,.040f,.055f),ss(-.2f,.9f,d.z));if(d.z<0)c=mixv(c,v3(.020f,.012f,.008f),ss(0,-.25f,d.z));
 F w=0;for(int i=0;i<2;i++)for(int j=0;j<2;j++)w+=bxs(d,WN,WA,WB,(i-.5f)*.56f,(j-.5f)*.50f,.255f,.225f,e);c=ad(c,mu(v3(3.6f,4.6f,6.6f),mn(w,1.1f)));
 c=ad(c,mu(v3(13.f,6.6f,3.0f),bxs(d,LN,LA,LB,0,0,.17f,.24f,e)));
 {F az=atan2f(d.x,d.y),el=d.z;F k=.034f+e*.8f;for(int i=0;i<15;i++){F a=-1.35f+i*.20f+.08f*h3(i,5,5),z=.02f+.20f*h3(i,6,5);F da=az-a,dz=el-z;F q=da*da+dz*dz;if(q>k*k*9)continue;F g=ss(k,k*.72f,sqrtf(q))*(.034f*.034f)/(k*k);V cc=i%3==0?v3(1.f,.42f,.25f):i%3==1?v3(1.f,.72f,.36f):v3(.45f,.75f,1.f);c=ad(c,mu(cc,g*2.2f));}}
 return c;}
// ---- the light layer. ray (inside glass) from o along d
static V screen_(V o,V d,F fp0,F tb,F*zt){F t=-o.z/d.z;V p=mad(o,d,t);F fp=(tb+t)*FW/mx(.25f,-d.z);*zt=t;F ex=fabsf(p.x-OX)-(33.99f-8.f),ey=fabsf(p.y-OY)-(73.48f-8.f);F e=hypotf(mx(ex,0),mx(ey,0))+mn(mx(ex,ey),0)-8.f;
 F on=ss(.03f+fp,-.03f,e);{F q=hypotf(p.x-OX,p.y-OY-69.5f)-1.7f;on*=ss(-.05f-fp,.05f,q);if(q<.1f)return v3(.004f,.005f,.009f);}
 if(e>.1f+fp)return v3(.0008f,.0008f,.0009f);
 F w=ss(P_*.28f,P_*.13f,fp);V c=v3(0,0,0);if(w<1)c=img(p.x/P_,p.y/P_,fp/P_);
 if(w>0){V m=v3(0,0,0);int k,i,j;V l;F A=AMP;F fa=fp*.6f+1e-6f;
  // touch-sensor mesh, above
  F mz=.0075f;F tm=(mz-o.z)/d.z;F cov=0;V mc=v3(0,0,0);
  if(tm>0){V q=mad(o,d,tm);F a=(q.x+q.y)/P_,b=(q.x-q.y)/P_;F da=(a-floorf(a)-.5f)*P_*.7071f,db=(b-floorf(b)-.5f)*P_*.7071f;F hw=.00165f;F sa=fabsf(da)-hw,sb_=fabsf(db)-hw;F s=mn(sa,sb_);cov=ss(fa,-fa,s);
   if(cov>0){F u=(sa<sb_?da:db)/hw;u=cl(u,-1,1);V n=sa<sb_?v3(.7071f*u,.7071f*u,0):v3(.7071f*u,-.7071f*u,0);n.z=.55f;n=nm(n);int kk,ii,jj;V ll;/* lit from the lamp on that side */V s2=ad(q,v3(n.x*.012f,n.y*.012f,0));lamp(s2.x,s2.y,&kk,&ii,&jj,&ll);V lc=lampcol(kk,ii,jj);F g=.055f*fabsf(u)*fabsf(u)*(.8f+.4f*n3(mu(q,900)));mc=mu(lc,g*A);V rr=refl(d,n);mc=ad(mc,mu(env(rr,.35f),RIN*.10f));mc=ad(mc,mu(v3(.020f,.023f,.030f),RIN*(.5f+.5f*n.z)));}}
  if(cov<.999f){F s=lamp(p.x,p.y,&k,&i,&j,&l);V lc=lampcol(k,i,j);F lum_=mxx(lc);F dep=.0030f;V sl=v3(d.x/-d.z*dep,d.y/-d.z*dep,0);int k2,i2,j2;V l2;F sb2=lamp(p.x+sl.x,p.y+sl.y,&k2,&i2,&j2,&l2);
   // bank between lamps
   V bk;{F g=0;V sum=v3(0,0,0);(void)g;for(int q=0;q<9;q++){int ci=(int)floorf(p.x/P_+.5f)+q%3-1,cj=(int)floorf(p.y/P_+.5f)+q/3-1;F ax=p.x-ci*P_,ay=p.y-cj*P_;F r2=ax*ax+ay*ay;sum=ad(sum,mu(lampcol((ci+cj)&1?2:0,ci,cj),.0036f*expf(-r2/.00042f)));ax-=.5f*P_;ay-=.5f*P_;r2=ax*ax+ay*ay;sum=ad(sum,mu(lampcol(1,ci,cj),.0036f*expf(-r2/.00034f)));}
    F tr=0;{F x=p.x/P_*3.f,y=p.y/P_;F a=fabsf(x-floorf(x)-.5f),b=y*2+.25f;b=fabsf(b-floorf(b)-.5f);tr=mx(ss(.13f+fp*40,.10f,a),ss(.09f+fp*30,.06f,b)*.8f);F qx=x*.5f,qy=y*1.f;F pd=mx(fabsf(qx-floorf(qx)-.5f)-.18f,fabsf(qy-floorf(qy)-.5f)-.12f);tr=mx(tr,.9f*ss(.03f,0,pd));}
    F nz=.85f+.3f*n3(v3(p.x*700,p.y*700,3));bk=mu(sum,A*(.55f+.75f*tr)*nz);bk=ad(bk,mu(ad(v3(.0035f,.0040f,.0055f),mu(v3(.016f,.019f,.025f),tr)),RIN*nz));
    V n=nm(v3((n3(mu(p,60))-.5f)*.05f,(n3(ad(mu(p,60),v3(5,2,9)))-.5f)*.05f,1));bk=ad(bk,mu(env(refl(d,n),.12f),.012f*RIN));}
   // inside of a lamp
   V in;{F inb=ss(fa,-fa,sb2+.0010f);F ed=cl(-sb2/.006f,0,1);F tx=1;if(fp<.0006f){F f=ss(.0006f,.00012f,fp);tx=1+f*(.20f*(n3(v3(p.x*2600,p.y*2600,1))-.5f)+.16f*(n3(v3(p.x*9000,p.y*9000,2))-.5f)+.12f*(n3(v3(p.x*40000,p.y*40000,2))-.5f));}
    V em=mu(lc,A*(.86f+.14f*ed)*tx);V off=ad(mu(v3(.030f,.034f,.045f),RIN*(.6f+.4f*ed)),mu(env(refl(d,v3(0,0,1)),.30f),.010f*RIN));em=ad(em,off);V wall=ad(mu(lc,A*.36f),mu(v3(.012f,.014f,.018f),RIN));in=mixv(wall,em,inb);(void)lum_;}
   F iw=ss(fa,-fa,s);V rim=mu(lc,A*.16f*expf(-mx(s,0)/.0011f));m=mixv(ad(bk,rim),in,iw);}
  m=mixv(m,mc,cov);c=ad(mu(c,(1-w)*powf(mn(AMP,1),.5f)),mu(m,w));}
 return mu(c,on);}
// ---- water drops on the glass
static F DR[64][4];static int ND;void setdrops(const F*p,int n){ND=n;memcpy(DR,p,n*16);}
static int drops(V o,V d,F tmx,F*T,V*n){int h=0;F tg=(GT-o.z)/d.z;V g=mad(o,d,tg);for(int i=0;i<ND;i++){F r=DR[i][2],hh_=r*DR[i][3];F ax=g.x-DR[i][0],ay=g.y-DR[i][1];if(ax*ax+ay*ay>r*r*6&&-d.z>.35f)continue;F R=(r*r+hh_*hh_)/(2*hh_);V c=v3(DR[i][0],DR[i][1],GT+hh_-R);
  V oc=sb(o,c);F b=dt(oc,d);V pp=mad(oc,d,-b);F q=dt(pp,pp);if(q>R*R)continue;F t=-b-sqrtf(R*R-q);V p=mad(o,d,t);if(p.z<GT||t<0||t>tmx)continue;*T=t;tmx=t;*n=mu(sb(p,c),1/R);h=1;}return h;}
static F dropao(V p){F a=1;for(int i=0;i<ND;i++){F r=DR[i][2];F x=(p.x-DR[i][0])+r*.10f,y=(p.y-DR[i][1])+r*.22f;F q=sqrtf(x*x+y*y)/r;a*=1-.45f*ss(1.35f,.8f,q);}return a;}
// ---- body, lemons
static inline F lem(V p,V c,F ca,F sa,F tz,F s,V*L){V q=mu(sb(p,c),1/s);V l=v3(q.x*ca+q.y*sa,-q.x*sa+q.y*ca,q.z);l.z-=l.x*tz;*L=l;F rr=sqrtf(l.y*l.y+l.z*l.z);F x=l.x;F k0=sqrtf(x*x/(37.f*37.f)+rr*rr/(27.f*27.f));F k1=sqrtf(x*x/(37.f*37.f*37.f*37.f)+rr*rr/(27.f*27.f*27.f*27.f));F e=k0*(k0-1)/mx(k1,1e-6f);F t=hypotf(x-36.5f,rr)-6.f;F t2=hypotf(x+35.5f,rr)-5.f;return smn(smn(e,t,12),t2,9)*s*.9f;}
static V LP[3];static const F LC[3]={.55f,-.80f,.92f},LS[3]={.835f,.6f,-.39f},LZ[3]={.0f,.05f,0},LK[3]={1.f,.96f,.98f};
static F map(V p,int*M,V*L){F q0=fabsf(p.x-OX)-36.2f+11,q1=fabsf(p.y-OY)-75.8f+11;F s=hypotf(mx(q0,0),mx(q1,0))+mn(mx(q0,q1),0)-11.f;F z=fabsf(p.z-(GT-4.f))-4.f;const F r=1.9f;F a=mx(s+r,0),b=mx(z+r,0);F d=hypotf(a,b)+mn(mx(s+r,z+r),0)-r;*M=1;
 for(int i=0;i<3;i++){V q=sb(p,LP[i]);F bs=sqrtf(dt(q,q))-46;V l;F e=bs>8?bs:lem(p,LP[i],LC[i],LS[i],LZ[i],LK[i],&l);if(e<d){d=e;*M=2+i;if(bs<=8)*L=l;}}return d;}
static V grad(V p,F h){int m;V l;F a=map(v3(p.x+h,p.y-h,p.z-h),&m,&l),b=map(v3(p.x-h,p.y-h,p.z+h),&m,&l),c=map(v3(p.x-h,p.y+h,p.z-h),&m,&l),d=map(v3(p.x+h,p.y+h,p.z+h),&m,&l);return nm(v3(a-b-c+d,-a-b+c+d,-a+b-c+d));}
static F shadow(V p,V d,F t,F k){F r=1;int m;V l;for(int i=0;i<30&&t<260;i++){F h=map(mad(p,d,t),&m,&l);if(h<.01f)return 0;r=mn(r,k*h/t);t+=cl(h,.5f,40);}r=cl(r,0,1);return r*r*(3-2*r);}
static F aoc(V p,V n,F s){F a=0,w=0;int m;V l;for(int i=0;i<4;i++){F h=map(mad(p,n,s),&m,&l);F k=1.f/(1+i*.35f);a+=k*cl(h/s,0,1);w+=k;s*=2.2f;}return a/w;}
#define TZ (GT-8.02f)
// yellow light the screen throws around
static V glow(V p,V n){V s=v3(0,0,0);for(int i=0;i<3;i++){V q=sb(v3(OX+(i==1?-13:i==2?20:0),OY+(i==1?-50:i==2?52:0),GT),p);F r2=dt(q,q),r=sqrtf(r2);F w=i?.30f:1.f;F e=mx(0,-q.z/r+.10f);s=ad(s,mu(v3(1.f,.66f,.12f),w*e*mx(0,dt(q,n)/r+.15f)*900/(r2+300)));}return s;}
static V light(V p,V n,F e){V po=mad(p,n,e);F ao=aoc(p,n,1.5f);F nk=dt(n,KD),nl=dt(n,KL);F a=nk>-.1f?shadow(po,KD,.6f,5):1,b=nl>-.1f?shadow(po,KL,.6f,3.6f):1;V l=ad(ad(mu(v3(.75f,.95f,1.30f),mx(0,nk*.85f+.15f)*a),mu(v3(2.6f,1.42f,.70f),mx(0,nl*.9f+.1f)*b)),mu(v3(.085f,.075f,.085f),(.55f+.45f*n.z)*ao));return ad(l,mu(glow(p,n),.55f*(.3f+.7f*ao)));}
static V sh(V p,V d,int m,V l,F t,int rec){V n=grad(p,.02f+t*FW*.5f);F fp=t*FW;
 if(m>1){F fa=ss(1.0f,.2f,fp);V lr=v3(.6f*l.x+.8f*l.y,-.64f*l.x+.48f*l.y+.6f*l.z,.48f*l.x-.36f*l.y+.8f*l.z);V b=v3(n3(mu(lr,.8f))+.5f*n3(mu(l,1.9f))-.75f,n3(ad(mu(lr,.8f),v3(9,3,1)))+.5f*n3(ad(mu(l,1.9f),v3(9,3,1)))-.75f,n3(ad(mu(lr,.8f),v3(2,7,5)))+.5f*n3(ad(mu(l,1.9f),v3(2,7,5)))-.75f);V b2=v3(n3(mu(l,.22f))-.5f,n3(ad(mu(l,.22f),v3(9,3,1)))-.5f,n3(ad(mu(l,.22f),v3(2,7,5)))-.5f);n=nm(ad(n,ad(mu(b,rec?.17f*fa:0),mu(b2,.03f))));
  F g=ss(26.f,39.f,fabsf(l.x))*.5f;V al=mixv(v3(.95f,.66f,.030f),v3(.72f,.60f,.040f),g);al=mu(al,.92f+.16f*n3(mu(l,.10f)));V L=rec?light(p,n,.3f):v3(.5f,.4f,.35f);V c=mm(al,ad(L,v3(.05f,.035f,.01f)));F nv=cl(-dt(n,d),0,1);F fr=.045f+.95f*powf(1-nv,5)*.45f;return ad(c,mu(env(refl(d,n),.34f),fr*.8f));}
 // metal frame
 F nv=cl(-dt(n,d),0,1),fr=powf(1-nv,5);V r=refl(d,n);V e=env(r,.16f);if(r.z<.05f)e=mixv(e,v3(.05f,.03f,.02f),.6f);F ao=rec?aoc(p,n,1.f):1;V c=mu(mm(e,mixv(v3(.52f,.54f,.58f),v3(1,1,1),fr)),.3f+.7f*ao);return ad(c,mu(glow(p,n),.02f));}
static int march(V o,V d,F t,F tm,F*T,int*M,V*L,int N){for(int i=0;i<N&&t<tm;i++){F h=map(mad(o,d,t),M,L);if(h<.00015f*t+.0005f){*T=t;return 1;}t+=h*.95f;}return 0;}
static V table(V p,V d,F t,int rec){F y=p.y*.35f+p.x*.94f,x=p.x*.35f-p.y*.94f;y+=2000;F pl=floorf(y/118);F fp=t*FW;F g=n3(v3(x*.010f+pl*7,y*.26f,pl))*.45f+n3(v3(x*.035f,y*1.1f,pl+4))*.35f+(fp<.5f?n3(v3(x*.12f,y*4.2f,pl+9)):.5f)*.20f;F fr_=y/118-pl;F gap=ss(.0f,.008f,mn(fr_,1-fr_));V al=mu(mixv(v3(.026f,.015f,.010f),v3(.112f,.068f,.042f),ss(.15f,.85f,g)),(.25f+.75f*gap)*(.75f+.5f*h3((int)pl,3,3)));
 V n=nm(v3((g-.5f)*.016f*.94f,(g-.5f)*.006f,1));V L=rec?light(p,n,.3f):v3(.6f,.45f,.35f);V c=mm(al,L);F nv=cl(-dt(n,d),0,1);F fr=.035f+.96f*powf(1-nv,5)*.5f;V r=refl(d,n);F T;int m;V l;V e;if(rec&&march(mad(p,n,.4f),r,.3f,300,&T,&m,&l,36)){V q=mad(p,r,T);e=sh(q,r,m,l,T+t,0);}else e=env(r,.30f);return ad(c,mu(e,fr));}
static V world(V o,V d,F t0,int rec,F*zo){F T;int m;V l;F tt=d.z<-1e-5f?(TZ-o.z)/d.z:1e9;if(march(o,d,t0,mn(tt,3000),&T,&m,&l,140)){*zo=T;return sh(mad(o,d,T),d,m,l,T,rec);}
 if(tt<1500){*zo=tt;V c=table(mad(o,d,tt),d,tt,rec);F f=ss(380,1300,tt);return mixv(c,v3(.018f,.012f,.012f),f);}*zo=2000;V bg=env(d,.10f);return bg;}
static F glassd(F x,F y){F q0=fabsf(x-OX)-35.3f+10.2f,q1=fabsf(y-OY)-74.9f+10.2f;return hypotf(mx(q0,0),mx(q1,0))+mn(mx(q0,q1),0)-10.2f;}
static V glass(V p,V n,V d,F t,int dr,int rec){// n outward normal; dr: through a drop
 V c;F zt;F ei=1/NG;F nv=cl(-dt(n,d),0,1);F fr=(dr?.02f:.04f)+.95f*powf(1-nv,5);if(NG<1.45f&&!dr)fr*=ss(1.f,1.5f,NG);
 V r=refr(d,n,dr?1/1.36f:ei);if(r.z>-.12f)r=nm(v3(r.x,r.y,-.12f));V q=mad(p,r,0);c=screen_(q,r,0,t,&zt);
 if(!dr&&ND&&t>2.f)c=mu(c,1-.35f*(1-dropao(p)));
 V rr=refl(d,n);if(rr.z<0)rr.z=.05f;V e;F T;int m;V l;if(rec&&ROOM>.02f&&march(mad(p,v3(0,0,1),.3f),rr,.3f,260,&T,&m,&l,40)&&m>1)e=sh(mad(p,rr,T),rr,m,l,T+t,0);else e=env(rr,dr?.0f:.015f);
 if(dr){F s=mx(0,dt(rr,KL));e=ad(e,mu(v3(1.f,.7f,.45f),40*ss(.985f,.997f,s)));s=mx(0,dt(rr,KD));e=ad(e,mu(v3(.8f,.9f,1.f),14*ss(.975f,.99f,s)));}
 F sm=dr?1:.55f;// anti-reflective
 F dust=0;if(!dr&&t<60){F a=n3(v3(p.x*1.3f,p.y*1.3f,4))*n3(v3(p.x*4,p.y*4,8));dust=a*.0045f*ROOM;}
 return ad(ad(mu(c,1-fr),mu(e,fr*sm*ROOM)),mu(v3(1.f,.9f,.8f),dust));}
static V trace(V o,V d,F*zo){int in=o.z<GT;if(in){F zt;V c=screen_(o,d,0,0,&zt);*zo=zt;return c;}
 F tg=d.z<-1e-5f?(GT-o.z)/d.z:1e9;int g=0;V p=v3(0,0,0);if(tg<1e8f){p=mad(o,d,tg);g=glassd(p.x,p.y)<0;}
 if(o.z>25){F T;int m;V l;V c;if(march(o,d,0,mn(tg-(g?.4f:0),3000),&T,&m,&l,140)){if(!g||m>1){*zo=T;return sh(mad(o,d,T),d,m,l,T,1);}(void)c;}}
 F td;V n;if(g||(tg<400&&glassd(p.x,p.y)<4))if(drops(o,d,1e9,&td,&n)){*zo=td;V q=mad(o,d,td);if(glassd(q.x,q.y)<0)return glass(q,n,d,td,1,1);}
 if(g){*zo=tg-0*GT/NG/-d.z;V nn=v3(0,0,1);V c=glass(p,nn,d,tg,0,1);*zo=tg+GT/mx(NG*NG*.0f+NG,1);return c;}
 return world(o,d,o.z>25?mx(0,(o.z-60)/-mn(d.z,-.05f)*.5f)*0:0,1,zo);}
static int EX=2;void setx(int n){EX=n;}
static inline F lum(const F*p){F l=.3f*p[0]+.6f*p[1]+.3f*p[2];return l/(l+.35f);}
static V vv(const F*c){return v3(c[0],c[1],c[2]);}
void frame(F*out,F*zb,int w,int h,F f,const F*g){V o=vv(g),a=vv(g+3),b=vv(g+6),fw=vv(g+9);g+=12;AMP=g[0];NG=g[1];ROOM=g[2];RIN=g[3];FW=1/f;
 LP[0]=v3(OX+66,OY+88,TZ+26.5f);LP[1]=v3(OX-74,OY+118,TZ+25.5f);LP[2]=v3(OX-86,OY-66,TZ+26.f);
 WN=nm(v3(-.45f,.80f,.50f));WA=nm(v3(.80f,.45f,0));WB=nm(v3(WN.y*WA.z-WN.z*WA.y,WN.z*WA.x-WN.x*WA.z,WN.x*WA.y-WN.y*WA.x));LN=nm(v3(.86f,.10f,.50f));LA=nm(v3(-.10f,.86f,0));LB=nm(v3(LN.y*LA.z-LN.z*LA.y,LN.z*LA.x-LN.x*LA.z,LN.x*LA.y-LN.y*LA.x));KD=WN;KL=LN;
 for(int ps=0;ps<=(EX>0);ps++){u8*mk=0;if(ps){mk=calloc(w*h,1);for(int j=1;j<h-1;j++)for(int i=1;i<w-1;i++){int k=j*w+i;F l=lum(out+3*k),m=0;int nb[4]={k-1,k+1,k-w,k+w};for(int q=0;q<4;q++){F e=fabsf(lum(out+3*nb[q])-l);if(e>m)m=e;}mk[k]=m>.05f;}}
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){int k=j*w+i;if(ps&&!mk[k])continue;for(int e=0;e<(ps?EX:1);e++){static const F OX_[4]={-.36f,.36f,-.14f,.14f},OY_[4]={.14f,-.14f,-.36f,.36f};F ox=ps?OX_[e]:0,oy=ps?OY_[e]:0;F x=(i+.5f+ox-w*.5f)/f,y=(j+.5f+oy-h*.5f)/f;V d=nm(ad(fw,ad(mu(a,x),mu(b,y))));F z=1e3;V q=trace(o,d,&z);if(!ps){out[3*k]=q.x;out[3*k+1]=q.y;out[3*k+2]=q.z;zb[k]=z*dt(d,fw);}else{F n=e+1;F Q[3]={q.x,q.y,q.z};for(int m=0;m<3;m++){F u=mx(out[3*k+m],0),v=mx(Q[m],0);u=u/(1+u);v=v/(1+v);u=(u*n+v)/(n+1);out[3*k+m]=u/(1.0001f-u);}}}}free(mk);}}
