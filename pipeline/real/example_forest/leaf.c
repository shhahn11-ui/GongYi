// multi-scale leaf: window centre 0, size W mm, N px -> rgb transmission, height(um)
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
typedef float F;
static inline unsigned H(int x,int y,int s){unsigned h=x*374761393u+y*668265263u+s*2246822519u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2654435761u;return h^(h>>15);}
static inline F R(int x,int y,int s){return (H(x,y,s)&0xffffff)/16777216.f;}
static F ns(F x,F y,int s){int i=floorf(x),j=floorf(y);F u=x-i,v=y-j;u=u*u*u*(u*(u*6-15)+10);v=v*v*v*(v*(v*6-15)+10);
 F a=R(i,j,s),b=R(i+1,j,s),c=R(i,j+1,s),d=R(i+1,j+1,s);return a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v;}
static F fb(F x,F y,int s,int o){F a=.5,r=0;for(int i=0;i<o;i++){r+=a*ns(x,y,s+i);x=x*2.03f+7.1f;y=y*2.03f+3.7f;a*=.5f;}return r;}
static F vor(F x,F y,int s,F jit,F*id){int ix=floorf(x),iy=floorf(y);F md=1e9,mx=0,my=0;int bi=0,bj=0;
 for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){F px=ix+i+.5f+jit*(R(ix+i,iy+j,s)-.5f)-x,py=iy+j+.5f+jit*(R(ix+i,iy+j,s+1)-.5f)-y;F d=px*px+py*py;if(d<md){md=d;mx=px;my=py;bi=i;bj=j;}}
 *id=R(ix+bi,iy+bj,s+2);F e=1e9;
 for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){int a=bi+i,b=bj+j;F px=ix+a+.5f+jit*(R(ix+a,iy+b,s)-.5f)-x,py=iy+b+.5f+jit*(R(ix+a,iy+b,s+1)-.5f)-y;F dx=px-mx,dy=py-my,l=dx*dx+dy*dy;if(l>1e-5f){l=sqrtf(l);F d=.5f*((px+mx)*dx+(py+my)*dy)/l;if(d<e)e=d;}}
 return e;}
static inline F ss(F a,F b,F x){x=(x-a)/(b-a);x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
static inline F mx(F a,F b,F t){return a+(b-a)*t;}
#define MA 0.42f
#define MO 11.0f
void leaf(F W,int N,F*rgb,F*ht){
#pragma omp parallel for schedule(dynamic,8)
for(int q=0;q<N;q++)for(int p=0;p<N;p++){
 F x=((p+.5f)/N-.5f)*W,y=((q+.5f)/N-.5f)*W;F px=W/N;
 F wx=x+.9f*(fb(x*.35f,y*.35f,11,3)-.45f)*1.6f,wy=y+.9f*(fb(x*.35f,y*.35f,21,3)-.45f)*1.6f;
 // leaf frame: s along midrib, t lateral
 F ca=cosf(MA),sa=sinf(MA);F t=ca*wx+sa*wy+MO,s=-sa*wx+ca*wy;
 F at=fabsf(t);F wid=.95f*(1-ss(-50,75,s))+.12f;
 F mid=1-ss(wid*.35f,wid*.75f+px,at);F midb=1-ss(0,wid*1.6f,at);
 F ph=(s-at*.62f-at*at*.006f)/8.5f+(t>0?.33f:0);F f=ph-floorf(ph);F dsec=fminf(f,1-f)*8.5f*.84f;
 F w2=.30f*(1-ss(0,34,at))+.09f;F sec=1-ss(w2*.4f,w2+px,dsec),secb=1-ss(0,w2*2.4f,dsec);
 F id,id2;F e3=vor(wx/2.9f+31,wy/2.9f+17,31,.85f,&id)*2.9f;F v3=1-ss(.035f,.085f+px,e3),v3b=1-ss(0,.22f,e3);
 F ux=wx+.10f*(ns(x*4,y*4,41)-.5f),uy=wy+.10f*(ns(x*4,y*4,42)-.5f);
 F e4=vor(ux/.85f+11,uy/.85f+5,51,.9f,&id)*.85f;F v4=1-ss(.014f,.038f+px,e4);
 F e5=vor(ux/.31f+3,uy/.31f+9,61,.9f,&id2)*.31f;F v5=1-ss(.005f,.017f+px,e5);
 F vein=fmaxf(fmaxf(mid,sec),fmaxf(v3*.8f,fmaxf(v4*.6f,v5*.38f)));
 // green tissue
 F n1=fb(x*.25f+5,y*.25f,71,4),n2=fb(x*9,y*9,81,3),n3=fb(x*70,y*70,91,2);
 F g=.72f+.5f*(n1-.47f)+.45f*(n2-.44f)+.4f*(n3-.37f);
 F cr=.135f*g,cg=.40f*g,cb=.022f*g;
 cr=mx(cr,.42f,vein*.75f);cg=mx(cg,.60f,vein*.75f);cb=mx(cb,.10f,vein*.75f);
 F h=-60*midb*0+130*midb+60*secb+16*v3b+7*(1-ss(0,.09f,e4))+3*(1-ss(0,.04f,e5));
 F fade=1-ss(.012f,.03f,px);
 if(fade>0){
  // pavement cells
  F k=1/.019f;F ax=x+.0105f*(ns(x*k,y*k,101)-.5f)*2+.0f,ay=y+.0105f*(ns(x*k,y*k,111)-.5f)*2;
  F cs=.058f;F ce=vor(ax/cs+.5f,ay/cs+.5f,121,.8f,&id)*cs;
  F dome=1-expf(-ce/.0065f);F ch=5.5f*dome+2.2f*(fb(x*160,y*160,131,3)-.44f);
  F tone=.78f+.4f*id;F wall=1-ss(.0004f,.0022f+px*.5f,ce);
  F c0=tone*(.92f+.35f*(fb(x*300,y*300,141,2)-.37f));F r2=c0,g2=c0,b2=c0;
  r2=mx(r2,1.5f,wall*.55f);g2=mx(g2,1.35f,wall*.5f);b2=mx(b2,2.2f,wall*.5f);
  // stomata
  F sc=.125f;int gx=floorf(x/sc+.5f),gy=floorf(y/sc+.5f);
  for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){int a=gx+i,b=gy+j;int o=(a==0&&b==0);if(!o&&R(a,b,151)<.22f)continue;
   F ox=o?0:(a+.55f*(R(a,b,152)-.5f))*sc,oy=o?0:(b+.55f*(R(a,b,153)-.5f))*sc;F an=o?.25f:R(a,b,154)*3.1416f;
   F dx=x-ox,dy=y-oy;F c=cosf(an),sn=sinf(an);F lx=(c*dx+sn*dy)*1000,ly=(-sn*dx+c*dy)*1000; // um ; long axis ly
   F sz=o?1:.8f+.3f*R(a,b,155);lx/=sz;ly/=sz;F r=sqrtf(lx*lx/(12.5f*12.5f)+ly*ly/(17.f*17.f));if(r>1.7f)continue;
   F m=1-ss(.93f,1.04f,r);
   F op=o?3.6f:1.2f+1.8f*R(a,b,156);F pw=op*(1-(ly/9.5f)*(ly/9.5f));if(pw<0)pw=0; // half width of pore
   F alx=fabsf(lx);F outer=12.5f*sqrtf(fmaxf(0,1-ly*ly/289));F mid2=.5f*(pw+outer),hw=.5f*(outer-pw)+.01f;
   F q2=(alx-mid2)/hw;F tor=sqrtf(fmaxf(0,1-q2*q2));
   F gh=-3+9.5f*tor;F rim=1-ss(.0f,1.3f,fabsf(alx-pw-.7f));if(pw>0)gh+=1.6f*rim;
   F hole=pw>0?1-ss(-.35f,.25f,alx-pw):0;gh=mx(gh,-26,hole);
   F seam=(pw<=0)?(1-ss(0,.8f,alx)):0;gh-=4*seam;
   ch=ch*(1-.6f*(1-ss(1.0f,1.6f,r)));
   ch=mx(ch,gh,m);
   F chl=ss(.50f,.62f,fb(lx*.42f+a*7,ly*.42f+b*5,161,2)*1.33f);
   F gr=mx(1.15f,.62f,chl),gg=mx(1.25f,1.02f,chl),gb=mx(1.6f,.5f,chl);
   gr=mx(gr,1.8f,rim*.4f);gg=mx(gg,1.5f,rim*.4f);
   gr=mx(gr,.05f,hole);gg=mx(gg,.12f,hole);gb=mx(gb,.05f,hole);
   F lw=1-ss(.02f,.10f,fabsf(r-1));gr=mx(gr,1.5f,lw*.4f);gg=mx(gg,1.4f,lw*.4f);
   r2=mx(r2,gr,m);g2=mx(g2,gg,m);b2=mx(b2,gb,m);}
  ch+=(.9f*(fb(x*900,y*900,171,3)-.44f)+.25f*(fb(x*4000,y*4000,175,2)-.37f))*(1-ss(.0004f,.002f,px));F gn=1+.35f*(fb(x*1100,y*1100,181,3)-.44f);r2*=gn;g2*=gn;b2*=gn;cr*=mx(1,r2,fade);cg*=mx(1,g2,fade);cb*=mx(1,b2,fade);h+=ch*fade;
 }
 int o=q*N+p;rgb[3*o]=cr;rgb[3*o+1]=cg;rgb[3*o+2]=cb;ht[o]=h;}
}
