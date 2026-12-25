#include "v.h"
// the photoreceptor forest: hex-packed rods and cones, light comes from -z, unit = one cell spacing
#define S3 .8660254f
static u8 KILL[128*128];static F TM,FW,GR_,GG_,GB_,HX,HY,HZ,HA,HW,HS,FOG,DET;static int HI,HJ;
void setkill(const u8*k){memcpy(KILL,k,sizeof KILL);}
typedef struct{F x,y;int ty;F h1,h2;int i,j;int dead;}Ce; // ty 0 rod 1 red 2 green 3 blue
static inline void near_(F x,F y,int*I,int*J){F r=y/S3,q=x-.5f*r;F s=-q-r;F rq=floorf(q+.5f),rr=floorf(r+.5f),rs=floorf(s+.5f);F dq=fabsf(rq-q),dr=fabsf(rr-r),ds=fabsf(rs-s);if(dq>dr&&dq>ds)rq=-rr-rs;else if(dr>ds)rr=-rq-rs;*I=rq;*J=rr;}
static inline Ce cell(int i,int j){Ce c;c.i=i;c.j=j;c.h1=h3(i,j,1);c.h2=h3(i,j,2);F a=c.h2*6.28f;int m=(((i-j)%3)+3)%3;c.ty=0;F ex=h3(i,j,9);if(m==0||ex<.34f){F h=h3(i,j,5);c.ty=h<.36f?1:h<.70f?2:3;}F jt=c.ty?.02f:.075f;c.x=i+.5f*j+jt*cosf(a);c.y=j*S3+jt*sinf(a);if(i==HI&&j==HJ){c.ty=0;c.x=HX;c.y=HY;}int u=i+64,v=j+64;c.dead=(u>=0&&v>=0&&u<128&&v<128)?KILL[v*128+u]:0;return c;}
void cinfo(int i,int j,F*o){Ce c=cell(i,j);o[0]=c.x;o[1]=c.y;o[2]=c.ty;}
#define DN 15.f
static inline F gro(F z){F f=z*DN;f=f-floorf(f)-.5f;f=fabsf(f)*2;return ss(.62f,1.f,f);} // 1 in the groove between discs
static inline F Rz(const Ce*c,F z,F det){F t=z-(c->h1-.5f)*1.1f;
 if(c->ty==0){if(t<7.25f){if(t<0)return -.1f;F q=mn(1,t/.30f);F r=.335f*sqrtf(q*(2-q))*(1-.18f*ss(1.2f,2.6f,t)*ss(5.f,3.4f,t));r=mix(r,.095f,ss(6.55f,7.15f,t));return r+.010f*sinf(t*3.1f+c->h2*9);}
  F r=mix(.095f,.285f,ss(7.25f,7.50f,t));F e=17.0f-t;if(e<0)return -.1f;if(e<.28f)r*=sqrtf(mx(0,1-(1-e/.28f)*(1-e/.28f)));return r-det*.040f*gro(z)*ss(7.4f,7.6f,t);}
 if(t<6.6f){if(t<-.5f)return -.1f;F q=mn(1,(t+.5f)/.46f);F r=.465f*sqrtf(q*(2-q))*(.80f+.20f*ss(.4f,3.4f,t));r=mix(r,.12f,ss(5.7f,6.5f,t));return r+.008f*sinf(t*2.7f+c->h2*9);}
 F r=mix(.12f,.33f,ss(6.6f,6.95f,t))*(1-.62f*ss(6.9f,13.6f,t));F e=13.6f-t;if(e<0)return -.1f;if(e<.16f)r*=sqrtf(mx(0,1-(1-e/.16f)*(1-e/.16f)));return r-det*.036f*gro(z)*ss(6.8f,7.f,t);}
static inline V tint(int ty){return ty==0?v3(.42f,.27f,.60f):ty==1?v3(1.f,.13f,.075f):ty==2?v3(.10f,.80f,.20f):v3(.10f,.28f,1.f);}
static inline F gain(int ty){return ty==0?1:ty==1?GR_:ty==2?GG_:GB_;}
static V fogcol(V d){F u=.5f-.5f*d.z;V a=v3(.012f,.004f,.020f),b=v3(.42f,.15f,.16f);return mixv(a,b,u*u);}
static V shade(V o,V d,F t,const Ce*c){V p=mad(o,d,t);F z=p.z,tt=z-(c->h1-.5f)*1.1f;F e=.004f+.0006f*t;F det=DET*ss(9.f,3.5f,t);F dR=(Rz(c,z+e,det)-Rz(c,z-e,det))/(2*e);dR=cl(dR,-3,3);F rx=p.x-c->x,ry=p.y-c->y,r=sqrtf(rx*rx+ry*ry)+1e-6f;V n=nm(v3(rx/r,ry/r,-dR));
 int hero=c->i==HI&&c->j==HJ;F ou=c->ty?ss(6.4f,6.9f,tt):ss(7.1f,7.5f,tt);V tc=tint(c->ty);F g=gain(c->ty);V in_=mixv(v3(.62f,.33f,.36f),tc,c->ty?.42f:.38f);V al=mixv(in_,tc,ou);
 F m=n3(v3(rx*9+c->i*3.1f,ry*9+c->j*1.7f,z*5.5f)),m2=n3(v3(rx*26,ry*26+c->j,z*20+c->i));F near=ss(9,2.5f,t);
 if(tt>1.2f&&ou<.5f){F mt=n3(v3(rx*13+c->i,ry*13,z*3.2f));al=mu(al,1+near*.9f*(ss(.30f,.85f,mt)-.4f)*.8f*ss(1.2f,2.5f,tt));}
 al=mu(al,.82f+.36f*m+.22f*near*(m2-.5f));if(ou>.5f){F gv=gro(z);al=mu(al,1-.62f*gv*ss(26,6,t));if(near>0){F f=floorf(z*DN+.0f);F h=h3((int)f,c->i,c->j);al=mu(al,1+near*.34f*(h-.5f));F th=n3(v3(rx/r*7+c->i,ry/r*7+f*3.3f,f*1.7f));F dots=n3(v3(rx*60,ry*60,z*60));al=mu(al,1+near*(.30f*(th-.5f)+.55f*(dots-.5f)));n=nm(ad(n,mu(v3(dots-.5f,th-.5f,m2-.5f),.22f*near)));}}
 V v=mu(d,-1);F nv=mx(.02f,dt(n,v));V L1=nm(v3(-.35f,.45f,-.80f)),L2=nm(v3(.75f,.35f,.10f));F l1=mx(0,dt(n,L1)*.75f+.25f),l2=mx(0,dt(n,L2)*.7f+.3f);F top=expf(-mx(0,z)*.075f);F ao=.35f+.65f*ss(-1.f,.8f,-z)+0;ao=mx(ao,.42f+.2f*nv);
 V c1=mu(v3(1.f,.80f,.62f),2.7f*top*l1*mix(1,.42f,ss(.2f,2.2f,z))),c2=mu(v3(.55f,.32f,.75f),.50f*l2*l2);V o_=mm(al,mu(ad(ad(c1,c2),v3(.035f,.018f,.045f)),ao));
 // light travelling inside the cell: brighter through the middle and along the rim
 F rim=powf(1-nv,2.6f);V gl=mixv(al,tc,.6f);o_=ad(o_,mu(gl,(rim*1.75f+.16f*nv*nv*(.4f+1.2f*m))*(.35f+.65f*ou)*g*(c->ty?1.35f:.95f)));o_=ad(o_,mu(gl,(g-1)*.55f*ou*(.5f+.5f*nv)));
 V H=nm(ad(L1,v)),H2=nm(ad(L2,v));F s=ggx(mx(0,dt(n,H)),.32f)*mx(0,dt(n,L1))*.09f*top+ggx(mx(0,dt(n,H2)),.28f)*mx(0,dt(n,L2))*.035f;o_=ad(o_,mu(v3(1,.9f,.85f),s*(1-.4f*ou)));
 if(HA>0){V G=v3(1.f,.46f,.09f);if(hero){F q=(z-HZ)/HW;F f=floorf(z*DN);F dsc=fabsf((f+.5f)/DN-HZ);F em=HA*(expf(-q*q)*1.6f+ (HS>0?expf(-(z-HS)*(z-HS)/.35f)*1.2f:0));em*=(.22f+.78f*(1-gro(z)))*(.5f+.8f*m2);o_=mu(o_,1-.75f*cl(em,0,1));if(dsc<.6f/DN)em+=HA*2.4f;o_=ad(o_,mu(G,em*(.5f+.5f*nv)));}
  V lp=sb(v3(HX,HY,HZ),p);F r2=dt(lp,lp);if(!hero){F nl=mx(0,dt(n,nm(lp)));o_=ad(o_,mm(ad(al,v3(.15f,.1f,.1f)),mu(G,HA*2.0f*nl/(.35f+r2))));}}
 return o_;}
static V floorc(V o,V d,F t){V p=mad(o,d,t);int I,J;near_(p.x*.62f,p.y*.62f,&I,&J);F cx=(I+.5f*J)/.62f,cy=J*S3/.62f;F r=hypotf(p.x-cx,p.y-cy)*.62f;F e=ss(.36f,.54f,r);F n=n3(v3(p.x*9,p.y*9,1)),m=n3(v3(p.x*30,p.y*30,3));V c=mixv(v3(.16f,.055f,.040f),v3(.50f,.20f,.12f),e*.7f);return mu(c,(.35f+.5f*n+.5f*m)*.9f);}
static V trace(V o,V d,F*zo){F t=0;V bg=fogcol(d);
 F far=1/(FOG+1e-6f)*4.6f;if(o.z<-1.2f){if(d.z<=0.02f){*zo=1e3;return bg;}t=(-1.15f-o.z)/d.z;far+=t;}
 F tf=1e9;if(d.z>1e-4f)tf=(18.3f-o.z)/d.z;F tend=mn(far,tf);if(d.z<-1e-4f)tend=mn(tend,(-1.2f-o.z)/d.z);
 static const F EXx[6]={1,.5f,-.5f,-1,-.5f,.5f},EXy[6]={0,S3,S3,0,-S3,-S3};V col=bg;F hit=0;int I,J;V p=mad(o,d,t+1e-4f);near_(p.x,p.y,&I,&J);
 for(int g=0;g<90&&t<tend;g++){F X=I+.5f*J,Y=J*S3;F te=1e9;int b=0;for(int k=0;k<6;k++){F dn=d.x*EXx[k]+d.y*EXy[k];if(dn>1e-6f){F q=(.5f-((o.x-X)*EXx[k]+(o.y-Y)*EXy[k]))/dn;if(q<te){te=q;b=k;}}}
  te=mx(te,t);F t1=mn(te,tend);Ce c=cell(I,J);if(!c.dead){F a=d.x*d.x+d.y*d.y,ox=o.x-c.x,oy=o.y-c.y;F bb=ox*d.x+oy*d.y,cc=ox*ox+oy*oy-.24f;F D=bb*bb-a*cc;if(D>0||a<1e-7f){F s0=t,s1=t1;if(a>1e-7f){D=sqrtf(D);s0=mx(s0,(-bb-D)/a);s1=mn(s1,(-bb+D)/a);}
    F s=s0,ps=s0;F sa=sqrtf(a);for(int k=0;k<70&&s<s1;k++){F px=ox+d.x*s,py=oy+d.y*s,pz=o.z+d.z*s;F det=DET*ss(9.f,3.5f,s);F q=sqrtf(px*px+py*py)-Rz(&c,pz,det);if(q<.0012f*(1+s*.35f)){if(k==0){}else if(q<0){F lo=ps,hi=s;for(int w=0;w<6;w++){F mi=(lo+hi)*.5f;F ax=ox+d.x*mi,ay=oy+d.y*mi;if(sqrtf(ax*ax+ay*ay)-Rz(&c,o.z+d.z*mi,det)<0)hi=mi;else lo=mi;}s=(lo+hi)*.5f;}hit=s;break;}ps=s;s+=mx(q/(sa+fabsf(d.z)*.95f)*.85f,.0015f*(1+s*.6f));}
    if(hit>0){col=shade(o,d,hit,&c);break;}}}
  t=te+1e-5f;static const int dI[6]={1,0,-1,-1,0,1},dJ[6]={0,1,1,0,-1,-1};I+=dI[b];J+=dJ[b];}
 F T=hit;if(hit<=0){if(tf<far){T=tf;col=floorc(o,d,tf);}else T=far;}F fs=mx(0,T-(o.z<-1.2f&&d.z>0?(-1.2f-o.z)/d.z:0));F f=expf(-FOG*fs);if(hit<=0&&tf>=far)f=0;col=ad(mu(col,f),mu(bg,1-f));*zo=T;
 // volumetric light sinking between the cells
 {V a=v3(0,0,0);for(int k=0;k<4;k++){F s=T*(k+.5f)/4;V q=mad(o,d,s);if(q.z<-1)continue;F w=n3(v3(q.x*.9f,q.y*.9f,TM*.12f));a=ad(a,mu(v3(1.f,.55f,.42f),ss(.35f,.9f,w)*expf(-q.z*.14f-s*.12f)*mn(T,6)*.012f));}col=ad(col,a);}
 return col;}
static int EX=2;void setx(int n){EX=n;}
static inline F lum(const F*p){F l=.3f*p[0]+.6f*p[1]+.1f*p[2];return l/(l+.35f);}
// c: pos3, tilt, yaw, roll, time, gains3, hero i j x y, hit z, amp, width, signal z, fog, detail
void frame(F*out,F*zb,int w,int h,F f,const F*c){V o=v3(c[0],c[1],c[2]);F A=c[3],Y=c[4],R=c[5];TM=c[6];GR_=c[7];GG_=c[8];GB_=c[9];HI=c[10];HJ=c[11];HX=c[12];HY=c[13];HZ=c[14];HA=c[15];HW=c[16];HS=c[17];FOG=c[18];DET=c[19];FW=1/f;
 V fw=v3(sinf(Y)*sinf(A),-cosf(Y)*sinf(A),cosf(A)),rt=v3(cosf(Y),sinf(Y),0),dn=v3(-sinf(Y)*cosf(A),cosf(Y)*cosf(A),sinf(A));F cr=cosf(R),sr=sinf(R);V a=ad(mu(rt,cr),mu(dn,sr)),b=ad(mu(rt,-sr),mu(dn,cr));
 for(int ps=0;ps<=(EX>0);ps++){u8*mk=0;if(ps){mk=calloc(w*h,1);for(int j=1;j<h-1;j++)for(int i=1;i<w-1;i++){int k=j*w+i;F l=lum(out+3*k),m=0;int nb[4]={k-1,k+1,k-w,k+w};for(int q=0;q<4;q++){F e=fabsf(lum(out+3*nb[q])-l);if(e>m)m=e;}mk[k]=m>.04f;}}
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){int k=j*w+i;if(ps&&!mk[k])continue;for(int e=0;e<(ps?EX:1);e++){static const F OX[4]={-.36f,.36f,-.14f,.14f},OY[4]={.14f,-.14f,-.36f,.36f};F ox=ps?OX[e]:0,oy=ps?OY[e]:0;F x=(i+.5f+ox-w*.5f)/f,y=(j+.5f+oy-h*.5f)/f;V d=nm(ad(fw,ad(mu(a,x),mu(b,y))));F z;V q=trace(o,d,&z);if(!ps){out[3*k]=q.x;out[3*k+1]=q.y;out[3*k+2]=q.z;zb[k]=z*dt(d,fw);}else{F n=e+1;F Q[3]={q.x,q.y,q.z};for(int m=0;m<3;m++){F u=out[3*k+m],v=mx(Q[m],0);u=u/(1+u);v=v/(1+v);u=(u*n+v)/(n+1);out[3*k+m]=u/(1.0001f-u);}}}}free(mk);}}
