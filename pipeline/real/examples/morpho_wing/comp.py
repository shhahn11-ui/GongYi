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
AT=[.35,4.0,8.0,11.5,15.2,18.9,23.8,27.2,30.9,36.5,39.3]
C=[(0,3.3,9,None),(1,0,1.55,["날개에 묻은 가루는,"]),(1,1.55,3.3,["기와처럼 겹쳐진 비늘이에요"]),(2,0,2.85,["비늘 한 장의 폭은,","약 0.1mm"]),(3,0,3.0,["더 들어가면,","나란히 뻗은 산맥이 나타나죠"]),(4,0,2.95,["옆에서 보면,","나무를 닮은 나노 숲입니다"]),(5,0,1.9,["빛이 층층이 부딪히면,"]),(5,1.94,4.6,["파란빛만 서로 힘을 합쳐","튕겨 나오고"]),(6,0,2.85,["나머지 색은,","어두운 바닥이 삼켜 버려요"]),(7,0,2.1,["그럼 이 틈을,","알코올로 채우면?"]),(8,0,2.6,["파란 날개가,","초록으로 변합니다"]),(8,2.65,4.85,["마르면, 다시 파랗게","돌아오죠"]),(9,0,2.3,["날개를 접으면,","뒷면은 그냥 갈색"]),(10,0,2.24,["이 눈부신 파랑은,","색이 아니라"]),(10,2.28,3.75,["모양이었습니다"])][1:]
CAPT=[(AT[i]+a,AT[i]+b,text(l,62,1440 if len(l)==2 else 1480)) for i,a,b,l in C]
HOOK=text(["이 파란 나비엔","파란색이","없다고?"],122,228,FB,[WH,YL,WH],1.25)
# field width in mm at the subject
_t=np.array([4.2,5.2,6.3,7.6,8.6,9.6,11.2,12.6,13.7,14.5,14.7,15.5,16.4,17.4,18.6,20,22,24,26,27.6,28.3,28.9,29.5,30.3,31.1,31.9,32.7,33.6]);_d=np.array([48,8.5,2.0,.95,.62,.205,.140,.048,.0225,.0190,.0168,.0105,.0066,.0048,.0047,.0041,.0036,.0034,.0035,.0043,.005,.0086,.019,.30,3.6,34,72,98])
LG=PI_(_t,np.log(_d*.726))
NM=[(4.2,5.3,'나비 날개'),(5.3,8.0,'비늘'),(8.0,11.3,'비늘 한 장'),(11.3,14.9,'비늘 표면'),(14.9,29.6,'나노 숲'),(29.6,31.2,'비늘'),(31.2,99,'나비 날개')]
F1=ImageFont.truetype(FB,60,index=1);F2=ImageFont.truetype(FM,38,index=1)
def gauge(o,t):
    a=float(ss(4.3,4.65,t)*(1-ss(32.7,33.1,t)))
    if a<=0:return
    wd=float(np.exp(LG(t)));px=W/wd;best=max((m*10.**e for e in range(-5,3) for m in (1,2,5) if m*10.**e*px<455),default=1);L=best*px;nm=[n for x,y,n in NM if x<=t<y][0];lb=f'{best:.5f}'.rstrip('0').rstrip('.')+' mm'
    im=Image.new('RGBA',(W,260),(0,0,0,0));g=ImageDraw.Draw(im);g.text((W/2,60),nm,font=F1,fill=YL,anchor='mm');x0,x1=W/2-L/2,W/2+L/2;y=126;g.line((x0,y,x1,y),fill=WH,width=6)
    for x in (x0,x1):g.line((x,y-14,x,y+14),fill=WH,width=6)
    g.text((W/2,y+46),lb,font=F2,fill=WH,anchor='mm');y0,y1,c_,al,s=lay(im,44);r=o[170+y0:170+y1];r*=1-s*a;r*=1-al*a;r+=c_*al*a
yy,xx=np.mgrid[0:H,0:W].astype(f4);VG=(1-.30*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.7)/.8,0,1)**1.2)[...,None];g2=np.random.RandomState(1);GR=[g2.normal(0,1.7,(H,W,1)).astype(f4) for _ in range(5)]
def out(k):
    t=k/FPS;im=RD.last(k).astype(f4);o=im*VG+GR[(k*3)%5];put(o,HOOK,float(max(1-ss(3.5,3.8,t),0)));gauge(o,t)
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
        a,b,f=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset medium -crf 20 -maxrate 14M -bufsize 20M -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 tmp_{f}'.split(),stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(out(i).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename('tmp_'+f,f)
