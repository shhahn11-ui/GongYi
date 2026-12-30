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
AT=[.3,4.15,8.75,11.5,14.6,18.2,24.1,25.95,28.8,32.5,37.6]
C=[(1,0,1.75,["납작한 꽃 같지만, 사실은"]),(1,1.77,4.35,["지름 약 300m짜리 공이에요"]),(2,0,2.5,["빛줄기 하나를,","끝까지 따라가 보면"]),(3,0,2.75,["그 끝에는,","불타는 작은 구슬이 있습니다"]),(4,0,1.5,["구슬은 여러 겹이라,"]),(4,1.52,3.4,["타들어 갈수록 색이 바뀌어요"]),(5,0,1.65,["빨강은 스트론튬"]),(5,1.67,2.84,["초록은 바륨"]),(5,2.86,4.05,["파랑은 구리"]),(5,4.07,5.5,["금속이 내는 빛이죠"]),(6,0,1.7,["이제, 시간을 되감아 볼까요?"]),(7,0,2.6,["온 하늘의 구슬이,","제자리로 돌아오면"]),(8,0,1.62,["수박만 한 공 하나."]),(8,1.64,3.4,["겨우 30cm예요"]),(9,0,2.15,["구슬을 둥글게 담았기 때문에,"]),(9,2.17,4.0,["하늘에서도 둥글게 피어나죠"]),(10,0,1.52,["밤하늘의 저 꽃은,"]),(10,1.54,3.37,["누군가 손으로 하나하나,"]),(10,3.39,5.1,["심어 둔 꽃이었습니다"])]
CAPT=[(AT[i]+a,AT[i]+b,text(l,62,1440 if len(l)==2 else 1480)) for i,a,b,l in C]
HOOK=text(["이 불꽃을 멈추고,","속으로 들어가면","뭐가 나올까?"],112,1085,FB,[WH,YL,WH],1.25)
import drv
F1=ImageFont.truetype(FB,64,index=1)
def gauge(o,t):
    for a0,b0,L,lb,y in ((5.3,8.5,300.,"약 300m",1235),(29.0,32.1,.30,"약 30cm",1240)):
        a=float(ss(a0,a0+.3,t)*(1-ss(b0-.3,b0,t)))
        if a<=0:continue
        l=L/drv.DD(t)*1488*float(ss(a0,a0+.7,t));im=Image.new('RGBA',(W,200),(0,0,0,0));g=ImageDraw.Draw(im);x0,x1=W/2-l/2,W/2+l/2;g.line((x0,50,x1,50),fill=WH,width=6)
        for x in (x0,x1):g.line((x,32,x,68),fill=WH,width=6)
        g.text((W/2,112),lb,font=F1,fill=YL,anchor='mm');y0,y1,c_,al,s=lay(im,44);r=o[y+y0:y+y1];r*=1-s*a;r*=1-al*a;r+=c_*al*a
EAR=[(18.25,19.75,text(["스트론튬 Sr"],88,590,FB,[(255,120,95,255)],1.2)),(19.9,20.95,text(["바륨 Ba"],88,590,FB,[(130,255,140,255)],1.2)),(21.1,22.9,text(["구리 Cu"],88,590,FB,[(135,175,255,255)],1.2))]
def tag(o,t):pass
yy,xx=np.mgrid[0:H,0:W].astype(f4);VG=(1-.30*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.7)/.8,0,1)**1.2)[...,None];g2=np.random.RandomState(1);GR=[g2.normal(0,1.7,(H,W,1)).astype(f4) for _ in range(5)]
def out(k):
    t=k/FPS;im=RD.last(k).astype(f4);o=im*VG+GR[(k*3)%5];put(o,HOOK,float(max(1-ss(3.65,3.95,t),0)));gauge(o,t);tag(o,t)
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
