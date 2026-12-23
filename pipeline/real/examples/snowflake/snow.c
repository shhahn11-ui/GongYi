// analytic snow crystal (um) with real two-surface refraction, dust grain, ice lattice (nm)
#include <math.h>
#include <string.h>
#include <stdlib.h>
#include <stdint.h>
typedef float F;typedef double D;
#define RD .017453292519943295f
static inline F cl(F x){return x<0?0:x>1?1:x;}
static inline F ss(F a,F b,F x){F t=cl((x-a)/(b-a));return t*t*(3-2*t);}
static inline F mx(F a,F b){return a>b?a:b;}
static inline F mn(F a,F b){return a<b?a:b;}
static inline uint32_t hh(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static inline F h3(int i,int j,int k){return hh((uint32_t)i*73856093u^(uint32_t)j*19349663u^(uint32_t)k*83492791u)*(1.f/4294967296.f);}
static F n2(F x,F y,int s){F fx=floorf(x),fy=floorf(y);int i=fx,j=fy;x-=fx;y-=fy;x=x*x*x*(x*(6*x-15)+10);y=y*y*y*(y*(6*y-15)+10);
 return (h3(i,j,s)*(1-x)+h3(i+1,j,s)*x)*(1-y)+(h3(i,j+1,s)*(1-x)+h3(i+1,j+1,s)*x)*y-.5f;}
static F n3(F x,F y,F z){F fx=floorf(x),fy=floorf(y),fz=floorf(z);int i=fx,j=fy,k=fz;x-=fx;y-=fy;z-=fz;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);
#define Q(a,b,c) h3(i+a,j+b,k+c)
 return ((Q(0,0,0)*(1-x)+Q(1,0,0)*x)*(1-y)+(Q(0,1,0)*(1-x)+Q(1,1,0)*x)*y)*(1-z)+((Q(0,0,1)*(1-x)+Q(1,0,1)*x)*(1-y)+(Q(0,1,1)*(1-x)+Q(1,1,1)*x)*y)*z-.5f;}
// ---------- crystal
typedef struct{F R,A;}G; // current plate corner radius, arm length
static const F BX[]={395,480,570,665,765,865,965,1065,1165,1260},BL[]={215,330,300,500,330,430,270,250,160,85},BW[]={18,21,18,24,18,23,18,17,15,12},BT[]={12,30,14,50,18,46,16,24,12,6};
typedef struct{F f,b,s;}Hh;
static inline F rdg(F v,F w){v=fabsf(v)/w;if(v>=1)return 0;v=1-v;return v*v*(3-2*v)*.55f+v*.45f;}
static Hh height(F x,F y,const G*g,F fp){
 Hh o={0,0,-1e9};F r0=sqrtf(x*x+y*y);
 // natural wobble
 F wa=mn(r0*.02f,9.f);if(wa>fp){F a=n2(x/190+7,y/190,1),b=n2(x/190,y/190+9,2);x+=wa*a*1.1f;y+=wa*b*1.1f;}
 F an=atan2f(y,x);int sec=(int)floorf(an/(60*RD)+.5f);an-=sec*60*RD;int side=an<0;sec=((sec%6)+6)%6;F r=sqrtf(x*x+y*y);F X=r*cosf(an),Y=r*fabsf(sinf(an));
 F hx=X*.8660254f+Y*.5f,Rh=g->R*.8660254f;F s=Rh-hx;F rid=0,rb=0;F Aarm=g->A*(1+.016f*(h3(sec,3,5)-.5f));
 if(g->A>g->R){F kg=.30f+.70f*ss(120,800,g->A);F w=(34-10*X/1500.f)*kg;F q=mn(w-Y,(Aarm-X)*.8660f-Y*.5f);if(q>s)s=q;
  if(q>-2){rid=mx(rid,rdg(Y,9.5f*kg)*11*kg*ss(0,22,Aarm-X));rb=mx(rb,rdg(Y-11*kg,5.f*kg)*5*kg*ss(0,30,Aarm-X));}
  if(X>g->R*.55f||g->R<120)for(int i=0;i<10;i++){F xi=BX[i];F gr=Aarm-xi-25;if(gr<=0)break;F jit=1+.13f*(h3(sec*2+side,i,11)-.5f);F L=mn(BL[i]*jit,gr*.78f+4);if(L<6)continue;
   F dx=X-xi,u=dx*.5f+Y*.8660254f,v=-dx*.8660254f+Y*.5f;if(u<-60||u>L+30||fabsf(v)>200)continue;F av=fabsf(v);
   F w=BW[i]+BT[i]*ss(.25f,.85f,u/BL[i]);w*=mn(1,L/70+.3f);F q=mn(w-av,(L-u)*.8660f-av*.5f);if(q>s)s=q;
   if(q>-2){F k=ss(-4,14,L-u)*ss(-2,18,u);rid=mx(rid,rdg(v,6.5f)*8*k);if(w>24)rb=mx(rb,rdg(av-w*.52f,4.f)*4*ss(30,46,w)*k);}
   // tertiary
   if(i>=2&&i<=6)for(int j=0;j<4;j++){F uj=70+72*j;F g2=L-uj-22;if(g2<=0||uj>BL[i]*.78f)break;F l2=mn((62+26*h3(i,j,side+sec*2+40))*(1-.13f*j),g2*.7f);F du=u-uj,a=du*.5f+av*.8660254f,b=-du*.8660254f+av*.5f;if(a<-20||a>l2+10)continue;F ab=fabsf(b);
     F q2=mn(8.5f+5*ss(.3f,.9f,a/l2)-ab,(l2-a)*.866f-ab*.5f);if(q2>s)s=q2;if(q2>-1)rid=mx(rid,rdg(b,4.f)*5*ss(-2,8,l2-a)*ss(0,8,a));}
  }
  // arm tip plate
  F tr=mn(140,(Aarm-420)*.22f);if(tr>12){F cx=Aarm-tr*.98f;F dx=fabsf(X-cx);F q=mn(tr*.866f*.80f-Y,tr*.866f*1.05f-(dx*.866f+Y*.5f));if(q>s)s=q;if(q>0){rb=mx(rb,rdg(q-tr*.26f,4)*4);F t1=fabsf(-dx*.866f+Y*.5f);rid=mx(rid,rdg(t1,5)*5*ss(0,20,q)*ss(.1f,.35f,Y/tr));}}
 }
 o.s=s;if(s<=0)return o;
 F T0=mn(15,g->R*.16f),e=mn(11,g->R*.12f)+fp*.6f;F c=1-cl(s/e);F ed=sqrtf(mx(1-c*c,0));F base=T0*ed;
 F tf=0,tb=0; // terraces parallel to the outline
 static const F lv[]={17,25,40,58,84},la[]={1.7f,-1.2f,1.9f,-1.6f,1.7f};F k0=mn(1,g->R/240.f);
 for(int i=0;i<5;i++){F w=2.4f*k0+fp;if(s>lv[i]*k0-w){tf+=la[i]*k0*ss(-w,w,s-lv[i]*k0);tb+=la[4-i]*k0*.8f*ss(-w,w,s-lv[i]*k0*1.16f);}}
 // plate centre: self-similar hexagonal growth steps and ribs
 if(s==Rh-hx||hx<Rh){F in=ss(0,14,Rh-hx);F rr=Rh*.86f;for(int i=0;i<17;i++){F w=rr*.028f+fp*.8f;if(rr<fp*3)break;F a=(h3(i,7,7)-.42f)*.050f*rr;if(a>3.2f)a=3.2f;if(a<-3.2f)a=-3.2f;F d=hx-rr;if(d<w)tf+=a*(1-ss(-w,w,d))*in;F d2=hx-rr*.88f;if(d2<w)tb-=a*.8f*(1-ss(-w,w,d2))*in;
    F gl=rr*.012f+fp;tf-=.010f*rr*expf(-(d*d)/(gl*gl))*in;rr*=.735f*(1+.10f*(h3(i,9,9)-.5f));}
  F wr=mx(mn(X*.055f,9),0)+fp*.4f;F hr=mn(X*.075f,9);rid=mx(rid,rdg(Y,wr)*hr*ss(0,.10f*Rh,Rh-hx+.02f*Rh)*(1-ss(.9f,1.2f,wr/mx(X,1e-3f)*3)));
  // hollow sectors between ribs
  F t=Y/mx(X,1e-4f);tf-=mn(X*.05f,5)*ss(.20f,.42f,t)*in*.8f;}
 F ns=0;F wl=130;for(int i=0;i<9;i++,wl*=.37f){if(wl<fp*4)break;ns+=wl*.0085f*n2(x/wl+i*3.1f,y/wl-i*5.7f,20+i);}
 o.f=base+tf*ed+rid*ed+ns*ed*1.3f;o.b=base*.9f+tb*ed+rb*ed+ns*ed*.6f;return o;}
// ---------- environment
typedef struct{const F*m;int w,h;F f;const F*lb;int nl;F gain;}E;
static void env(const E*e,const F*d,F*c){
 F z=d[2];F k=1;F x,y;if(z>.05f){x=d[0]/z*e->f+e->w*.5f;y=-d[1]/z*e->f+e->h*.5f;}else{F q=1/sqrtf(d[0]*d[0]+d[1]*d[1]+1e-6f);x=e->w*.5f+d[0]*q*e->w;y=e->h*.5f-d[1]*q*e->h;k=.8f;}
 x=x<2?2:x>e->w-3?e->w-3:x;y=y<2?2:y>e->h-3?e->h-3:y;int i=x,j=y;x-=i;y-=j;const F*p=e->m+3*(j*e->w+i),*q=p+3*e->w;
 for(int m=0;m<3;m++)c[m]=((p[m]*(1-x)+p[m+3]*x)*(1-y)+(q[m]*(1-x)+q[m+3]*x)*y)*k*e->gain;
 for(int l=0;l<e->nl;l++){const F*b=e->lb+7*l;F t=d[0]*b[0]+d[1]*b[1]+d[2]*b[2];t=(t-1)*b[3];if(t>-9){t=expf(t);for(int m=0;m<3;m++)c[m]+=b[4+m]*t;}}}
static int refr(const F*d,const F*n,F eta,F*o){ // n against d
 F c=-(d[0]*n[0]+d[1]*n[1]+d[2]*n[2]);F k=1-eta*eta*(1-c*c);if(k<0){for(int i=0;i<3;i++)o[i]=d[i]+2*c*n[i];return 0;}k=eta*c-sqrtf(k);for(int i=0;i<3;i++)o[i]=eta*d[i]+k*n[i];return 1;}
static void nrm(F*v){F l=1/sqrtf(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]+1e-20f);v[0]*=l;v[1]*=l;v[2]*=l;}
// ---------- dust grain: cluster of angular mineral chips
#define NC 9
#define NPL 13
static F PC[NC][5],PN[NC][NPL][4];static int pinit=0;static F GA=0;void gang(F a){GA=a;}
static void ginit(){srand(5);
#define R1 (rand()/(F)RAND_MAX)
 for(int c=0;c<NC;c++){F a=c*2.4f+R1,rr=c?(.55f+.35f*R1):0;PC[c][0]=cosf(a)*rr;PC[c][1]=sinf(a)*rr;PC[c][2]=(R1-.5f)*.8f;PC[c][3]=c?(.26f+.30f*R1):.72f;
  for(int p=0;p<NPL;p++){F*n=PN[c][p];do{n[0]=R1*2-1;n[1]=R1*2-1;n[2]=R1*2-1;}while(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]>1);nrm(n);n[3]=.72f+.34f*R1;}}pinit=1;}
static F gsd(const F*p,int oct,int*id){F b=1e9;for(int c=0;c<NC;c++){F q[3]={(p[0]-PC[c][0])/PC[c][3],(p[1]-PC[c][1])/PC[c][3],(p[2]-PC[c][2])/PC[c][3]};F l2=q[0]*q[0]+q[1]*q[1]+q[2]*q[2];if(l2>9){F e=(sqrtf(l2)-1.25f)*PC[c][3];if(e<b)b=e;continue;}
  F m=-1e9;for(int i=0;i<NPL;i++){F t=q[0]*PN[c][i][0]+q[1]*PN[c][i][1]+q[2]*PN[c][i][2]-PN[c][i][3];if(t>m)m=t;}m*=PC[c][3];F k=.035f,h=cl(.5f+.5f*(b-m)/k);if(b>1e8)b=m;else{if(id&&m<b)*id=c;b=b*(1-h)+m*h-k*h*(1-h);}}
 if(b<.25f){F a=.075f,f=3.1f;for(int i=0;i<oct;i++){b+=a*n3(p[0]*f+i*9,p[1]*f,p[2]*f+i*4)*(i==1?1.3f:1);a*=.47f;f*=2.13f;}}return b;}
static int grain(const D*o_,const F*d_,F scale,F fp,F tint,F*col,F*zt){ // o relative to grain centre in um, z fwd
 if(!pinit)ginit();F ca_=cosf(GA),sa_=sinf(GA);D o[3]={o_[0]*ca_+o_[2]*sa_,o_[1],-o_[0]*sa_+o_[2]*ca_};F d[3]={d_[0]*ca_+d_[2]*sa_,d_[1],-d_[0]*sa_+d_[2]*ca_};F O[3]={o[0]/scale,o[1]/scale,o[2]/scale};F b=O[0]*d[0]+O[1]*d[1]+O[2]*d[2],c=O[0]*O[0]+O[1]*O[1]+O[2]*O[2]-1.75f;F q=b*b-c;if(q<0)return 0;q=sqrtf(q);F t=-b-q,t1=-b+q;if(t<0)t=0;fp/=scale;int oc=4+(fp<.004f)+(fp<.0018f)+(fp<.0008f);if(oc>8)oc=8;
 F p[3];int hit=0;for(int i=0;i<90;i++){for(int m=0;m<3;m++)p[m]=O[m]+d[m]*t;F s=gsd(p,oc,0);if(s<fp*.8f+.0006f){hit=1;break;}t+=s*.72f;if(t>t1)return 0;}if(!hit)return 0;
 F e=mx(fp*1.1f,.0011f);int id=0;F g0=gsd(p,oc+1,&id),n[3];for(int m=0;m<3;m++){F s=p[m];p[m]+=e;n[m]=gsd(p,oc+1,0)-g0;p[m]=s;}nrm(n);
 F L[3]={-.55f*ca_-.56f*sa_,.62f,.55f*sa_-.56f*ca_};F nl=n[0]*L[0]+n[1]*L[1]+n[2]*L[2];F sh=1;if(nl>0){F tt=.02f;for(int i=0;i<16&&tt<1.4f;i++){F r[3]={p[0]+n[0]*.012f+L[0]*tt,p[1]+n[1]*.012f+L[1]*tt,p[2]+n[2]*.012f+L[2]*tt};F s=gsd(r,2,0);sh=mn(sh,9*s/tt+.15f);if(s<.002f)break;tt+=mx(s,.02f);}sh=cl(sh);}
 F ao=1;{F r[3];F a=0;for(int i=1;i<4;i++){F h=.07f*i*i*.6f;for(int m=0;m<3;m++)r[m]=p[m]+n[m]*h;a+=(h-gsd(r,2,0))/h*.33f;}ao=cl(1-a*.85f);}
 F v1=n3(p[0]*4+id*7,p[1]*4,p[2]*4),v2=n3(p[0]*19,p[1]*19+id,p[2]*19),v3=n3(p[0]*60,p[1]*60,p[2]*60);F m1=cl(.5f+v1*1.4f+v2*.7f);
 static const F pa[4][3]={{.46f,.27f,.13f},{.58f,.42f,.25f},{.40f,.33f,.27f},{.66f,.55f,.42f}};const F*ca=pa[id%4],*cb=pa[(id*2+1)%4];
 F lit=mx(nl,0)*sh;F rim=powf(1-mx(-(n[0]*d[0]+n[1]*d[1]+n[2]*d[2]),0),3);F H[3]={L[0]-d[0],L[1]-d[1],L[2]-d[2]};nrm(H);F sp=powf(mx(n[0]*H[0]+n[1]*H[1]+n[2]*H[2],0),38)*sh*(.35f+.9f*cl(v2*2+.4f));
 F up=.55f+.45f*n[1];F bk=mx(.7f*n[0]-.35f*n[1]+.35f*n[2],0);for(int m=0;m<3;m++){F al=(ca[m]*(1-m1)+cb[m]*m1)*(1+.55f*v3+.4f*v2);al=mx(al,.02f);F am[3]={.20f,.33f,.60f},ky[3]={2.6f,2.35f,2.05f},wm[3]={.9f,.45f,.16f};
  col[m]=al*(ky[m]*lit+am[m]*ao*up*1.1f+wm[m]*bk*ao*.55f)+sp*.55f*ky[m]*.4f+rim*ao*am[m]*.55f;}
 *zt=t*scale;return 1;}
// C: flake centre in camera space (x right,y up,z fwd), M: rows e1,e2,n (camera-space unit vectors; n towards camera)
void flake(const D*C,const F*M,F R,F A,int w,int h,F f,F ox,F oy,const F*em,int ew,int eh,F ef,const F*lobes,int nl,F gain,int aa,F grs,const F*gc,F frost,int y0,int y1,F*out){
 G g={R,A};E ev={em,ew,eh,ef,lobes,nl,gain};const F*e1=M,*e2=M+3,*nn=M+6;
 for(int j=y0;j<y1;j++)for(int i=0;i<w;i++){F*o=out+4*(j*w+i);o[0]=o[1]=o[2]=o[3]=0;int cnt=0;
  int n0=aa;for(int q=0;q<n0*n0;q++){F px=i+(q%n0+.5f)/n0,py=j+(q/n0+.5f)/n0;F d[3]={(px-w*.5f-ox)/f,(h*.5f-py+oy)/f,1};
   F dn=d[0]*nn[0]+d[1]*nn[1]+d[2]*nn[2];if(fabsf(dn)<1e-4f)continue;D Cn=C[0]*nn[0]+C[1]*nn[1]+C[2]*nn[2];D t=Cn/dn;if(t<=0)continue;D P[3]={d[0]*t-C[0],d[1]*t-C[1],d[2]*t-C[2]};F x=P[0]*e1[0]+P[1]*e1[1]+P[2]*e1[2],y=P[0]*e2[0]+P[1]*e2[1]+P[2]*e2[2];
   if(q==0&&x*x+y*y>(R>A?R*R:A*A)*1.12f+900)break;
   F fp=t/f;Hh a=height(x,y,&g,fp);if(a.s<-fp*2)continue;
   // local view
   F dl=1/sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]);F v[3]={(d[0]*e1[0]+d[1]*e1[1]+d[2]*e1[2])*dl,(d[0]*e2[0]+d[1]*e2[1]+d[2]*e2[2])*dl,dn*dl};
   F lift=a.f*mn(1,(F)t/260);F px_=x-(v[0]/mx(-v[2],.2f))*lift,py_=y-(v[1]/mx(-v[2],.2f))*lift;a=height(px_,py_,&g,fp);if(a.s<=0)continue;x=px_;y=py_;
   F e=fp*.8f;Hh b=height(x+e,y,&g,fp),c=height(x,y+e,&g,fp);if(b.s<=0||c.s<=0){b=c=a;}
   F n1[3]={-(b.f-a.f)/e,-(c.f-a.f)/e,1};F bx=(b.b-a.b)/e,by=(c.b-a.b)/e;nrm(n1);F cs=-(v[0]*n1[0]+v[1]*n1[1]+v[2]*n1[2]);if(cs<.02f)cs=.02f;
   F fr=.018f+.982f*powf(1-cs,5);F col[3];F rf[3]={v[0]+2*cs*n1[0],v[1]+2*cs*n1[1],v[2]+2*cs*n1[2]},wd[3],ec[3];
#define TOW(l,W) for(int m=0;m<3;m++)W[m]=l[0]*e1[m]+l[1]*e2[m]+l[2]*nn[m];
   TOW(rf,wd);env(&ev,wd,ec);for(int m=0;m<3;m++)col[m]=ec[m]*fr;
   F n2_[3]={bx,by,1};nrm(n2_); // back face normal, against outgoing ray (pointing up)
   static const F io[3]={1.300f,1.312f,1.330f};for(int m=0;m<3;m++){F in[3],ou[3];refr(v,n1,1/io[m],in);F att=1;if(!refr(in,n2_,io[m],ou)){att=.55f;}F q2=-(in[0]*n2_[0]+in[1]*n2_[1]+in[2]*n2_[2]);att*=1-.5f*powf(1-cl(q2),4);TOW(ou,wd);env(&ev,wd,ec);col[m]+=ec[m]*(1-fr)*att;}
   static const F ab[3]={.90f,.965f,1.f};F slope=1-n1[2];F fz=frost*(.55f+1.6f*slope+.5f*n2(x*.03f,y*.03f,90));for(int m=0;m<3;m++)col[m]=col[m]*ab[m]+fz*((F[3]){.55f,.72f,1.f})[m];
   if(grs>0){D go[3]={-(C[0]+gc[0]),-(C[1]+gc[1]),-(C[2]+gc[2])};F dd[3]={d[0]*dl,d[1]*dl,d[2]*dl};dd[0]+=n1[0]*-.0f;F gcx[3],zt;if(grain(go,dd,grs,fp,0,gcx,&zt))for(int m=0;m<3;m++)col[m]=gcx[m]*.93f+col[m]*.05f;}
   F al=cl(a.s/fp+.5f);for(int m=0;m<3;m++)o[m]+=mn(col[m],14)*al;o[3]+=al;cnt++;}
  F k=1.f/(n0*n0);for(int m=0;m<4;m++)o[m]*=k;}}
// ---------- ice Ih lattice, nm. axis z = c. camera looks along Fw
#define GX 12
#define GY 14
#define GZ 13
#define MC 40
typedef struct{F a[3],b[3],r;int k;}Pr;
static Pr*pr;static int np;static short cell[GX*GY*GZ][MC];static int cn[GX*GY*GZ];static F LX,LY,LZ;static const F*TOP;static int TN;static F TRES;
void lset(const F*p,int n,F lx,F ly,F lz,const F*top,int tn,F tres){free(pr);pr=malloc(n*sizeof(Pr));np=n;LX=lx;LY=ly;LZ=lz;TOP=top;TN=tn;TRES=tres;for(int i=0;i<n;i++){memcpy(pr[i].a,p+8*i,12);memcpy(pr[i].b,p+8*i+3,12);pr[i].r=p[8*i+6];pr[i].k=p[8*i+7];}
 memset(cn,0,sizeof cn);F cx=lx/GX,cy=ly/GY,cz=lz/GZ,hd=.5f*sqrtf(cx*cx+cy*cy+cz*cz);
 for(int i=0;i<n;i++){Pr*q=pr+i;F lo[3],hi[3];for(int m=0;m<3;m++){lo[m]=mn(q->a[m],q->b[m])-q->r;hi[m]=mx(q->a[m],q->b[m])+q->r;}
  for(int z=floorf(lo[2]/cz);z<=floorf(hi[2]/cz);z++)for(int y=floorf(lo[1]/cy);y<=floorf(hi[1]/cy);y++)for(int x=floorf(lo[0]/cx);x<=floorf(hi[0]/cx);x++){
   F c[3]={(x+.5f)*cx,(y+.5f)*cy,(z+.5f)*cz},u[3],w[3];F l=0,t=0;for(int m=0;m<3;m++){u[m]=q->b[m]-q->a[m];w[m]=c[m]-q->a[m];l+=u[m]*u[m];t+=u[m]*w[m];}t=l>0?cl(t/l):0;F d=0;for(int m=0;m<3;m++){F e=w[m]-u[m]*t;d+=e*e;}if(sqrtf(d)>q->r+hd)continue;
   int k=(((z%GZ)+GZ)%GZ*GY+((y%GY)+GY)%GY)*GX+((x%GX)+GX)%GX;int dup=0;for(int e=0;e<cn[k];e++)if(cell[k][e]==i)dup=1;if(!dup&&cn[k]<MC)cell[k][cn[k]++]=i;}}}
static inline F top(F x,F y){int i=(int)floorf(x/TRES),j=(int)floorf(y/TRES);i=((i%TN)+TN)%TN;j=((j%TN)+TN)%TN;return TOP[j*TN+i];}
static int trace(const D*o,const F*d,F tmax,int any,F*th,F*n,F*pp){ // returns prim+1
 F cs[3]={LX/GX,LY/GY,LZ/GZ};int N[3]={GX,GY,GZ};F t0=0;if(o[2]>.12){if(d[2]>=0)return 0;t0=(o[2]-.12)/-d[2];}if(t0>tmax)return 0;
 D q[3]={o[0]+d[0]*t0,o[1]+d[1]*t0,o[2]+d[2]*t0};long ic[3];int st[3];F tm[3],td[3];for(int m=0;m<3;m++){ic[m]=floor(q[m]/cs[m]);st[m]=d[m]>0?1:-1;td[m]=fabsf(cs[m]/(fabsf(d[m])<1e-9f?1e-9f:d[m]));tm[m]=t0+(d[m]>0?((ic[m]+1)*(D)cs[m]-q[m]):(q[m]-ic[m]*(D)cs[m]))/(fabsf(d[m])<1e-9f?1e-9f:fabsf(d[m]));}
 F best=tmax;int hit=0;for(int it=0;it<900;it++){int w[3];for(int m=0;m<3;m++)w[m]=((ic[m]%N[m])+N[m])%N[m];int k=(w[2]*GY+w[1])*GX+w[0];
  if(cn[k]){D bs[3];F L[3]={LX,LY,LZ};for(int m=0;m<3;m++)bs[m]=(D)((ic[m]-w[m])/N[m])*L[m];F ro[3]={o[0]+d[0]*(D)t0-bs[0],o[1]+d[1]*(D)t0-bs[1],o[2]+d[2]*(D)t0-bs[2]};
   for(int e=0;e<cn[k];e++){Pr*P=pr+cell[k][e];
    // nearest image of the primitive to this cell
    F ctr[3]={(w[0]+.5f)*cs[0],(w[1]+.5f)*cs[1],(w[2]+.5f)*cs[2]},sf[3];for(int m=0;m<3;m++){F mid=.5f*(P->a[m]+P->b[m]);sf[m]=roundf((ctr[m]-mid)/L[m])*L[m];}
    F a[3]={P->a[0]+sf[0],P->a[1]+sf[1],P->a[2]+sf[2]};F u[3]={P->b[0]-P->a[0],P->b[1]-P->a[1],P->b[2]-P->a[2]};F oa[3]={ro[0]-a[0],ro[1]-a[1],ro[2]-a[2]};F baba=u[0]*u[0]+u[1]*u[1]+u[2]*u[2];F t=-1,hp=0;
    if(baba<1e-8f){F b=oa[0]*d[0]+oa[1]*d[1]+oa[2]*d[2],c=oa[0]*oa[0]+oa[1]*oa[1]+oa[2]*oa[2]-P->r*P->r,h=b*b-c;if(h<0)continue;t=-b-sqrtf(h);}
    else{F bard=u[0]*d[0]+u[1]*d[1]+u[2]*d[2],baoa=u[0]*oa[0]+u[1]*oa[1]+u[2]*oa[2],rdoa=d[0]*oa[0]+d[1]*oa[1]+d[2]*oa[2],oaoa=oa[0]*oa[0]+oa[1]*oa[1]+oa[2]*oa[2];F A=baba-bard*bard,B=baba*rdoa-baoa*bard,C=baba*oaoa-baoa*baoa-P->r*P->r*baba,h=B*B-A*C;if(h<0||A<1e-9f)continue;t=(-B-sqrtf(h))/A;hp=(baoa+t*bard)/baba;if(hp<0||hp>1)continue;if(P->k==3){F z=hp*5.f;z-=floorf(z);if(z>.62f)continue;}}
    t+=t0;if(t<=1e-4f||t>=best)continue;D X=a[0]+bs[0]+u[0]*.5f,Y=a[1]+bs[1]+u[1]*.5f,Z=a[2]+bs[2]+u[2]*.5f;if(Z>-3.2f&&Z>top(X,Y)+(P->k?0.02f:0))continue;
    best=t;hit=cell[k][e]+1;if(any)return hit;F p[3]={oa[0]+d[0]*(t-t0)-u[0]*hp,oa[1]+d[1]*(t-t0)-u[1]*hp,oa[2]+d[2]*(t-t0)-u[2]*hp};n[0]=p[0]/P->r;n[1]=p[1]/P->r;n[2]=p[2]/P->r;}}
  int m=tm[0]<tm[1]?(tm[0]<tm[2]?0:2):(tm[1]<tm[2]?1:2);if(tm[m]>best)break;ic[m]+=st[m];tm[m]+=td[m];}
 *th=best;if(hit)for(int m=0;m<3;m++)pp[m]=o[m]+d[m]*(D)best;return hit;}
void lat(const D*o,const F*Rg,const F*U,const F*Fw,int w,int h,F f,F fog,const F*fc,int aa,F puls,F lamp,int y0,int y1,F*out){
 F L[3]={-.42f,.50f,.755f};nrm(L);
 for(int j=y0;j<y1;j++)for(int i=0;i<w;i++){F S[3]={0,0,0};for(int q=0;q<aa*aa;q++){F a=(i+(q%aa+.5f)/aa-w*.5f)/f,b=(h*.5f-j-(q/aa+.5f)/aa)/f;F d[3];for(int m=0;m<3;m++)d[m]=Fw[m]+a*Rg[m]+b*U[m];nrm(d);
   F fg=fog;F t,n[3],p[3];int k=trace(o,d,fg*4.5f,0,&t,n,p);F r2=(a*a+b*b);F bg[3];F gl=expf(-r2*9.f)*1.25f+.20f;for(int m=0;m<3;m++)bg[m]=fc[m]*gl;F c[3]={bg[0],bg[1],bg[2]};
   if(k){int ty=pr[k-1].k;static const F al[4][3]={{.025f,.17f,.56f},{.72f,.82f,.93f},{.50f,.70f,.92f},{.25f,.75f,1.f}};
    uint32_t sd=hh((uint32_t)i*7919u+(uint32_t)j*104729u+q*977u);F j1=(sd&0xffff)/65536.f-.5f,j2=(sd>>16)/65536.f-.5f;F Lj[3]={L[0]+j1*.42f,L[1]+j2*.42f,L[2]+(j1-j2)*.18f};nrm(Lj);
    F nl=n[0]*L[0]+n[1]*L[1]+n[2]*L[2];F sh=1;if(nl>-.05f&&ty<3){D po[3]={p[0]+n[0]*.006,p[1]+n[1]*.006,p[2]+n[2]*.006};F x1,x2[3],x3[3];if(trace(po,Lj,.75f,1,&x1,x2,x3))sh=.10f;}
    F vn=-(n[0]*d[0]+n[1]*d[1]+n[2]*d[2]);if(vn<0)vn=0;F rim=powf(1-vn,3.f);F H[3]={L[0]-d[0],L[1]-d[1],L[2]-d[2]};nrm(H);F hn=mx(n[0]*H[0]+n[1]*H[1]+n[2]*H[2],0);F sp=(powf(hn,260)*5+powf(hn,40)*.35f)*(.25f+.75f*sh);
    F dep=o[2]>0?t-o[2]:t;F wr=cl(nl*.7f+.3f)*(.25f+.75f*sh);F oc=.35f+.65f*cl(.5f+.5f*n[2]);F axl=cl(.55f+.45f*(-(n[0]*p[0]+n[1]*p[1]))/sqrtf(p[0]*p[0]+p[1]*p[1]+.02f));
    F bt=mx(-(n[0]*L[0]*.6f+n[1]*L[1]*.6f)+vn*.35f,0);bt=bt*bt; // light focused through the glassy ball
    for(int m=0;m<3;m++){static const F ky[3]={1.9f,1.8f,1.65f},am[3]={.10f,.22f,.46f},rc[3]={.40f,.75f,1.25f};F v;
     if(ty==0)v=al[0][m]*(ky[m]*wr*.62f+am[m]*oc*.9f+bt*1.5f*(.4f+.6f*sh))+rim*rc[m]*.62f*oc+sp;
     else if(ty==3)v=al[3][m]*(.75f+3.0f*powf(.5f+.5f*sinf(p[2]*1.9f+puls),10));
     else v=al[ty][m]*(ky[m]*wr*.70f+am[m]*oc*1.25f+.10f*vn)+rim*rc[m]*.35f*oc+sp*.4f;
     v+=al[ty][m]*fc[m]*lamp*axl*expf(-t/(fog*1.1f))*2.2f;c[m]=v;}
    F k2=1-expf(-powf(mx(dep,0)/fog,1.35f));for(int m=0;m<3;m++)c[m]=c[m]*(1-k2)+bg[m]*k2;}
   for(int m=0;m<3;m++)S[m]+=mn(c[m],6);}
  for(int m=0;m<3;m++)out[3*(j*w+i)+m]=S[m]/(aa*aa);}}
