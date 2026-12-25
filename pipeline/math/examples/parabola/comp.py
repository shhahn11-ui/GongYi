import numpy as np,ctypes,cv2,sys,os,subprocess,io
from PIL import Image,ImageDraw,ImageFont
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from tm import film
f4=np.float32;fl=np.ctypeslib.ndpointer(f4,flags='C');ci=ctypes.c_int;cf=ctypes.c_float
C=ctypes.CDLL('./n.so');C.sett.argtypes=[fl,ci];C.frame.argtypes=[fl,ci,ci,fl,fl,ci,cf]
W,H,FPS=1080,1920,30;DUR=57.3
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));mixf=lambda a,b,t:a+(b-a)*t;lmix=lambda a,b,t:float(np.exp(np.log(a)*(1-t)+np.log(b)*t))
def wall(N=2048):
    p='wall.npy'
    if os.path.exists(p):return np.load(p)
    r=np.random.RandomState(5);k=np.fft.fftfreq(N)*N;kx,ky=np.meshgrid(k,k);K=np.hypot(kx,ky);K[0,0]=1
    def nz(b,lo,hi):
        x=np.real(np.fft.ifft2(np.fft.fft2(r.normal(0,1,(N,N)))*K**(-b/2)*(K>=lo)*np.exp(-(K/hi)**2)));return x/x.std()
    a=nz(3.4,2,400);b=nz(2.6,12,500);c=nz(1.6,60,700);tro=np.abs(nz(3.0,5,120));h=.55*a+.30*b+.10*c-.55*np.exp(-tro/.05)
    pit=nz(2.0,40,260);h-=1.3*np.clip(pit-2.1,0,1);F=np.fft.fft2(h*.0042);gx=np.real(np.fft.ifft2(F*2j*np.pi*kx));gy=np.real(np.fft.ifft2(F*2j*np.pi*ky));al=np.clip(.55*a+.35*b+.25*c-1.2*np.clip(pit-2.0,0,1),-2.2,2.2)
    o=np.ascontiguousarray(np.stack([h,gx,gy,al],-1),f4);np.save(p,o);return o
TX=wall();C.sett(TX,2048)
OR=(1.,.30,.045);CY=(.06,.62,1.);GO=(1.,.66,.20);WH=(1.,.86,.66);PK=(1.,.10,.42);GR=(.16,1.,.32);VI=(.52,.20,1.)
def par(a,x,y,tm,col,I=1.,rot=0,r=.021,t0=None):return [0,x,y,np.cos(rot),np.sin(rot),a,-tm if t0 is None else t0,tm,*col,I,r]
def seg(x0,y0,x1,y1,col,I=1.,r=.018):
    L=np.hypot(x1-x0,y1-y0);return [1,x0,y0,(x1-x0)/L,(y1-y0)/L,0,0,L,*col,I,r]
def cir(x,y,R,col,I=1.,r=.018):return [2,x,y,1,0,R,0,0,*col,I,r]
cm=lambda a,b,t:tuple(mixf(np.array(a),np.array(b),t))
ZT=20.;A1,A2=5.,.25
def zoom(t):return lmix(1,ZT,ss(7.2,13.0,t)**1.0)
FAM=[(.12,VI),(.30,CY),(.75,GR),(1.9,GO),(4.6,OR),(12.,PK)]
# fountain arcs: apex x, apex y, a, half width ; ball arc
FA=[(-.56,.60,5.2),(.56,.60,5.2),(-.34,.86,17.0),(.34,.86,17.),(-.16,1.02,82.),(.16,1.02,82.)]
FB_=-.05 # nozzle height
def scene(t):
    P=[];Z=1.;an=(0,-.35);ga=0.;gs=4.
    if t<20.3:
        y0=mixf(-.40,-.62,ss(14.3,15.3,t));k=ss(5.9,6.9,t);yw=mixf(-.74,y0,k);Z=zoom(t);a=A1/Z;tm=.41*Z
        done=ss(12.85,13.15,t);fl_=np.exp(-max(t-13.,0)*2.2)*(t>=13.)
        pul=1+.05*np.sin(t*9)*np.sin(t*23.7)
        out=1-ss(19.9,20.3,t)
        P.append(par(A2,0,yw,mixf(.92,3.,k),cm(CY,GO,done),(mixf(1.,.85,k)*(1-done*.0)+1.5*fl_)*out))
        if done<1:P.append(par(a,0,y0,tm,OR,pul*(1-done)*out+1e-3))
        ga=ss(6.0,7.0,t);an=(0,y0)
    elif t<25.0:
        y0=-.62;m=ss(22.35,24.05,t);T=1.1;fl_=np.exp(-max(t-24.0,0)*2.0)*(t>=24.0)
        for i,(a,c) in enumerate(FAM):
            on=ss(20.35+i*.22,20.6+i*.22,t);aa=lmix(a,T,m);w=on*(1-ss(24.7,25.0,t))*mixf(.46,.15,ss(23.6,24.05,t));P.append(par(aa,0,y0,3.2,cm(c,GO,ss(23.5,24.05,t)),w*(1+1.3*fl_)))
        ga=.9;an=(0,y0)
    else:
        m=ss(29.7,30.65,t);m2=ss(30.6,31.25,t);T=1.15;fl_=np.exp(-max(t-31.25,0)*1.8)*(t>=31.25);fin=ss(30.3,30.7,t);ym=.25;y0=-.55
        rot=np.pi*(1-m2);YY=mixf(ym,y0,m2);he=mixf(.86,3.2,m2);b=1-ss(29.5,29.9,t);bo=ss(25.0,25.4,t)*b
        for i,(x,y,a) in enumerate(FA):
            on=ss(25.0+.12*i,25.5+.12*i,t);hw=np.sqrt((y-FB_)/a);HW=lmix(hw,he,m);lo,hi=-HW,HW
            if m<=0:
                if x<0:lo=HW-2*HW*on
                else:hi=-HW+2*HW*on
            if on>0:P.append(par(lmix(a,T,m),mixf(x,0,m),mixf(y,YY,m),hi,cm(CY,GO,fin),.34*mixf(1,.42,fin)*(1+1.2*fl_),rot=rot,r=.015+.006*m,t0=lo))
        if bo>0:P.append(seg(-.55,FB_-.03,.55,FB_-.03,VI,bo*.6));P.append(seg(0,FB_-.03,.0,FB_+.06,VI,bo*.6))
        ax,ay=.10,-.245;a=.62;s=mixf(-.88,.60,np.clip((t-26.5)/1.7,0,1));on=ss(26.3,26.6,t)
        if on>0:
            lo,hi=(-min(max(s,-.87),.60),.88) if m<=0 else (-lmix(.60,he,m),lmix(.88,he,m))
            P.append(par(lmix(a,T,m),mixf(ax,0,m),mixf(ay,YY,m),hi,cm(OR,GO,fin),.62*on*mixf(1,.24,fin)*(1+1.2*fl_),rot=rot,r=.017+.004*m,t0=lo))
            if b>0:
                fall=max(t-28.2,0);P.append(cir(ax+s,ay-a*s*s-.55*fall-1.2*fall*fall,.075,OR,on*b*.7*(1-ss(28.45,28.75,t))));P.append(seg(.56,-.52,.86,-.52,PK,on*b*.7));P.append(seg(.86,-.70,.86,-.20,WH,on*b*.35))
        ga=ss(30.9,31.3,t)*.9;an=(0,y0)
        if t>=31.3:P=[par(T,0,y0,3.2,GO,.95*(1+1.1*fl_))]
    return P,Z,an,ga
PS,PE=14.3,41.6;DT=PE-20.3;AS=3.23;OY=-.66;MA=2. # proof from PS to PE
def oldt(t):return t if t<PS else t-DT
def ppos(t):
    x=mixf(-.20,.31,ss(16.6,18.6,t))
    if t>31.2:x=mixf(.31,-.40,ss(31.3,33.3,t)) if t<33.4 else mixf(-.40,.40,ss(33.5,35.9,t))
    return x,AS*x*x
def proof(t):
    P=[];out=1-ss(41.2,41.55,t);g=1-ss(14.7,15.3,t)
    if g>0:P.append(par(lmix(A2,AS,ss(14.4,15.3,t)),0,mixf(-.40,OY,ss(14.4,15.3,t)),mixf(3,.57,ss(14.5,15.3,t)),cm(GO,OR,ss(14.6,15.3,t)),mixf(1.,.62,ss(14.4,15.3,t))))
    done=ss(35.9,36.2,t);T=AS/MA;fl_=np.exp(-max(t-36.0,0)*2.2)*(t>=36.0);hid=1-ss(37.2,37.7,t)
    if g<=0:P.append(par(AS,0,OY,.57,OR,.62*mixf(1,.55,done)*hid))
    x,y=ppos(t);on=ss(16.3,16.7,t)*(1-ss(36.6,37.0,t))
    # traced image of the scaled points
    if t>31.3:
        lo=min(ppos(u)[0] for u in np.arange(31.3,min(t,36)+.02,.04))*MA;hi=.62 if t<35.9 else .80
        lo=mixf(lo,-3,done);hi=mixf(max(hi,x*MA),3,done);P.append(par(T,0,OY,hi,GO,(.8+1.3*fl_)*out*mixf(1,.8,ss(37.5,38,t)),t0=lo))
    if on>0:
        k=mixf(0,MA,ss(19.6,21.3,t))
        if k>0:
            X,Y=x*k,y*k;P.append(seg(0,OY,X,OY+Y+1e-4,VI,.42*on,r=.010))
            v=ss(22.4,22.9,t)*on
            if v>0 and abs(X)>.02 and Y>.02:P.append(seg(X,OY+Y,X,OY,CY,.34*v,r=.009))
            h_=ss(28.4,28.9,t)*on
            if h_>0 and abs(X)>.02:P.append(seg(0,OY,X,OY,PK,.42*h_,r=.010))
            P.append(cir(X,OY+Y,.014,GO,.34*on,r=.026))
        P.append(cir(x,OY+y,.014,WH,.30*on,r=.024))
    w=ss(37.4,37.8,t)*out
    if w>0:
        m=ss(39.3,40.8,t);fin=ss(40.5,40.9,t)
        for x0,y0,ro,c in ((.42,.02,.0,CY),(-.38,.52,np.pi,PK),(-.50,-.22,.0,GR)):P.append(par(T,mixf(x0,0,m),mixf(y0,OY,m),mixf(.62,3,ss(40.3,41,t)),cm(c,GO,fin),.55*w*mixf(1,.25,fin),rot=ro*(1-m)))
    return P,lmix(ZT,16.,ss(14.4,15.3,t)),(0,mixf(-.40,OY,ss(14.4,15.3,t))),mixf(1.,.9,ss(14.4,15.3,t))
def camera(t):
    ex=.42*np.sin(t*.42-.5);ey=.10*np.sin(t*.33+.4)-.05;to=oldt(t) if t>=PE else min(t,PS);d=3.0-.16*ss(0,6,to)+.1*ss(6,8,to)-.18*ss(31.2,36,to)
    ex*=1-.45*ss(14.3,16,t)*(1-ss(40.,41.6,t))
    return ex,ey,d,ex*.16,ey*.2,.012*np.sin(t*.5)
def proj(x,y,t):
    ex,ey,d,lx,ly,rl=camera(t);f=np.array([lx-ex,ly-ey,-d]);f/=np.linalg.norm(f);r=np.array([-f[2],0,f[0]]);r/=np.linalg.norm(r);u=np.cross(r,f);v=np.array([x-ex,y-ey,.06-d]);z=v@f;a,b=v@r/z*W/2*2.84,v@u/z*W/2*2.84;c_,s_=np.cos(rl),np.sin(rl);return W/2+a*c_+b*s_,H/2-(-a*s_+b*c_)
def render(t,q=1):
    P,Z,an,ga=proof(t) if PS<=t<PE else scene(oldt(t));p=np.array(P,f4);w,h=W//q,H//q
    ex,ey,d,_,_,_=camera(t)
    c=np.array([ex,ey,d,ex*.16,ey*.2,w/2*2.84,Z,an[0],an[1],ga*1.6,4.,.012*np.sin(t*.5)],f4);o=np.zeros((h,w,3),f4);C.frame(o,w,h,c,np.ascontiguousarray(p),len(p),.055);return o
yy,xx=np.mgrid[0:H,0:W].astype(f4);VG=(1-.42*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.7)/.8,0,1)**1.2)[...,None]
g2=np.random.RandomState(1);GRN=[g2.normal(0,1.9,(H,W,1)).astype(f4) for _ in range(5)]
def bloom(c):
    s=cv2.resize(np.minimum(np.maximum(c-.75,0),6),(W//4,H//4),interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(s,(0,0),4)*.45+cv2.GaussianBlur(s,(0,0),18)*.35+cv2.GaussianBlur(s,(0,0),60)*.25;return c+.55*cv2.resize(b,(W,H))
FB='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc';FM='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def pack(im,size,sh=1.):
    a_=np.array(im,f4);al=a_[...,3:]/255;s=cv2.GaussianBlur(al[...,0],(0,0),size*.16)[...,None]*1.6+cv2.GaussianBlur(al[...,0],(0,0),size*.04)[...,None]*.7
    ys=np.where(s[...,0].max(1)>.003)[0];y0,y1=ys[0],ys[-1]+1;return y0,y1,a_[y0:y1,:,:3],al[y0:y1],np.clip(s[y0:y1]*.85*sh,0,.9)
def text(lines,size,y,path=FM,colors=None,sh=1.,cx=W/2):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);F=ImageFont.truetype(path,size,index=1)
    for i,l in enumerate(lines):d.text((cx,y+i*size*1.32),l,font=F,fill=(255,255,255,255) if not colors else colors[i],anchor='mm')
    return pack(im,size,sh)
plt.rcParams['mathtext.fontset']='cm'
def math(s,x,y,h,col=(255,255,255)):
    f=plt.figure(figsize=(12,3),dpi=200);f.text(.5,.5,s,fontsize=70,ha='center',va='center',color='w');f.patch.set_alpha(0);b=io.BytesIO();f.savefig(b,transparent=True,dpi=200);plt.close(f);b.seek(0);im=np.array(Image.open(b).convert('RGBA'));a=im[...,3];Y=np.where(a.max(1)>8)[0];X=np.where(a.max(0)>8)[0];a=a[Y[0]:Y[-1]+1,X[0]:X[-1]+1];k=h/(200*70/72.);a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
    a=np.maximum(a,(cv2.dilate(a,np.ones((4,4),np.uint8))));c=np.zeros((H,W,4),np.uint8);c[...,:3]=col;x0=int(x-a.shape[1]/2);y0=int(y-a.shape[0]/2);c[y0:y0+a.shape[0],x0:x0+a.shape[1],3]=a;return pack(Image.fromarray(c),60)
def put(o,tx,a_):
    if a_<=0:return
    y0,y1,c_,al,s=tx;r=o[y0:y1];r*=1-s*a_;r*=1-al*a_;r+=c_*al*a_
YEL=(255,214,92);ORC=(255,150,84);CYC=(120,214,255)
HOOK=text(["이 두 곡선이","완전히 똑같은","모양이라고?"],122,262,FB,[(255,255,255,255),(255,221,87,255),(255,255,255,255)],1.2)
E1=math(r'$y=5x^2$',912,985,78,ORC);E2=math(r'$y=0.25x^2$',540,1254,74,CYC)
R1=math(r'$P\,(\,x,\ ax^2\,)$',540,215,88);R2=math(r"$P'\,(\,ax,\ a\cdot ax^2\,)$",540,345,88);R3=math(r'$a\cdot ax^2=(ax)^2$',540,475,88,CYC);R4=math(r'$Y=X^2$',540,625,128,YEL)
G1=math(r'$y=ax^2+bx+c$',540,270,104);QED=text(['증명 끝!'],120,330,FB,[(255,221,87,255)],1.2)
LF=ImageFont.truetype(FB,60,index=1)
def lab(o,s_,x,y,t,col,a,dx=0,dy=0):
    if a<=0:return
    px,py=proj(x,y,t);im=Image.new('RGBA',(W,H),(0,0,0,0));ImageDraw.Draw(im).text((px+dx,py+dy),s_,font=LF,fill=(*col,255),anchor='mm');put(o,pack(im,50),a)
def prooftext(o,t):
    if not PS<=t<PE:return
    e=1-ss(35.7,36.0,t);put(o,R1,ss(17.4,17.8,t)*e);put(o,R2,ss(20.9,21.3,t)*e);put(o,R3,ss(25.7,26.1,t)*e);put(o,R4,ss(31.6,32.0,t)*e)
    put(o,QED,ss(36.0,36.12,t)*(1-ss(37.0,37.3,t)));put(o,G1,ss(37.6,38.0,t)*(1-ss(41.1,41.5,t)))
    x,y=ppos(t);on=ss(16.5,16.9,t)*(1-ss(35.6,36,t));sg=1 if x>=0 else -1;lab(o,'P',x,OY+y,t,(255,240,225),on,50*sg,14);o2=ss(20.9,21.3,t)*(1-ss(35.6,36,t));lab(o,"P′",x*MA,OY+y*MA,t,YEL,o2,58*sg,-10)
    lab(o,'×a',x*1.5,OY+y*1.5,t,(205,160,255),ss(19.9,20.4,t)*(1-ss(31.0,31.3,t)),-66,-26);lab(o,'ax',x,OY,t,(255,130,170),ss(28.6,29,t)*(1-ss(31.,31.3,t)),0,48);lab(o,'(ax)²',x*MA,OY+y,t,CYC,ss(26,26.4,t)*(1-ss(31.,31.3,t)),98,0)
    lab(o,'y=ax²',-.42,OY+AS*.42**2,t,ORC,ss(15.6,16.,t)*(1-ss(31.,31.3,t)),-125,10)
ST=text(["딱 겹침!"],120,470,FB,[(255,221,87,255)],1.2);BIG=text(["모든 이차함수 그래프는","크기만 다른 닮은꼴"],84,330,FB,[(255,255,255,255),(255,221,87,255)],1.2);FIN=text(["포물선은 전부","한 가지 모양"],116,330,FB,[(255,255,255,255),(255,221,87,255)],1.2)
CAP=[(.3,2.6,["뾰족한 곡선과, 납작한 곡선"]),(3.05,2.9,["사실 이 둘은,","완전히 똑같은 모양입니다"]),(6.3,.95,["못 믿겠죠?"]),(7.4,2.6,["뾰족한 쪽을,","그대로 확대해 볼게요"]),(10.6,1.6,["점점 벌어지더니,"]),(12.9,1.5,["딱, 겹칩니다"]),(20.5,2.1,["그래서 모든 이차함수 그래프는,"]),(22.62,2.1,["크기만 다른 닮은꼴입니다"]),(25.2,1.4,["분수의 물줄기도,"]),(26.65,1.65,["던진 공이 그리는 길도,"]),(28.35,2.1,["같은 곡선의 한 조각이죠"]),(31.2,1.25,["세상에 포물선은,"]),(32.5,2.6,["딱 한 가지 모양뿐입니다"])]
CAP=[c if c[0]<PS else (c[0]+DT,c[1],c[2]) for c in CAP]+[(14.7,1.3,["그럼, 증명해 볼까요?"]),(16.2,2.8,["곡선 위에,","아무 점이나 하나 고르고"]),(19.3,2.6,["원점에서 a배만큼","멀리 보냅니다"]),(22.3,3.45,["새 점의 세로는,","a 곱하기 ax²"]),(25.8,2.4,["묶으면, (ax)의 제곱이죠"]),(28.4,2.5,["그런데 새 점의 가로가,","바로 ax"]),(31.1,2.8,["그러니 세로는,","언제나 가로의 제곱입니다"]),(34.2,2.7,["어느 점을 골라도 똑같으니까,","증명 끝"]),(37.2,4.1,["위치가 다르거나 뒤집힌 것도,","옮기고 돌리면 겹쳐집니다"])]
CAPT=[(a,b,text(l,60,1478 if len(l)==2 else 1515)) for a,b,l in CAP]
FZ=ImageFont.truetype(FB,92,index=1);FZ2=ImageFont.truetype(FM,44,index=1)
def counter(o,t):
    a=ss(7.1,7.5,t)*(1-ss(14.0,14.4,t))
    if a<=0:return
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);z=zoom(t);d.text((W/2,300),f'×{z:.1f}' if z<9.95 else f'×{z:.0f}',font=FZ,fill=(255,255,255,255),anchor='mm');d.text((W/2,220),'확대',font=FZ2,fill=(*ORC,255),anchor='mm');put(o,pack(im,70),a)
def fr(i,q=1):
    t=i/FPS;c=render(t,q)
    if q>1:c=cv2.resize(c,(W,H))
    c=bloom(c)*1.08;im=film(np.clip(c,0,40).astype(f4),1.05).astype(f4);o=im*VG+GRN[(i*3)%5]
    put(o,HOOK,1-ss(5.6,5.95,t));put(o,E1,ss(.0,.01,t+.02)*(1-ss(7.0,7.4,t)));put(o,E2,1-ss(5.8,6.1,t));counter(o,t);put(o,ST,ss(13.0,13.12,t)*(1-ss(14.2,14.5,t)))
    prooftext(o,t);to=oldt(t) if t>=PE else (t if t<PS else 14.9);put(o,BIG,ss(22.6,23.,to)*(1-ss(24.7,25.,to)));put(o,FIN,ss(32.4,32.8,to))
    for a_,b_,x in CAPT:
        if a_-.02<=t<=a_+b_:put(o,x,min(ss(a_-.02,a_+.12,t),1-ss(a_+b_-.15,a_+b_,t)))
    return np.clip(o,0,255).astype(np.uint8)
if __name__=='__main__':
    import time
    if sys.argv[1]=='still':
        L=[]
        for x in sys.argv[2].split(','):
            t0=time.time();im=fr(int(float(x)*FPS),int(os.environ.get('Q','1')));print(x,round(time.time()-t0,1),flush=True);cv2.imwrite(f's_{x}.jpg',im[...,::-1],[1,93]);L.append(cv2.resize(im,(432,768),interpolation=cv2.INTER_AREA))
        m=int(sys.argv[3])
        while len(L)%m:L.append(L[0]*0)
        cv2.imwrite('p.jpg',np.vstack([np.hstack(L[i:i+m]) for i in range(0,len(L),m)])[...,::-1])
    else:
        a0,b0=int(sys.argv[1]),int(sys.argv[2]);out=sys.argv[3]
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 17 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 tmp_{out}'.split(),stdin=subprocess.PIPE)
        for i in range(a0,b0):p.stdin.write(fr(i).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename('tmp_'+out,out)
