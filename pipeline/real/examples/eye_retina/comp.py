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
RD=Rd();R0,R1,S0,S1=1137,1191,1132,int(os.environ.get('S1','124'))
def srcpos(k):
    u=np.clip((k-R0)/(R1-R0),0,1);return S0-(S0-S1)*float(PI_([0,.12,.85,1],[0,.03,.955,1])(u))
def rewind(k):
    a,b=srcpos(k),srcpos(k+.8);n=int(np.clip(abs(a-b)/2,2,7));ix=sorted({int(round(a+(b-a)*j/n)) for j in range(n)});o=0
    for i in ix:o=o+(RD.get(i).astype(f4)/255)**2.2
    im=(o/len(ix))**(1/2.2)*255;u=ss(R1-7,R1,k)
    if u>0:im=im*(1-u)+RD.get(R1).astype(f4)*u
    return im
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
AT=[.35,4.5,9.2,13.4,15.95,19.3,24.6,28.9,34.2,38.95]
C=[(1,0,1.58,["가까이서 본 홍채"]),(1,1.62,4.3,["실처럼 얽힌 섬유가,","협곡을 이루죠"]),(2,0,2.1,["가운데 검은 눈동자는,"]),(2,2.12,3.8,["사실 뻥 뚫린 구멍이에요"]),(3,0,2.2,["그 뒤엔, 투명한 렌즈, 수정체"]),(4,0,1.9,["그리고 나타나는, 붉은 방"]),(4,1.94,3.1,["망막입니다"]),(5,0,2.68,["세상은 여기에, 거꾸로 맺혀요"]),(5,2.73,4.8,["뇌가 바로 세워 줄 뿐이죠"]),(6,0,2.8,["더 들어가면,","빛을 느끼는 세포의 숲"]),(6,2.84,3.95,["약 1억 개"]),(7,0,2.63,["색을 보는 세포는,","단 세 종류"]),(7,2.68,5.0,["이 셋이, 모든 색을 만듭니다"]),(8,0,1.5,["어둠을 보는 세포는,"]),(8,1.55,3.75,["빛 알갱이 단 하나에도","반응하죠"]),(9,0,2.43,["지금 이 영상도,","당신의 눈 속에"]),(9,2.48,4.1,["거꾸로 맺혀 있습니다"])]
CAPT=[(AT[i]+a,AT[i]+b,text(l,62,1440 if len(l)==2 else 1480)) for i,a,b,l in C]
HOOK=text(["이 눈동자 속으로","끝까지","들어가면?"],118,228,FB,[WH,YL,WH],1.25)
# field width in mm at the subject
LG=PI_([4.4,5.0,5.9,7.2,8.8,10.3,11.4,13.6,15.9,16.6,19,21.5,23.6,24.4,25.2,26.2,27.2,28.2,28.9,29.6,31,33,34.6,36,38.2],np.log(np.array([9.5,5.2,2.1,1.45,1.6,1.6,2.0,14.,12.,11,10.4,10.2,9.4,6.9,2.95,.55,.118,.038,.022,.014,.0125,.012,.0085,.0058,.005])))
NM=[(4.4,9.6,'홍채'),(9.6,13.1,'동공'),(13.1,15.6,'수정체'),(15.6,26.9,'망막'),(26.9,33.95,'시세포'),(33.95,37.8,'간상세포')]
F1=ImageFont.truetype(FB,60,index=1);F2=ImageFont.truetype(FM,38,index=1)
def gauge(o,t):
    a=float(ss(4.4,4.75,t)*(1-ss(37.4,37.8,t)))
    if a<=0:return
    wd=float(np.exp(LG(t)));px=W/wd;best=max((m*10.**e for e in range(-5,2) for m in (1,2,5) if m*10.**e*px<430),default=1);L=best*px;nm=[n for x,y,n in NM if x<=t<y or n=='간상세포'][0];lb=f'{best:.5f}'.rstrip('0').rstrip('.')+' mm'
    im=Image.new('RGBA',(W,260),(0,0,0,0));g=ImageDraw.Draw(im);g.text((W/2,60),nm,font=F1,fill=YL,anchor='mm');x0,x1=W/2-L/2,W/2+L/2;y=126;g.line((x0,y,x1,y),fill=WH,width=6)
    for x in (x0,x1):g.line((x,y-14,x,y+14),fill=WH,width=6)
    g.text((W/2,y+46),lb,font=F2,fill=WH,anchor='mm');y0,y1,c_,al,s=lay(im,44);r=o[170+y0:170+y1];r*=1-s*a;r*=1-al*a;r+=c_*al*a
yy,xx=np.mgrid[0:H,0:W].astype(f4);VG=(1-.30*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.7)/.8,0,1)**1.2)[...,None];g2=np.random.RandomState(1);GR=[g2.normal(0,1.7,(H,W,1)).astype(f4) for _ in range(5)]
def out(k):
    t=k/FPS;im=rewind(k) if R0<=k<R1 else RD.last(k).astype(f4);o=im*VG+GR[(k*3)%5];put(o,HOOK,float(max(1-ss(3.95,4.25,t),0)));gauge(o,t)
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
