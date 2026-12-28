# clean plates -> rewind + captions + ruler + grain. python3 comp.py a b out | still t,.. cols
import numpy as np,cv2,sys,os,subprocess,glob
from PIL import Image,ImageDraw,ImageFont
from scipy.interpolate import PchipInterpolator as PI_
W,H=1080,1920;FPS=30;f4=np.float32
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
CL=sorted((int(f[1:5]),f) for f in glob.glob('c????.mp4'))
class Rd:
    def __init__(s):s.f=None
    def get(s,i):
        a,f=[c for c in CL if c[0]<=i][-1]
        if s.f!=f or i<s.i:s.c=cv2.VideoCapture(f);s.f=f;s.i=a
        while s.i<=i:ok,im=s.c.read();s.i+=1;assert ok,(i,f);s.l=im
        return s.l[...,::-1]
    def last(s,i):return s.l[...,::-1] if s.f and s.i==i+1 and [c for c in CL if c[0]<=i][-1][1]==s.f else s.get(i)
RD=Rd()
FB='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc';FM='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def lay(im,size,sh=1.):
    a_=np.array(im,f4);al=a_[...,3:]/255;s=cv2.GaussianBlur(al[...,0],(0,0),size*.16)[...,None]*1.7+cv2.GaussianBlur(al[...,0],(0,0),size*.04)[...,None]*.8;ys=np.where(s[...,0].max(1)>.003)[0];y0,y1=ys[0],ys[-1]+1;return y0,y1,a_[y0:y1,:,:3],al[y0:y1],np.clip(s[y0:y1]*.85*sh,0,.92)
def text(lines,size,y,path=FM,colors=None,sh=1.):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);F=ImageFont.truetype(path,size,index=1)
    for i,l in enumerate(lines):d.text((W/2,y+i*size*1.30),l,font=F,fill=(255,255,255,255) if not colors else colors[i],anchor='mm')
    return lay(im,size,sh)
def put(o,tx,a_):
    if a_<=0:return
    y0,y1,c_,al,s=tx;r=o[y0:y1];r*=1-s*a_;r*=1-al*a_;r+=c_*al*a_
YL=(255,221,87,255);WH=(255,)*4
AT=[.3,3.2,5.6,10.6,14.5,21.0,24.3,27.9,34.4,37.7]
C=[(1,0,2.2,["하늘로, 1,000m쯤 올라가 보면"]),(2,0,2.32,["땅에 가려졌던 아래쪽이","이어지고"]),(2,2.34,4.7,["무지개는 동그란","고리가 됩니다"]),(3,0,1.35,["이제 시간을 멈추고"]),(3,1.37,3.6,["빗방울 하나로","다가가 볼게요"]),(4,0,2.57,["햇빛은 방울로 들어가며","꺾이고"]),(4,2.59,4.5,["뒷면에서 한 번","튕긴 뒤"]),(4,4.52,6.4,["색깔별로","갈라져 나와요"]),(5,0,3.0,["빨강은 약 42°,","보라는 약 40°로요"]),(6,0,3.4,["그래서 방울 하나가 내 눈에","보내는 색은 단 하나"]),(7,0,3.46,["위쪽 방울은 빨강,","아래쪽 방울은 보라"]),(7,3.48,6.1,["수많은 방울이 모여","무지개가 되죠"]),(8,0,3.0,["옆 사람은, 다른 방울이","보낸 빛을 봐요"]),(9,0,2.32,["그러니 지금 보이는","저 무지개는"]),(9,2.34,5.3,["세상에서 나만 보는","무지개입니다"])]
CAPT=[(AT[i]+a,AT[i]+b,text(l,62,1440 if len(l)==2 else 1480)) for i,a,b,l in C]
HOOK=text(["무지개의","나머지 반쪽은","어디에 있을까?"],118,215,FB,[WH,YL,WH],1.25)
import drv
F1=ImageFont.truetype(FB,64,index=1);F2=ImageFont.truetype(FM,38,index=1);F3=ImageFont.truetype(FM,33,index=1)
def blit(o,im,y,a,size=44):
    y0,y1,c_,al,s=lay(im,size);r=o[y+y0:y+y1];r*=1-s*a;r*=1-al*a;r+=c_*al*a
def alt(o,t):
    a=float(ss(3.5,3.8,t)*(1-ss(10.0,10.4,t)))
    if a<=0:return
    h=drv.ALT(t);h=h if h<10 else round(h/10)*10 if h>100 else h;h=min(h,1000) if t<10.4 else 1000
    im=Image.new('RGBA',(W,200),(0,0,0,0));g=ImageDraw.Draw(im);g.text((W/2,50),"높이",font=F2,fill=WH,anchor='mm');g.text((W/2,110),f'약 {int(h):,}m',font=F1,fill=YL,anchor='mm');blit(o,im,150,a)
def size_(o,t):
    a=float(ss(14.6,14.9,t)*(1-ss(23.8,24.2,t)))
    if a<=0:return
    im=Image.new('RGBA',(W,220),(0,0,0,0));g=ImageDraw.Draw(im);g.text((W/2,60),"빗방울 하나",font=F1,fill=YL,anchor='mm');g.text((W/2,126),"지름 약 2mm",font=F2,fill=WH,anchor='mm')
    if t>19.2:g.text((W/2,182),"※ 색이 갈라지는 폭은 보기 쉽게 키웠어요",font=F3,fill=(235,235,235,int(255*ss(19.2,19.5,t))),anchor='mm')
    blit(o,im,150,a)
def proj(X,t):
    m,g,f,D=drv.setup(t);P,A,B,V=g[0:3],g[3:6],g[6:9],g[9:12];q=np.array(X)-P;z=q@V;return np.array([W/2+q@A/z*f,H/2+q@B/z*f])
RED_=(255,96,70,255);VIO=(190,160,255,255)
def angle(o,t):
    a=float(ss(20.9,21.3,t)*(1-ss(23.7,24.0,t)))
    if a<=0:return
    R=drv.RAY;p2=R[0,9:12];e0=proj(p2,t);su=proj(p2-drv.AS*3,t);re=proj(p2+(R[0,12:15]-p2)*.05,t);vi=proj(p2+(R[17,12:15]-p2)*.05,t)
    im=Image.new('RGBA',(W,900),(0,0,0,0));g=ImageDraw.Draw(im);y0=700;o_=np.array([0,y0]);an=lambda q:np.degrees(np.arctan2(*(q-e0)[::-1]))%360
    d=(su-e0)/np.linalg.norm(su-e0)
    for k in range(9,34):
        if k%2:p,q=e0+d*k*17-o_,e0+d*(k*17+15)-o_;g.line((*p,*q),fill=(255,255,255,235),width=5)
    def arc(r,q,c):
        x,y=e0-o_;A0,A1=an(q),an(su);g.arc((x-r,y-r,x+r,y+r),min(A0,A1),max(A0,A1),fill=c,width=6)
    arc(285,re,RED_);u=float(ss(22.1,22.4,t))
    if u>0:arc(235,vi,VIO[:3]+(int(255*u),))
    g.text((250,1335-y0),"빨강 약 42°",font=F1,fill=RED_,anchor='lm')
    g.text((46,985-y0+0),"보라 약 40°",font=F1,fill=VIO[:3]+(int(255*u),),anchor='lm');g.text((46,835-y0),"햇빛이 온 쪽",font=F2,fill=WH,anchor='lm')
    blit(o,im,y0,a)
def band(o,t):
    a=float(ss(28.4,28.8,t)*(1-ss(31.1,31.4,t)))
    if a<=0:return
    f=drv.FC(t);hy=lambda e:H/2-np.tan(np.radians(e-drv.PT(t)))*f
    im=Image.new('RGBA',(W,700),(0,0,0,0));g=ImageDraw.Draw(im);y1=hy(42.1-14)-600;y2=hy(40.75-14)-600
    g.text((W/2,y1-95),"위쪽 = 빨강",font=F1,fill=RED_,anchor='mm')
    u=float(ss(29.7,30.0,t))
    if u>0:g.text((W/2,y2+95),"아래쪽 = 보라",font=F1,fill=VIO[:3]+(int(255*u),),anchor='mm')
    blit(o,im,600,a)
# sunlit rain, held still when time stops
q_=np.random.RandomState(4);RX=q_.rand(150)*W*1.1-50;RY=q_.rand(150);RZ=q_.uniform(.35,1.,150)
def rain(o,t):
    a=float((1-ss(10.6,11.3,t)) if t<20 else ss(34.2,35.6,t))
    if a<=0:return
    T=drv.tm_(t);v=(drv.tm_(t+.01)-drv.tm_(t-.01))/.02;m=np.zeros((H,W),f4)
    for x,y,z in zip(RX,RY,RZ):
        Y=((y+T*1.9*z*1.35)%1.15-.08)*H;L=(8+88*z*v);cv2.line(m,(int((x+L*.03)*8),int((Y-L)*8)),(int(x*8),int(Y*8)),float(.10+.17*z*z),2 if z>.75 else 1,cv2.LINE_AA,3)
    m=cv2.GaussianBlur(m,(0,0),.9)[...,None]*a;o*=1-m;o+=m*np.array([255,246,228],f4)
yy,xx=np.mgrid[0:H,0:W].astype(f4);VG=(1-.30*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.7)/.8,0,1)**1.2)[...,None];g2=np.random.RandomState(1);GR=[g2.normal(0,1.7,(H,W,1)).astype(f4) for _ in range(5)]
def out(k):
    t=k/FPS;im=RD.last(k).astype(f4);o=im*VG+GR[(k*3)%5];rain(o,t);put(o,HOOK,float(max(1-ss(2.85,3.15,t),0)));alt(o,t);size_(o,t);angle(o,t);band(o,t)
    for a,b,x in CAPT:
        if a-.02<=t<=b:put(o,x,float(min(ss(a,a+.13,t),1-ss(b-.13,b,t))))
    return np.clip(o,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='still':
        L=[]
        for x in sys.argv[2].split(','):im=out(int(float(x)*FPS))[...,::-1];cv2.imwrite(f'f_{x}.jpg',im,[1,93]);L.append(cv2.resize(im,(540,960),interpolation=cv2.INTER_AREA))
        m=int(sys.argv[3])
        while len(L)%m:L.append(L[0]*0)
        cv2.imwrite('p.jpg',np.vstack([np.hstack(L[i:i+m]) for i in range(0,len(L),m)]))
    else:
        a,b,f=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset medium -crf 20 -maxrate 9.5M -bufsize 16M -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 tmp_{f}'.split(),stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(out(i).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename('tmp_'+f,f)
