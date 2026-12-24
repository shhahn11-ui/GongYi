# wall textures (theta x s), 652 texel per radius, periodic both ways. 8 bytes: H16, RGB(sqrt), gloss, ao, emis
import numpy as np,cv2,sys,os
from scipy.fft import rfft2,irfft2
from scipy.spatial import cKDTree
W=4096;P=W/(2*np.pi);f4=np.float32
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def fbm(H,seed,beta=2.2,lo=0,hi=1e9,ax=1.,ay=1.):
    "lo,hi cycles per unit; ax>1 stretches along theta"
    r=np.random.RandomState(seed);n=r.standard_normal((H,W)).astype(f4);F=rfft2(n,workers=2)
    fy=np.fft.fftfreq(H)[:,None]*P*ay;fx=np.fft.rfftfreq(W)[None]*P*ax;k=np.sqrt(fx*fx+fy*fy).astype(f4);k[0,0]=1
    a=k**(-(beta+1.25)/2)*(k>=lo)*np.exp(-(k/hi)**2);a[0,0]=0;x=irfft2(F*a,s=(H,W),workers=2).astype(f4);return x/x.std()
def warp(im,dx,dy):
    H=im.shape[0];y,x=np.mgrid[0:H,0:W].astype(f4);x=(x+dx*P)%W;y=(y+dy*P)%H
    q=cv2.copyMakeBorder(im,0,1,0,1,cv2.BORDER_WRAP);return cv2.remap(q,x,y,cv2.INTER_LINEAR)
def blur(x,s):
    p=int(s*3)+1;return cv2.GaussianBlur(cv2.copyMakeBorder(x,p,p,p,p,cv2.BORDER_WRAP),(0,0),s)[p:-p,p:-p]
def cells(H,n,seed,k,dx=None,dy=None,only=0):
    "n seeds/unit^2 -> d(k), idx, offsets"
    r=np.random.RandomState(seed);L=np.array([2*np.pi,H/P]);N=max(4,int(n*L[0]*L[1]));p=r.rand(N,2)*L;T=cKDTree(p,boxsize=L)
    D=None if only else np.empty((H,W,k),f4);I=np.empty((H,W,k),np.int32)
    for y0 in range(0,H,512):
        y,x=np.mgrid[y0:min(H,y0+512),0:W].astype(f4)
        if dx is not None:x=x+dx[y0:y0+512]*P;y=y+dy[y0:y0+512]*P
        q=np.stack([(x/P)%L[0],(y/P)%L[1]],-1);q=np.minimum(q,L-1e-6);d,i=T.query(q,k=k,workers=2);
        if not only:D[y0:y0+512]=d.reshape(*d.shape[:2],k)
        I[y0:y0+512]=i.reshape(*d.shape[:2],k)
    return D,I,p,L,r
def caps(H,n,seed,nf=6,size=(.6,1.2),slope=(.7,2.),top=(.25,.7),k=5,elong=1.):
    "cluster of faceted crystals: returns height, id, facet id"
    D,I,p,L,r=cells(H,n,seed,k,only=1);N=len(p);d0=n**-.5
    ph=r.rand(N)*6.28;sl=r.uniform(*slope,(N,nf));an=(np.arange(nf)/nf*6.283)[None]+ph[:,None]+r.normal(0,.12,(N,nf));hh=r.uniform(*size,N)*d0
    tx=r.normal(0,.35,(N,2));tp=r.uniform(*top,N)*hh;el=r.uniform(1,elong,N)
    out=np.full((H,W),-1e9,f4);idn=np.zeros((H,W),np.int32);fid=np.zeros((H,W),np.int8)
    for y0 in range(0,H,512):
        y,x=np.mgrid[y0:min(H,y0+512),0:W].astype(f4);x/=P;y/=P;o=out[y0:y0+512];a=idn[y0:y0+512];b=fid[y0:y0+512]
        for j in range(k):
            i=I[y0:y0+512,:,j];ex=x-p[i,0];ex-=np.round(ex/L[0])*L[0];ey=y-p[i,1];ey-=np.round(ey/L[1])*L[1]
            h=(tp[i]+tx[i,0]*ex+tx[i,1]*ey).astype(f4);w=np.zeros(h.shape,np.int8)
            for m in range(nf):
                g=(hh[i]-sl[i,m]*(ex*np.cos(an[i,m])+ey*np.sin(an[i,m])*(1/el[i]))).astype(f4);u=g<h;h[u]=g[u];w[u]=m+1
            u=h>o;o[u]=h[u];a[u]=i[u];b[u]=w[u]
    return out,idn,fid,r,N
def lines(H,seed,n,w,L,wander=.25,vert=1.):
    "roots / veins: returns distance-based tube profile 0..1"
    r=np.random.RandomState(seed);o=np.zeros((H,W),f4)
    for _ in range(n):
        x,y=r.rand()*W,r.rand()*H;a=r.normal(np.pi/2*vert,.7);ww=r.uniform(*w)*P;st=max(1.5,ww*.22);N=int(r.uniform(*L)*P/st)
        for i in range(N):
            a+=r.normal(0,wander)*.5*(.27 if ww*.22>1.5 else .45);x2=x+np.cos(a)*st;y2=y+np.sin(a)*st;rr=ww*(1-i/N*.8);R=int(rr)+2;cx,cy=int(x2),int(y2)
            yy=np.arange(cy-R,cy+R+1);xx=np.arange(cx-R,cx+R+1);d=np.hypot(yy[:,None]-y2,xx[None]-x2)/rr;v=np.sqrt(np.clip(1-d*d,0,1))*rr/P
            ix=np.ix_(yy%H,xx%W);o[ix]=np.maximum(o[ix],v);x,y=x2,y2
    return o
def col(*c):return np.array(c,f4)
def lerp(a,b,t):return a+(b-a)*t[...,None]
def save(name,h,c,gl,em=None,amp=None,aok=1.):
    H=h.shape[0];h=h.astype(f4);lo,hi=np.percentile(h,[.02,99.98]);h=np.clip(h,lo,hi)
    ao=np.ones_like(h)
    for s,k in ((3,9),(10,4.5),(34,1.8),(100,.7)):ao*=np.exp(-np.maximum(blur(h,s)-h,0)*k*aok)
    q=((h-lo)/(hi-lo)*65535).astype(np.uint16);o=np.zeros((H,W,8),np.uint8);o[...,0]=q&255;o[...,1]=q>>8
    o[...,2:5]=np.clip(np.sqrt(np.clip(c,0,1))*255,0,255);o[...,5]=np.clip(gl,0,1)*255;o[...,6]=np.clip(ao,0,1)*255;o[...,7]=0 if em is None else np.clip(em,0,1)*255
    # mips
    L=[o];a=o.astype(f4);a=np.dstack([q.astype(f4),a[...,2:]])
    while len(L)<7:
        a=a.reshape(a.shape[0]//2,2,a.shape[1]//2,2,7).mean((1,3));hq=a[...,0].astype(np.uint16);b=np.zeros((*hq.shape,8),np.uint8);b[...,0]=hq&255;b[...,1]=hq>>8;b[...,2:]=a[...,1:]+.5;L.append(b)
    np.concatenate([x.reshape(-1) for x in L]).tofile(f'tx/{name}.bin');open(f'tx/{name}.txt','w').write(f'{H} {hi-lo}')
    pv=(o[:1400,:1400,2:5].astype(f4)/255)**2;gy,gx=np.gradient(h[:1400,:1400]*P);sh=np.clip((1+gx*.8+gy*.8)/np.sqrt(1+gx*gx+gy*gy),0,2)*.6*ao[:1400,:1400];pv=pv*sh[...,None]*2+(o[:1400,:1400,7:8]/255.)**2*col(1,.4,.08)
    cv2.imwrite(f'tx/{name}.jpg',(np.clip(pv,0,1)**(1/2.2)*255)[...,::-1]);print(name,H,round(float(hi-lo),3),flush=True)
def soil():
    H=1280;n1=fbm(H,1,2.4,.4);n2=fbm(H,2,1.7,2);n3=fbm(H,3,1.0,20);h=.030*n1+.010*n2+.0025*n3
    c=lerp(col(.050,.028,.014),col(.11,.062,.030),ss(-1.2,1.5,n2+.6*n1));y=np.arange(H)[:,None]/P;c=lerp(c,col(.24,.125,.055)*(1+.2*n2[...,None]),ss(.75,1.5,y+.10*n1)*.85)
    gl=np.full((H,W),.12,f4)
    for sd,n,sz in ((5,14,.10),(6,90,.045),(7,700,.017)):
        D,I,p,L,r=cells(H,n,sd,1,fbm(H,sd+40,2.5,2)*sz*.18,fbm(H,sd+50,2.5,2)*sz*.18);i=I[...,0];R=r.uniform(.45,1.,len(p))*sz;on=r.rand(len(p))<.5
        d=D[...,0]/R[i];m=(d<1)&on[i];b=np.sqrt(np.clip(1-d*d,0,1))*R[i]*.8;tone=r.uniform(.10,.34,(len(p),1))*(1+r.normal(0,.035,(len(p),3)))*col(1.1,1.,.85)
        t=ss(1.0,.9,d)*on[i];h=np.where(m,np.maximum(h,b+.015*n1+.002*n3),h);c=lerp(c,(tone[i]*(1+.18*n2[...,None]+.12*n3[...,None])).astype(f4),t);gl=gl+(.3-gl)*t
    rt=lines(H,9,46,(.008,.034),(.6,1.6));rf=lines(H,10,260,(.002,.006),(.2,.8),.5);q=np.maximum(rt,rf);m=ss(0,.004,q)
    h=np.maximum(h,q*1.9+.012*n1+.004*n3);h=np.where(q>0,np.maximum(h,h*0+q*1.6+.03),h);c=lerp(c,col(.25,.155,.085)*(1+.25*n3[...,None]),m);save('soil',h,c,gl)
def ammon(h,c,x0,y0,R,rot,flip):
    H=h.shape[0];s=int(R*P*1.1);yy,xx=np.mgrid[-s:s+1,-s:s+1].astype(f4)/P/R;r=np.hypot(xx,yy)+1e-6;a=(np.arctan2(yy,xx)*flip+rot)%6.2832
    g=np.log(2.1);u=np.log(r)/g-(a/6.2832-1);k=np.floor(u);w=u-k;out=u<0;th=a+6.2832*(k+1)
    prof=np.sqrt(np.clip(1-(2*w-1)**2,0,1))**.75;rib=.5+.5*np.cos(a*26+(w-.5)**2*6-1.2*(w-.5));hh=prof*(.34*r+.03)*(1+.30*(rib-.5)*ss(.06,.22,r))*R
    m=ss(0,.18,prof)*out*ss(.02,.05,r);ix=np.ix_((np.arange(-s,s+1)+int(y0*P))%H,(np.arange(-s,s+1)+int(x0*P))%W);base=h[ix];sm=cv2.GaussianBlur(base,(0,0),R*P*.25);pit=ss(1.12,.98,r)*(1-ss(.98,.85,r)*0)*out
    h[ix]=np.where(out,sm+hh*1.15*m-.02*(1-m)+.12*(base-sm),base);t=(.45+.55*rib)*(.55+.45*prof)
    cc=lerp(col(.12,.055,.025),col(.62,.40,.20),t)*(1+.25*np.sin(th*1.7+2)[...,None]);c[ix]=lerp(c[ix],np.clip(cc,.02,1).astype(f4),out*.95*ss(1.,.97,np.exp(u*g)))
def strata():
    H=5120;r=np.random.RandomState(3);n1=fbm(H,11,2.6,.15);n2=fbm(H,12,1.9,1.5);n3=fbm(H,13,1.1,18);nl=fbm(H,14,2.2,2,40,ay=.10)
    y=np.arange(H)[:,None]/P+.05*n1+.010*n2;Lh=H/P;e=[0]
    while e[-1]<Lh-.3:e.append(e[-1]+r.choice([.10,.16,.28,.45,.7])*r.uniform(.7,1.3))
    e[-1]=Lh;e=np.array(e);nb=len(e)-1;pal=[(.50,.37,.22),(.42,.20,.085),(.58,.50,.38),(.20,.155,.125),(.34,.12,.06),(.46,.30,.13),(.62,.56,.47),(.27,.24,.21)]
    cid=[r.randint(8)];
    for _ in range(nb-1):cid.append((cid[-1]+r.randint(1,8))%8)
    B=np.array(pal,f4)[cid];pro=r.uniform(0,.11,nb).astype(f4);yy=np.broadcast_to(y%Lh,(H,W));i=np.clip(np.searchsorted(e,yy)-1,0,nb-1);u=(yy-e[i]);v=e[i+1]-yy;ed=np.minimum(u,v)
    h=pro[i]*ss(0,.035,ed)-.05*np.exp(-ed/.012)+.011*n2+.0011*n3+.0030*nl+.03*n1
    lam=np.sin(yy*(70+40*(i%5))+n2*1.3)*.5+.5;h+=.006*lam*(i%2)
    D,I,p,L,rr=cells(H,3.2,15,2,.16*n2*.5,.1*n1);cr=D[...,1]-D[...,0];crk=np.exp(-cr/.007);of=rr.uniform(-.045,.045,len(p));h+=of[I[...,0]]-.05*crk
    c=B[i]*(1+.13*n2[...,None]+.12*n3[...,None]+.16*(lam-.5)[...,None]+.14*nl[...,None]);c=lerp(c,col(.36,.17,.06),ss(.7,2.2,n1+.6*n2)*.55);c=c*(1-.55*crk[...,None])
    c=np.clip(c,0.01,1).astype(f4);h=h.astype(f4)
    for q in range(30):
        R=r.choice([.10,.15,.22,.34],p=[.35,.3,.25,.1]);ammon(h,c,r.rand()*6.28,(q+r.rand())/30*Lh,R,r.rand()*6.28,r.choice([-1,1]))
    save('strata',h,c,np.full((H,W),.2,f4)+.05*n3)
def granite():
    H=5120;n1=fbm(H,21,2.6,.2);n2=fbm(H,22,2.,1.5);n3=.6*fbm(H,23,1.,20);D,I,p,L,r=cells(H,2.2,24,2,.07*n2,.07*n1);i=I[...,0];N=len(p);y,x=np.mgrid[0:H,0:W].astype(f4)/P
    ex=x-p[i,0];ex-=np.round(ex/L[0])*L[0];ey=y-p[i,1];ey-=np.round(ey/L[1])*L[1];tl=r.normal(0,.30,(N,2)).astype(f4);of=r.uniform(-.09,.09,N).astype(f4);crk=np.exp(-(D[...,1]-D[...,0])/.012)
    h=of[i]+tl[i,0]*ex+tl[i,1]*ey-.07*crk+.010*n2+.0025*n3
    d2,i2,p2,_,r2=cells(H,1500,25,1,.006*n3,.006*n2);t=r2.rand(len(p2));tone=np.select([(t<.36)[:,None],(t<.62)[:,None],(t<.84)[:,None]],[col(.34,.33,.32)*np.ones((len(p2),1)),col(.40,.255,.20)*np.ones((len(p2),1)),col(.17,.17,.18)*np.ones((len(p2),1))],col(.025,.024,.026)*np.ones((len(p2),1)))*r2.uniform(.75,1.25,(len(p2),1))
    g=i2[...,0];band=np.sin((y*1.7+.55*n1+.10*n2)*5.);c=tone[g].astype(f4);c=lerp(c*(.8+.35*ss(-.4,.8,band))[...,None],c*col(.36,.38,.42),ss(.1,.8,-band)*.85);h+=.004*r2.rand(len(p2))[g];gl=np.where(t[g]>.84,.55,.32)
    vv=np.abs(fbm(H,26,2.8,.25)+.05*n2);qz=ss(.050,.020,vv);gd=qz*ss(1.05,1.5,fbm(H,27,1.4,6));c=lerp(c,col(.74,.70,.64)*(1+.08*n3[...,None]),qz*.95);c=lerp(c,col(.95,.56,.12),gd);h+=.022*qz+.012*gd;gl=gl*(1-qz)+.6*qz+.35*gd
    c*=(1-.6*crk)[...,None];save('granite',h.astype(f4),c,gl)
def gem(name,H,seed,n,pal,wt,gl0,mat,slope=(.8,2.2),el=1.6,fine=.12,sz=(.7,1.5)):
    n2=fbm(H,seed+1,2.,1.2);n3=fbm(H,seed+2,1.1,16);h,i,f,r,N=caps(H,n,seed,6,sz,slope,k=6,elong=el);h2,i2,f2,r2,N2=caps(H,n*14,seed+5,6,(.6,1.3),slope,k=5)
    base=.05*n2;h2=h2*.9+base-.02;u=h2>h;hh=np.where(u,h2,h);C=np.array(pal,f4);k=r.choice(len(pal),N,p=wt);k2=r2.choice(len(pal),N2,p=wt)
    c=np.where(u[...,None],C[k2][i2]*r2.uniform(.6,1.25,(N2,1)).astype(f4)[i2],C[k][i]*r.uniform(.7,1.25,(N,1)).astype(f4)[i]).astype(f4)
    ff=np.where(u,f2,f);c*=(1+.10*(ff%3-1))[...,None];inc=ss(1.0,2.2,n3*.6+n2);c=lerp(c,c*.55+col(*mat)*.4,inc*.5)
    st=fbm(H,seed+7,1.2,14,ax=.10);hh=blur(hh.astype(f4),1.)+.00010*st;save(name,hh,c,np.clip(gl0-.22*inc+.03*st,0,1),aok=.75)
def olivine():gem('olivine',5120,31,11.,[(.22,.42,.035),(.36,.52,.06),(.10,.27,.03),(.03,.30,.10),(.30,.03,.05),(.03,.035,.03)],[.36,.24,.2,.08,.05,.07],.86,(.05,.07,.02))
def ringw():gem('ringw',5120,41,8.,[(.02,.07,.55),(.03,.16,.72),(.07,.05,.42),(.10,.32,.80),(.02,.03,.18)],[.34,.26,.14,.14,.12],.9,(.02,.03,.10),slope=(.7,2.4),el=2.2)
def diamond():
    H=3840;n1=blur(fbm(H,51,2.5,.3),14);n2=fbm(H,52,1.9,1.5);n3=fbm(H,53,1.1,18);D,I,p,L,r=cells(H,30,54,2,.04*n2,.04*n1);i=I[...,0];N=len(p);of=r.uniform(-.03,.04,N).astype(f4)
    h=.05*n1+.012*n2+.0022*n3+of[i]-.03*np.exp(-(D[...,1]-D[...,0])/.012);pal=np.array([(.045,.060,.040),(.075,.090,.050),(.03,.035,.034),(.10,.085,.055),(.09,.17,.03)],f4);c=pal[r.randint(0,5,N)][i]*(1+.2*n2+.2*n3)[...,None];gl=np.full((H,W),.35,f4)
    h2,i2,f2,r2,N2=caps(H,2.6,55,4,(.32,.62),(1.0,1.35),(.55,.95),k=4);h2=h2+.05*n1;m=h2>h+.01;h=np.where(m,h2,h);c=np.where(m[...,None],np.array([(.80,.86,.92),(.90,.90,.86),(.93,.86,.62)],f4)[r2.randint(0,3,N2)][i2],c);gl=np.where(m,1.,gl)
    h3,i3,f3,r3,N3=caps(H,34,56,4,(.25,.6),(1.0,1.4),(.5,.9),k=4);on=r3.rand(N3)<.4;h3=h3+.05*n1-.005;m=(h3>h+.004)&on[i3]&(gl<.9);h=np.where(m,h3,h);c=np.where(m[...,None],col(.85,.88,.92),c);gl=np.where(m,1.,gl);save('diamond',h,c,gl,aok=.8)
def lower():
    H=3328;n1=fbm(H,61,2.5,.3);n2=fbm(H,62,1.9,1.5);n3=fbm(H,63,1.1,18);D,I,p,L,r=cells(H,6,64,2,.10*n2,.10*n1);i=I[...,0];e=D[...,1]-D[...,0];N=len(p);y,x=np.mgrid[0:H,0:W].astype(f4)/P
    ex=x-p[i,0];ex-=np.round(ex/L[0])*L[0];ey=y-p[i,1];ey-=np.round(ey/L[1])*L[1];tl=r.normal(0,.35,(N,2)).astype(f4);h=r.uniform(-.06,.06,N).astype(f4)[i]+tl[i,0]*ex+tl[i,1]*ey+.010*n2+.0018*n3-.12*np.exp(-e/.03)
    c=lerp(col(.10,.045,.028),col(.22,.09,.045),ss(-1,1.4,n2+n3*.4));em=np.exp(-e/.020)*(.75+.25*n1.clip(-1,1))+.25*np.exp(-e/.08)+.05;save('lower',h,c,np.full((H,W),.3,f4),em)
def iron():
    H=5120;n1=fbm(H,71,3.0,.15,2);n2=fbm(H,72,2.6,.5,4);a=warp(fbm(H,73,2.7,.4,7,ay=.5),.30*n1,.30*n2);b=warp(fbm(H,74,2.1,1.2,14,ay=.4),.20*n2,.20*n1);c0=warp(fbm(H,75,1.6,4,40,ay=.35),.12*b,.12*a);rd=1-np.abs(b)*.9;rc=1-np.abs(c0)*.9;h=.09*a+.030*rd+.007*rc
    em=ss(-1.6,1.9,a+.55*rd+.28*rc);c=lerp(col(.30,.10,.04),col(.8,.4,.15),em);save('iron',blur(h,1.5),c,np.full((H,W),.85,f4),em)
def core():
    H=5120;n2=fbm(H,82,2.,1.2);n3=fbm(H,83,1.1,16);st=fbm(H,84,1.3,8,ax=.10);h,i,f,r,N=caps(H,4.5,81,6,(.7,1.6),(.7,2.6),(.3,.85),k=6,elong=2.4);h2,i2,f2,r2,N2=caps(H,60,85,6,(.6,1.3),(.7,2.2),k=5);h2=h2-.03;u=h2>h;hh=np.where(u,h2,h)+.00015*st
    c=(col(.80,.60,.38)*np.where(u,r2.uniform(.6,1.1,N2)[i2],r.uniform(.7,1.15,N)[i])[...,None]).astype(f4);dp=blur(hh,30)-hh;save('core',hh,c,.8+.04*st,ss(-.02,.10,dp)*.95+.05,aok=.7)
for n in sys.argv[1:]:globals()[n]()
