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
AT=[.3,4.3,6.6,10.1,14.7,19.5,22.3,25.3,28.4,32.8,35.9,39.7]
C=[(1,0,1.9,["노란 레몬 속으로 들어가 볼게요"]),(2,0,3.1,["매끈하던 노란색이, 점으로","흩어지기 시작하죠"]),(3,0,2.83,["그런데 노란 불빛은","어디에도 없어요"]),(3,2.85,4.5,["빨강과 초록뿐이에요"]),(4,0,2.28,["둘이 너무 작고 촘촘해서,"]),(4,2.3,4.6,["우리 눈이 노랑으로","섞어 보는 거예요"]),(5,0,2.6,["하얀 부분은, 파랑까지","모두 켜진 곳"]),(6,0,2.8,["까만 부분은,","아예 불이 꺼진 곳이에요"]),(7,0,2.6,["이제 빨간 등불 하나","속으로 들어가면"]),(8,0,1.57,["위에서는 전자가,"]),(8,1.59,4.3,["아래에서는 전자의","빈자리가 다가오고"]),(9,0,2.2,["둘이 만나는 순간,","빛이 태어나요"]),(10,0,3.6,["이런 등불 수백만 개가,","레몬 한 조각을 그려 낸 거죠"]),(11,0,1.5,["화면 속 노란색은,"]),(11,1.52,4.1,["우리 눈이 만들어 낸","색이었습니다"])]
CAPT=[(AT[i]+a,AT[i]+b,text(l,62,1440 if len(l)==2 else 1480)) for i,a,b,l in C]
HOOK=text(["지금 보고 있는","이 화면을 끝까지","확대하면?"],118,215,FB,[WH,YL,WH],1.25)
import drv,nd
F1=ImageFont.truetype(FB,60,index=1);F2=ImageFont.truetype(FM,38,index=1);F3=ImageFont.truetype(FM,32,index=1);F4=ImageFont.truetype(FB,66,index=1)
def blit(o,im,y,a,size=44):
    y0,y1,c_,al,s=lay(im,size);r=o[y+y0:y+y1];r*=1-s*a;r*=1-al*a;r+=c_*al*a
NM=[(4.6,8.2,'레몬 사진'),(8.2,26.3,'화면 속 불빛들'),(26.3,28.2,'빨간 등불 하나'),(28.2,35,'빛이 태어나는 층'),(35,37.0,'화면 속 불빛들'),(37.0,99,'레몬 사진')]
def gauge(o,t):
    a=float(ss(4.6,4.95,t)*(1-ss(27.45,27.75,t))+ss(28.6,28.9,t)*(1-ss(34.3,34.6,t))+ss(35.2,35.4,t)*(1-ss(37.9,38.3,t)))
    if a<=0:return
    wd=(float(nd.D_(t))*1e-6 if 28.2<t<34.95 else float(drv.D_(t)))*.726;px=W/wd;best=max((m*10.**e for e in range(-8,3) for m in (1,2,5) if m*10.**e*px<455),default=1);L=best*px;nm=[n for x,y,n in NM if x<=t<y][0];lb=f'{best:.7f}'.rstrip('0').rstrip('.')+' mm'
    im=Image.new('RGBA',(W,260),(0,0,0,0));g=ImageDraw.Draw(im);g.text((W/2,60),nm,font=F1,fill=YL,anchor='mm');x0,x1=W/2-L/2,W/2+L/2;y=126;g.line((x0,y,x1,y),fill=WH,width=6)
    for x in (x0,x1):g.line((x,y-14,x,y+14),fill=WH,width=6)
    g.text((W/2,y+46),lb,font=F2,fill=WH,anchor='mm');blit(o,im,170,a)
RD_=(255,92,80,255);GN=(110,240,120,255);BL_=(130,150,255,255);GY=(190,195,210,255)
def rich(parts,y,size=66):
    F=ImageFont.truetype(FB,size,index=1);im=Image.new('RGBA',(W,H),(0,0,0,0));g=ImageDraw.Draw(im);w=sum(F.getlength(p) for p,_ in parts);x=W/2-w/2
    for p,c in parts:g.text((x,y),p,font=F,fill=c,anchor='lm');x+=F.getlength(p)
    return lay(im,size,1.15)
RT=[(12.95,18.6,rich([("빨강",RD_),(" + ",WH),("초록",GN),(" = ",WH),("노랑",YL)],455)),(20.3,22.1,rich([("빨강",RD_),(" + ",WH),("초록",GN),(" + ",WH),("파랑",BL_),(" = ",WH),("하양",WH)],455)),(23.4,25.2,rich([("모두 꺼짐",GY),(" = ",WH),("까망",GY)],455)),
 (28.9,33.0,rich([("전자 ↓",(130,215,255,255))],470,62)),(30.0,33.0,rich([("전자의 빈자리 ↑",(255,190,90,255))],1310,62)),(28.9,34.2,text(["※ 색은 이해를 돕기 위해 넣었어요"],32,1610))]
yy,xx=np.mgrid[0:H,0:W].astype(f4);VG=(1-.30*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.7)/.8,0,1)**1.2)[...,None];g2=np.random.RandomState(1);GR=[g2.normal(0,1.7,(H,W,1)).astype(f4) for _ in range(5)]
def sg(y,a,b,q):return 1/(1+np.exp(-(y-a)/q))/(1+np.exp((y-b)/q))
SH=(np.clip(1-((xx/W-.5)/.52)**4,0,1)*(.50*sg(yy,1395,1570,30)+.42*sg(yy,190,500,34)))[...,None]
def out(k):
    t=k/FPS;im=RD.last(k).astype(f4);o=im*VG+GR[(k*3)%5];u_=float(ss(8.6,9.6,t)*(1-ss(16.0,16.6,t))+ss(18.7,19.5,t)*(1-ss(27.3,27.8,t))+ss(28.6,29.0,t)*(1-ss(34.2,34.6,t))+ss(35.7,36.1,t)*(1-ss(36.6,37.0,t)))
    if u_>0:o*=1-SH*u_
    put(o,HOOK,float(max(1-ss(3.9,4.2,t),0)));gauge(o,t)
    for a,b,x in CAPT:
        if a-.02<=t<=b:put(o,x,float(min(ss(a,a+.13,t),1-ss(b-.13,b,t))))
    for a,b,x in RT:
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
