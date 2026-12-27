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
AT=[.3,3.55,5.4,8.5,11.8,14.8,19.5,23.6,29.7,35.0,38.7]
C=[(1,0,1.5,["바늘 끝으로 내려가 볼게요"]),(2,0,1.36,["매끈해 보이던 판에,"]),(2,1.38,2.95,["가느다란 홈이 나타나죠"]),(3,0,1.88,["시간을 약 2,000배 늦추고,"]),(3,1.9,3.15,["더 가까이 가 보면"]),(4,0,2.7,["홈 하나의 폭은,","머리카락보다도 좁아요"]),(5,0,2.52,["그 속은,","구불구불한 골짜기"]),(5,2.54,4.5,["이 굴곡이 바로, 노래예요"]),(6,0,2.07,["크고 느린 굽이는","낮은 소리"]),(6,2.09,3.95,["촘촘한 물결은","높은 소리"]),(7,0,2.44,["왼쪽 벽에는","왼쪽 귀의 소리"]),(7,2.46,5.95,["오른쪽 벽에는 오른쪽 귀의","소리가 새겨져 있어요"]),(8,0,3.26,["다이아몬드 바늘이","이 골짜기를 따라 떨리면"]),(8,3.28,5.1,["그 떨림이 노래가 됩니다"]),(9,0,3.5,["이런 홈이, 판 한 면에","400m 넘게 이어져 있어요"]),(10,0,1.61,["우리가 듣던 그 노래는"]),(10,1.63,4.9,["손끝으로 만질 수 있는","골짜기였습니다"])]
CAPT=[(AT[i]+a,AT[i]+b,text(l,62,1440 if len(l)==2 else 1480)) for i,a,b,l in C]
HOOK=text(["이 까만 판,","노래는 대체","어디에 있을까?"],118,215,FB,[WH,YL,WH],1.25)
import drv
NM=[(6.6,9.2,'바늘 끝'),(9.2,14.4,'홈'),(14.4,34.6,'홈 속'),(34.6,99,'바늘 끝')]
F1=ImageFont.truetype(FB,60,index=1);F2=ImageFont.truetype(FM,38,index=1)
def gauge(o,t):
    a=float(ss(6.6,6.95,t)*(1-ss(36.2,36.6,t)))
    if a<=0:return
    wd=float(np.exp(drv.lD(t)))*.726;px=W/wd;best=max((m*10.**e for e in range(-5,3) for m in (1,2,5) if m*10.**e*px<455),default=1);L=best*px;nm=[n for x,y,n in NM if x<=t<y][0];lb=f'{best:.5f}'.rstrip('0').rstrip('.')+' mm'
    im=Image.new('RGBA',(W,260),(0,0,0,0));g=ImageDraw.Draw(im);g.text((W/2,60),nm,font=F1,fill=YL,anchor='mm');x0,x1=W/2-L/2,W/2+L/2;y=126;g.line((x0,y,x1,y),fill=WH,width=6)
    for x in (x0,x1):g.line((x,y-14,x,y+14),fill=WH,width=6)
    g.text((W/2,y+46),lb,font=F2,fill=WH,anchor='mm');y0,y1,c_,al,s=lay(im,44);r=o[170+y0:170+y1];r*=1-s*a;r*=1-al*a;r+=c_*al*a
EAR=[(23.9,25.9,text(["◀ 왼쪽"],92,0+1010,FB,[(120,255,215,255)],1.2),-280),(26.3,28.9,text(["오른쪽 ▶"],92,1010,FB,[(255,150,120,255)],1.2),270)]
def shift(tx,dx):
    y0,y1,c_,al,s=tx;return y0,y1,np.roll(c_,dx,1),np.roll(al,dx,1),np.roll(s,dx,1)
EAR=[(a,b,shift(x,dx)) for a,b,x,dx in EAR]
def hairx(t,SY=850):
    P,C,D,S,*_=drv.setup(t);y=np.linspace(-1.2,.6,400);X=np.stack([-.30+.10*np.sin((y+S)*.9+.4)+.05*np.sin((y+S)*2.3),y,.0335+.01*(1+np.sin((y+S)*1.7))],1)
    q=(X-P)@C.T;ok=q[:,2]>.05;q=q[ok];sx=W/2+q[:,0]/q[:,2]*1488;sy=H/2+q[:,1]/q[:,2]*1488;i=np.argmin(abs(sy-SY));return float(sx[i])
def tag(o,t):
    a=float(ss(9.3,9.7,t)*(1-ss(12.5,12.9,t)))
    if a<=0:return
    x=hairx(t)+30;im=Image.new('RGBA',(W,200),(0,0,0,0));g=ImageDraw.Draw(im);g.line((x,70,x+62,70),fill=YL,width=6);g.polygon([(x-12,70),(x+14,54),(x+14,86)],fill=YL);g.text((x+76,70),"머리카락",font=F1,fill=YL,anchor='lm');g.text((x+78,128),"굵기 약 0.07mm",font=F2,fill=WH,anchor='lm')
    y0,y1,c_,al,s=lay(im,44);r=o[780+y0:780+y1];r*=1-s*a;r*=1-al*a;r+=c_*al*a
yy,xx=np.mgrid[0:H,0:W].astype(f4);VG=(1-.30*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.7)/.8,0,1)**1.2)[...,None];g2=np.random.RandomState(1);GR=[g2.normal(0,1.7,(H,W,1)).astype(f4) for _ in range(5)]
def out(k):
    t=k/FPS;im=RD.last(k).astype(f4);o=im*VG+GR[(k*3)%5];put(o,HOOK,float(max(1-ss(3.15,3.45,t),0)));gauge(o,t);tag(o,t)
    for a,b,x in CAPT:
        if a-.02<=t<=b:put(o,x,float(min(ss(a,a+.13,t),1-ss(b-.13,b,t))))
    for a,b,x in EAR:
        if a<=t<=b:put(o,x,float(min(ss(a,a+.25,t),1-ss(b-.25,b,t))))
    return np.clip(o,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='still':
        L=[]
        for x in sys.argv[2].split(','):im=out(int(float(x)*FPS))[...,::-1];cv2.imwrite(f'f_{x}.jpg',im,[1,93]);L.append(cv2.resize(im,(540,960),interpolation=cv2.INTER_AREA))
        m=int(sys.argv[3])
        while len(L)%m:L.append(L[0]*0)
        cv2.imwrite('p.jpg',np.vstack([np.hstack(L[i:i+m]) for i in range(0,len(L),m)]))
    else:
        a,b,f=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset medium -crf 20 -maxrate 14M -bufsize 20M -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 tmp_{f}'.split(),stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(out(i).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename('tmp_'+f,f)
