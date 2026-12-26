#include "v.h"
typedef struct{int w,h,c,n;F*m[10];}Tx;static Tx X[3];
void settex(int id,const F*d,int w,int h,int c){Tx*t=X+id;t->w=w;t->h=h;t->c=c;t->m[0]=(F*)d;int k=1;for(;k<8&&(h>>k)>=8;k++){int W=w>>k,H=h>>k;F*o=malloc((size_t)W*H*c*4);const F*p=t->m[k-1];int pw=w>>(k-1);for(int j=0;j<H;j++)for(int i=0;i<W;i++)for(int q=0;q<c;q++)o[((size_t)j*W+i)*c+q]=.25f*(p[((size_t)(2*j)*pw+2*i)*c+q]+p[((size_t)(2*j)*pw+2*i+1)*c+q]+p[((size_t)(2*j+1)*pw+2*i)*c+q]+p[((size_t)(2*j+1)*pw+2*i+1)*c+q]);t->m[k]=o;}t->n=k;}
static void tap1(const Tx*t,F u,F v,int k,F*o){int w=t->w>>k,h=t->h>>k,c=t->c;F s=1.f/(1<<k);u=cl(u*s-.5f,0,w-1.001f);v=cl(v*s-.5f,0,h-1.001f);int i=u,j=v;u-=i;v-=j;const F*a=t->m[k]+((size_t)j*w+i)*c,*b=a+(size_t)w*c;F A=(1-u)*(1-v),B=u*(1-v),C=(1-u)*v,D=u*v;for(int q=0;q<c;q++)o[q]=a[q]*A+a[q+c]*B+b[q]*C+b[q+c]*D;}
static void tap(const Tx*t,F u,F v,F l,F*o){l=cl(l,0,t->n-1.01f);int k=l;l-=k;tap1(t,u,v,k,o);if(l>.04f){F q[9];tap1(t,u,v,k+1,q);for(int i=0;i<t->c;i++)o[i]+=(q[i]-o[i])*l;}}
#define TS 28.f
#define TU 23.f
#define TV -10.5f
typedef struct{V o,r0,r1,r2;}Fr; // local = (dot(r0,p),dot(r1,p),dot(r2,p)) with p relative to camera ; o = camera in local
static Fr G[5];static V L1,L2,C1,C2;static F FW,TM,WR,WT,KC,LVZ;static V CW,Aw,Bw,Fw_; // wing frames 0 foreR 1 foreL 2 hindR 3 hindL 4 body
static const F DU[2]={.9063f,.55f},DV[2]={-.4226f,.835f}; // distal direction in chart
static inline V loc(const Fr*f,V d){return v3(dt(f->r0,d),dt(f->r1,d),dt(f->r2,d));}
static inline V glo(const Fr*f,V d){return ad(ad(mu(f->r0,d.x),mu(f->r1,d.y)),mu(f->r2,d.z));}
static inline F camb(F u,F v){return -KC*(u*u*.55f+v*v*.8f);}
static F hitw(int w,V o,V d){if(fabsf(d.z)<1e-6f)return -1;F t=-o.z/d.z;for(int i=0;i<4;i++){F c=camb(o.x+d.x*t,o.y+d.y*t);F tn=(c-o.z)/d.z;if(fabsf(tn)>1e4f)return -1;t=tn;}return t;}
static int texw(int w,V p,F lod,F*q){F u=(p.x+TU-(-4.f))*TS,v=(p.y+TV+44.f)*TS;if(u<1||v<1||u>2014||v>2966)return 0;tap(X+(w>1),u,v,lod,q);return 1;}
static V sky(V d){ // world dir; viewer side is -z
 F u=mx(0,-d.z);V c=mixv(v3(.05f,.11f,.05f),v3(.62f,.80f,.98f),ss(.15f,.95f,u));F g=n3(v3(d.x*3.1f+4,d.y*3.1f,d.z*2));c=mu(c,.35f+1.15f*g);F s=mx(0,dt(d,L1));return ad(c,mu(C1,.25f*powf(s,30)));}
// interference colour: c = cosine of the incidence angle, w = wet
static V blu(F c,F w){c=cl(c,0,1);V a=mixv(v3(.10f,.012f,.62f),v3(.0f,.215f,.92f),ss(.45f,.98f,c));V g=mixv(v3(.01f,.36f,.30f),v3(.012f,.56f,.10f),ss(.35f,.97f,c));return mixv(a,g,w);}
#define PA .075f
#define PB .10f
#define LN .205f
#define RP .0007f
static inline F lift(F y,F x,F h,int i){return .010f+.0032f*(i&1)+.10f*y*(1+.35f*(h-.5f))-3.2f*x*x+.9f*y*y*(h-.35f);}
typedef struct{F t;int i,j;F x,y;F h;}SH;
// scale tiles as real tilted plates; coordinates a (across) b (distal) w
static int scl(V o,V d,F t0,SH*s,F tmax){int ok=0;F best=tmax;F aw=o.x+d.x*t0,bw=o.y+d.y*t0;int J=(int)floorf(bw/PB);F sl=fabsf(d.z)>1e-3f?.05f/fabsf(d.z):.3f;int ex=sl*fabsf(d.y)>.05f?1:0;
 for(int j=J-1-ex;j<=J+2+ex;j++){F of=(j&1)*.5f;int I=(int)floorf(aw/PA-of+.5f);for(int i=I-2;i<=I+2;i++){F h=h3(i,j,1),h2=h3(i,j,2),h4=h3(i,j,4);F hero=(i==0&&j==0);F cx=(i+of)*PA+(hero?0:.012f*(h-.5f)),y0=j*PB-.155f+(hero?0:.018f*(h2-.5f)),ro=hero?0:.16f*(h4-.5f);F t=t0,x=0,y=0;
   for(int k=0;k<4;k++){F A=o.x+d.x*t-cx,B=o.y+d.y*t-y0;x=A-ro*B;y=B+ro*A;F z=lift(cl(y,-.02f,LN+.03f),cl(x,-.06f,.06f),h,i);t=(z-o.z)/d.z;}
   if(t<=0||t>=best)continue;F L=LN*(.94f+.12f*h2);if(y<0||y>L)continue;F hw=.0455f*(.93f+.14f*h4)*sqrtf(mx(0,1-powf(cl(1-y/.075f,0,1),2.2f)))*1.f;F e=(y-(L-.040f))/.040f;if(e>0)hw*=sqrtf(mx(0,1-e*e*e));F sc=.0030f*cosf(x*165.f+h*6)*ss(.0f,.6f,e);if(fabsf(x)>hw+sc)continue;best=t;s->t=t;s->i=i;s->j=j;s->x=x;s->y=y;s->h=h;ok=1;}}
 return ok;}
static F ridg(F x,F y,int id,F*br){F X=x/RP+.55f*sinf(y*41+id)*0+.07f*sinf(y*620+floorf(x/RP+.5f)*2.4f);F f=X-floorf(X+.5f);*br=fabsf(sinf(y*3.14159f/.00052f+floorf(X+.5f)*1.7f));return f;}
static V sheen(V n,V rd,V v,V l,V lc,F tight,F wet,F j){ // anisotropic structural lobe
 V h=nm(ad(l,v));F nl=dt(n,l);if(nl<=0)return v3(0,0,0);F a=dt(h,rd),c=dt(h,n);V ac=v3(n.y*rd.z-n.z*rd.y,n.z*rd.x-n.x*rd.z,n.x*rd.y-n.y*rd.x);F b=dt(h,ac);F e=expf(-a*a/(2*tight*tight)-b*b/(2*.42f*.42f));V k=blu(dt(l,h)*(.75f+.25f*c)+j,wet);return mm(k,mu(lc,e*(.35f+.65f*nl)));}
static V wshade(int w,V o,V d,F t,F fp,F*q){const Fr*f=G+w;V p=mad(o,d,t);int fl=d.z>0; // seen from below
 F cu=p.x+TU,cv=p.y+TV;int hn=w>1;V n=nm(v3(2*KC*.55f*p.x,2*KC*.8f*p.y,1));
 {F e=.25f/TS*(1<<(int)cl(LVZ,0,5))*4,a[9],b[9],c[9],g[9];F l=mx(0,LVZ);texw(w,v3(p.x-e,p.y,0),l,a);texw(w,v3(p.x+e,p.y,0),l,b);texw(w,v3(p.x,p.y-e,0),l,c);texw(w,v3(p.x,p.y+e,0),l,g);F k=.42f*ss(.0f,.02f,fp);n=nm(v3(n.x-(b[3]-a[3])/(2*e)*k,n.y-(g[3]-c[3])/(2*e)*k,1));}
 F du=DU[hn],dv=DV[hn];V rd=v3(du,dv,0);V v=mu(d,-1);V l1=loc(f,L1),l2=loc(f,L2);F ao=1,sh=1;F id=0,id2=0;F blue=q[0],white=q[1];V under=v3(.009f,.0065f,.006f);
 if(fl){V N=mu(n,-1);V al=v3(q[4]*.50f,q[5]*.44f,q[6]*.38f);F a=p.x*dv*-1+p.y*du,b=p.x*du+p.y*dv;F g=n3(v3(a*7,b*3,w*3));al=mu(al,.80f+.4f*g);F d1=mx(0,dt(N,l1)),d2=mx(0,dt(N,l2));F tr=mx(0,-dt(N,l1))*.12f;V c=mm(al,ad(ad(mu(C1,d1+tr),mu(C2,d2*.8f+.2f)),mu(sky(glo(f,N)),.42f)));V r=refl(d,N);F fr=.02f+.10f*powf(1-mx(0,dt(N,v)),4);return ad(c,mu(sky(glo(f,r)),fr));}
 // chart -> scale frame
 V so=v3(-(o.x*dv)+o.y*du,o.x*du+o.y*dv,o.z-0),sd=v3(-(d.x*dv)+d.y*du,d.x*du+d.y*dv,d.z);
 F cz=camb(p.x,p.y);so.z-=cz;F wn=WR>0?1:0;F wet=0,dome=0;V dn=v3(0,0,0);
 if(wn&&w==0){F r=hypotf(p.x,p.y),a=1+.30f*(n3(v3(p.x*.13f+9,p.y*.13f,3))-.5f)+.10f*(n3(v3(p.x*.45f+2,p.y*.45f,8))-.5f);F R=WR*a;wet=ss(R*1.004f+.02f,R*.996f-.02f,r)*WT;F u=r/R;if(u<1){dome=1-u*u;F s=.62f*u*u*u*u+.10f*u;F wv=.05f;dn=v3(wv*(n3(v3(p.x*.5f,p.y*.5f,1))-.5f),wv*(n3(v3(p.x*.5f,p.y*.5f,5))-.5f),0);s+=0;V q0=dn;dn=v3(q0.x+p.x/r*s,q0.y+p.y/r*s,0);}}
 V rg=rd;F k3=ss(.030f,.012f,fp);V col;SH s;int got=0;
 if(k3>0){got=scl(so,sd,t,&s,1e9f);if(!got){s.t=t;s.h=.5f;s.i=s.j=99;s.x=0;s.y=.0f;}}
 else{F a=so.x+sd.x*t,b=so.y+sd.y*t;s.j=(int)floorf(b/PB);s.i=(int)floorf(a/PA-(s.j&1)*.5f+.5f);s.h=h3(s.i,s.j,1);s.x=s.y=0;}
 id=s.h;id2=h3(s.i,s.j,7);F id3=h3(s.i,s.j,8);F jk=ss(.35f,.06f,fp); // per-scale variation fades with distance
 F stv=1;F hero=(s.i==0&&s.j==0)&&w==0?0:1;V n2=n;F va=sqrtf(du*du+dv*dv);(void)va;F ja=(id2-.5f)*.26f*hero,jb=(id3-.5f)*.20f*hero;F big=n3(v3((float)p.x*2.2f,(float)p.y*2.2f,w));jb+=(big-.5f)*.12f*ss(.004f,.02f,fp);{F wd=ss(.03f,.10f,fp);F a0=-p.x*dv+p.y*du,b0=p.x*du+p.y*dv;F s1=n3(v3(a0*1.5f,b0*.16f,w*9)),s2=n3(v3(a0*4.5f,b0*.4f,w*9+4)),s3=n3(v3(p.x*.10f,p.y*.10f,w*5+2));jb+=wd*((s1-.5f)*.16f+(s3-.5f)*.34f);ja+=wd*(s2-.5f)*.5f;stv=1+wd*((s1-.5f)*.5f+(s2-.5f)*.5f+(s3-.5f)*.5f);}
 F ta=0,tb=0,val=1,rib=0;if(k3>0){ta=k3*6.4f*s.x;tb=-k3*(.10f*.6f+1.8f*s.y*(s.h-.35f))*.6f;}
 if(got){ // shadow + contact occlusion from the overlapping row
  V P=mad(so,sd,s.t);V sl=v3(-(l1.x*dv)+l1.y*du,l1.x*du+l1.y*dv,l1.z);SH q2;P=mad(P,sl,.0012f);if(sl.z>.05f&&scl(P,sl,mx(1e-4f,(.02f)/sl.z),&q2,.2f))sh=1-.85f*k3*ss(.0008f,.006f,q2.t)*ss(.2f,.05f,q2.t);
  F y=s.y;ao=mix(1,.26f+.74f*ss(.045f,.110f,y),k3);ao*=mix(1,.80f+.20f*ss(.046f,.036f,fabsf(s.x)),k3);
  F nn=n3(v3(s.x*160+s.i*7,s.y*42+s.j*3,1)),n5=n3(v3(s.x*900,s.y*60+s.i,2)),n6=n3(v3(s.x*3000+s.j,s.y*90+s.i,5));F lk=ss(.004f,.0009f,fp);val*=1+k3*(.34f*(nn-.5f)+lk*(.36f*(n5-.5f)+.34f*(n6-.5f)));
  F rk=ss(.00042f,.00014f,fp);if(rk>0){F br;F f=ridg(s.x,s.y,s.i*31+s.j,&br);F pr=expf(-f*f/(2*.17f*.17f));rib=rk;F kk=.10f+1.55f*pr;val*=mix(1,kk,rk);ao*=mix(1,.55f+.45f*pr,rk);ta+=rk*(-f*3.2f*pr);val*=mix(1,1-.35f*(1-pr)*(1-br),rk);}
  F ed=ss(.0045f,.0f,.0455f-fabsf(s.x));val*=1+.35f*k3*ed;}
 // apply tilts in the (a,b) frame
 V ea=v3(-dv,du,0),eb=v3(du,dv,0);n2=nm(ad(n,ad(mu(ea,ta+ja*jk),mu(eb,tb+jb*jk))));V rd2=nm(mad(rg,n2,-dt(rg,n2)));
 F w2=wet*(.30f+.70f*ss(.04f,.34f,dome));V c=v3(0,0,0);F rj=(id-.5f)*.16f*jk*hero;F tight=mix(.17f,.13f,jk);
 c=ad(c,mu(sheen(n2,rd2,v,l1,C1,tight,w2,rj),(1.55f+.9f*ss(.03f,.10f,fp))*sh));c=ad(c,mu(sheen(n2,rd2,v,l2,C2,.40f,w2,rj),.85f));
 F nv=mx(0,dt(n2,v));V es=sky(glo(f,refl(d,n2)));F el=.3f*es.x+.5f*es.y+.2f*es.z;c=ad(c,mu(blu(nv+rj,w2),(.07f+.44f*el)*(.4f+.6f*nv)));
 F d1=mx(0,dt(n2,l1)),d2=mx(0,dt(n2,l2));c=ad(c,mu(blu(.5f+.5f*d1+rj,w2),.30f*d1*sh+.12f*d2));
 c=mu(c,stv*.60f*blue*val*ao*(1+.8f*(id2-.5f)*jk*hero)*(1-.18f*wet));
 V df=ad(ad(mu(C1,d1*sh),mu(C2,.6f*d2)),v3(.18f,.24f,.28f));V bs=ad(mu(under,1+1.2f*(id2-.5f)*jk),mu(v3(.74f,.80f,.88f),white*.62f*(.8f+.4f*id)));c=ad(c,mm(bs,mu(df,ao)));
 {F hl=dt(nm(ad(l1,v)),n2);c=ad(c,mu(C1,sh*.012f*ggx(mx(0,hl),.42f)*d1*(1-blue*.5f)));}
 if(wet>0){V nw=nm(ad(v3(n.x*.3f,n.y*.3f,1),dn));V r=refl(d,nw);F fr=.03f+.97f*powf(1-mx(0,dt(nw,v)),5);V sk=sky(glo(f,r));F sp=ggx(mx(0,dt(nm(ad(l1,v)),nw)),.13f)*.035f;c=ad(c,mu(ad(mu(sk,fr*2.0f),mu(C1,mn(sp*2.f,5))),wet));F rm=expf(-dome*dome/.0030f)*wet;c=mu(c,1-.5f*rm);}
 return c;}
static F alphaw(int w,V o,V d,F*T,F*q,F lodb){F t=hitw(w,o,d);if(t<=1e-4f)return 0;*T=t;F fp=t*FW/mx(.12f,fabsf(d.z));LVZ=log2f(mx(fp*TS,1e-3f))+lodb;return texw(w,mad(o,d,t),mx(0,LVZ),q)?q[2]:0;}
static F shw(V P,V l,int self){ // P relative to camera, world dir l
 F s=1;for(int w=0;w<4;w++){if(w==self)continue;V o=ad(G[w].o,loc(G+w,P)),d=loc(G+w,l);F t=hitw(w,o,d);if(t<.12f||t>200)continue;F q[9];F ld=2.2f+mn(2.5f,t*.12f);if(texw(w,mad(o,d,t),ld,q))s*=1-.88f*ss(.15f,.85f,q[2]);}return s;}
// ---- body
static inline F ell(V p,V c,V r){V q=sb(p,c);F k0=sqrtf(q.x*q.x/(r.x*r.x)+q.y*q.y/(r.y*r.y)+q.z*q.z/(r.z*r.z)),k1=sqrtf(q.x*q.x/(r.x*r.x*r.x*r.x)+q.y*q.y/(r.y*r.y*r.y*r.y)+q.z*q.z/(r.z*r.z*r.z*r.z));return k0*(k0-1)/(k1+1e-6f);}
static F bodyd(V p,int*m){p.x=fabsf(p.x);F a=ell(p,v3(0,-.5f,0),v3(3.2f,5.9f,3.0f));F y=cl(p.y,3,23);F r=2.2f*sqrtf(mx(.02f,1-powf(fabsf((y-9)/15.f),2.4f)))+.10f*sinf(y*3.6f);F b=hypotf(hypotf(p.x,p.z),p.y-y)-r;F c=ell(p,v3(0,-7.6f,.1f),v3(1.75f,1.6f,1.6f));F e=ell(p,v3(1.35f,-8.1f,-.25f),v3(.95f,1.05f,1.05f));F k=mn(mn(a,b),c);*m=e<k?1:0;return mn(k,e);}
static F bodyh(V o,V d,V*n,int*m){V c=v3(0,7,0);V q=sb(o,c);F b=dt(q,d),D=b*b-dt(q,q)+18*18;if(D<0)return -1;D=sqrtf(D);F t=mx(.01f,-b-D),te=-b+D;for(int i=0;i<70&&t<te;i++){V p=mad(o,d,t);F e=bodyd(p,m);if(e<.004f){F h=.01f;int z;*n=nm(v3(bodyd(v3(p.x+h,p.y,p.z),&z)-e,bodyd(v3(p.x,p.y+h,p.z),&z)-e,bodyd(v3(p.x,p.y,p.z+h),&z)-e));return t;}t+=mx(e*.8f,.003f);}return -1;}
static F ZL,LGX;
static V leafc(V d,F*z){if(d.z<.05f){*z=1e3;return v3(.012f,.03f,.012f);}F t=(ZL-CW.z)/d.z;V P=mu(d,t);F x=(CW.x+P.x)*LGX,y=(CW.y+P.y)*LGX;F q[3];tap(X+2,x/.2f+800,y/.2f+1100,log2f(mx(t*FW*LGX/.2f,.01f)),q);F s=shw(P,L1,-1);F s2=.55f+.45f*shw(P,L2,-1);*z=t;return mu(v3(q[0],q[1],q[2]),(.22f+.78f*s)*s2*1.35f);}
static V trace(V d,F*z){F bt=1e9;int bw=-1;F Q[9];F ld=0;V acc=v3(0,0,0);F tr=1;F T[4],qs[4][9],al[4];int or_[4]={0,1,2,3};F lz[4];
 for(int w=0;w<4;w++){al[w]=alphaw(w,G[w].o,loc(G+w,d),&T[w],qs[w],0);lz[w]=LVZ;if(al[w]<.02f)T[w]=1e9;}
 for(int i=0;i<3;i++)for(int j=i+1;j<4;j++)if(T[or_[j]]<T[or_[i]]){int k=or_[i];or_[i]=or_[j];or_[j]=k;}
 V bn;int bm=0;F tb=-1;if(G[4].o.x*G[4].o.x+0<1e8f)tb=bodyh(G[4].o,loc(G+4,d),&bn,&bm);if(tb<0)tb=1e9;*z=1e3;int first=1;(void)bt;(void)bw;(void)Q;(void)ld;
 for(int i=0;i<=4;i++){F tw=i<4?T[or_[i]]:1e9;
  if(tb<=tw&&tb<1e8f){V P=mu(d,tb);V p=mad(G[4].o,loc(G+4,d),tb);V n=glo(G+4,bn);F s=shw(P,L1,-1);F g=n3(mu(p,9)),g2=n3(v3(p.x*22,p.y*7,p.z*22));V c;V v=mu(d,-1);if(bm){F fr=.05f+.9f*powf(1-mx(0,dt(n,v)),4);c=ad(v3(.012f,.008f,.006f),mu(sky(refl(d,n)),fr));c=ad(c,mu(C1,.05f*ggx(mx(0,dt(nm(ad(L1,v)),n)),.2f)*mx(0,dt(n,L1))));}else{V al_=mixv(v3(.020f,.017f,.018f),v3(.07f,.085f,.11f),ss(.35f,.9f,g2)*.8f);al_=mu(al_,.6f+.8f*g);F bandy=ss(.3f,.9f,sinf(p.y*3.6f))*ss(4,6,p.y);al_=mu(al_,1-.35f*bandy);F rim=powf(1-mx(0,dt(n,v)),2.5f);c=mm(al_,ad(ad(mu(C1,s*mx(0,dt(n,L1)*.8f+.2f)),mu(C2,.5f*mx(0,dt(n,L2)*.7f+.3f))),v3(.25f,.32f,.38f)));c=ad(c,mu(sky(n),rim*.05f));}acc=ad(acc,mu(c,tr));if(first)*z=tb;tr=0;return acc;}
  if(tw>1e8f)break;int w=or_[i];F a=ss(.25f,.75f,al[w]);LVZ=lz[w];V dl=loc(G+w,d);F fp=T[w]*FW/mx(.12f,fabsf(dl.z));V c=wshade(w,G[w].o,dl,T[w],fp,qs[w]);if(fp>.012f){F s=shw(mu(d,T[w]),L1,w);c=mu(c,.42f+.58f*s);}acc=ad(acc,mu(c,tr*a));if(first&&a>.4f){*z=T[w];first=0;}tr*=1-a;if(tr<.02f)return acc;}
 F zl;V c=leafc(d,&zl);if(first)*z=zl;return ad(acc,mu(c,tr));}
static int EX=2;void setx(int n){EX=n;}
static inline F lum(const F*p){F l=.3f*p[0]+.6f*p[1]+.1f*p[2];return l/(l+.35f);}
static V vv(const F*c){return v3(c[0],c[1],c[2]);}
// g: cam pos, a, b, fw (12) ; 5 frames of o r0 r1 r2 (60) ; L1 C1 L2 C2 (12) ; time wetR wetK camber leafz leafscale
void frame(F*out,F*zb,int w,int h,F f,const F*g){CW=vv(g);Aw=vv(g+3);Bw=vv(g+6);Fw_=vv(g+9);for(int i=0;i<5;i++){const F*q=g+12+12*i;G[i].o=vv(q);G[i].r0=vv(q+3);G[i].r1=vv(q+6);G[i].r2=vv(q+9);}g+=72;L1=nm(vv(g));C1=vv(g+3);L2=nm(vv(g+6));C2=vv(g+9);TM=g[12];WR=g[13];WT=g[14];KC=g[15];ZL=g[16];LGX=g[17];FW=1/f;
 for(int ps=0;ps<=(EX>0);ps++){u8*mk=0;if(ps){mk=calloc(w*h,1);for(int j=1;j<h-1;j++)for(int i=1;i<w-1;i++){int k=j*w+i;F l=lum(out+3*k),m=0;int nb[4]={k-1,k+1,k-w,k+w};for(int q=0;q<4;q++){F e=fabsf(lum(out+3*nb[q])-l);if(e>m)m=e;}mk[k]=m>.05f;}}
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){int k=j*w+i;if(ps&&!mk[k])continue;for(int e=0;e<(ps?EX:1);e++){static const F OX[4]={-.36f,.36f,-.14f,.14f},OY[4]={.14f,-.14f,-.36f,.36f};F ox=ps?OX[e]:0,oy=ps?OY[e]:0;F x=(i+.5f+ox-w*.5f)/f,y=(j+.5f+oy-h*.5f)/f;V d=nm(ad(Fw_,ad(mu(Aw,x),mu(Bw,y))));F z=1e3;V q=trace(d,&z);if(!ps){out[3*k]=q.x;out[3*k+1]=q.y;out[3*k+2]=q.z;zb[k]=z*dt(d,Fw_);}else{F n=e+1;F Q[3]={q.x,q.y,q.z};for(int m=0;m<3;m++){F u=mx(out[3*k+m],0),v=mx(Q[m],0);u=u/(1+u);v=v/(1+v);u=(u*n+v)/(n+1);out[3*k+m]=u/(1.0001f-u);}}}}free(mk);}}
