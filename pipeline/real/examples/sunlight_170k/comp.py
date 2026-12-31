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
AT=[.3,5.1,8.4,10.5,13.8,16.8,20.9,26.0,29.1,32.9,36.45,40.3]
C=[(1,0,1.62,["이 빛이 태양을 떠난 건,"]),(1,1.64,3.1,["겨우 8분 전이에요"]),(2,0,1.75,["그런데, 그 전이 문제였습니다"]),(3,0,1.62,["펄펄 끓는 이 알갱이 하나가,"]),(3,1.64,3.0,["한반도만 해요"]),(4,0,2.75,["이 아래로 들어가면,","빛은 길을 잃습니다"]),(5,0,2.1,["1mm도 못 가서 부딪히고,"]),(5,2.12,3.85,["또 방향이 바뀌거든요"]),(6,0,2.3,["똑바로 나오면 2초 남짓인데,"]),(6,2.32,4.75,["헤매느라 약 17만 년이 걸려요"]),(7,0,1.02,["그 길의 시작은,"]),(7,1.04,2.85,["1,500만 도의 한가운데"]),(8,0,1.85,["수소가 부딪혀 헬륨이 되는 순간,"]),(8,1.87,3.5,["빛이 태어납니다"]),(9,0,1.62,["긴 빙하기를 다 지나고,"]),(9,1.64,3.4,["마침내 태양을 벗어나"]),(10,0,1.3,["8분을 더 날아서,"]),(10,1.32,3.5,["오늘 아침, 당신에게 닿았어요"])]
CAPT=[(AT[i]+a,AT[i]+b,text(l,62,1440 if len(l)==2 else 1480)) for i,a,b,l in C]
HOOK=text(["새해 첫 햇빛은","17만 년 전에","태어났다고?"],110,512,FB,[WH,YL,WH],1.15)
END=text(["새해 복","많이 받으세요"],124,590,FB,[YL,WH],1.15)
import drv
F1=ImageFont.truetype(FB,58,index=1);F2_=ImageFont.truetype(FM,38,index=1)
KR=np.array([(124.4,40.1),(125.0,40.55),(126.0,41.0),(126.9,41.75),(128.1,41.45),(128.15,42.0),(129.0,42.1),(129.7,42.45),(130.2,42.9),(130.6,42.4),(129.8,41.6),(129.7,40.9),(129.0,40.4),(128.2,40.0),(127.55,39.75),(127.45,39.25),(128.2,38.7),(128.6,38.2),(129.1,37.5),(129.42,36.9),(129.45,36.0),(129.3,35.4),(128.8,35.05),(128.2,34.85),(127.6,34.7),(127.2,34.5),(126.5,34.3),(126.2,34.75),(126.45,35.3),(126.5,35.8),(126.5,36.5),(126.2,36.8),(126.8,37.05),(126.6,37.6),(126.0,37.8),(125.2,37.75),(124.8,38.05),(125.2,38.6),(125.25,39.35),(124.7,39.7)])
def korea(o,t):
    a=float(ss(11.0,11.45,t)*(1-ss(13.25,13.6,t)))
    if a<=0:return
    from scipy.interpolate import splprep,splev
    k=drv.F0/drv.Dk(t)/696000.;q=np.stack([(KR[:,0]-127.6)*111.3*np.cos(np.radians(38)),-(KR[:,1]-38.5)*111.3],1)*k+[W/2,H/2-5];r=np.random.RandomState(2);cl=np.vstack([q,q[:1]]);P=[]
    for i in range(len(q)):
        u=np.linspace(0,1,7)[:-1,None];s=cl[i]*(1-u)+cl[i+1]*u;s[1:]+=r.normal(0,.007*474,(5,2));P.append(s)
    P=np.concatenate(P);m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.round(P*16).astype(np.int32)],255,cv2.LINE_AA,4);j=np.array([(126.55-127.6)*111.3*.788,-(33.4-38.5)*111.3])*k+[W/2,H/2-5];cv2.ellipse(m,(int(j[0]),int(j[1])),(int(36*k),int(17*k)),-14,0,360,255,-1,cv2.LINE_AA)
    m=m.astype(f4)/255;g=cv2.GaussianBlur(m,(0,0),1.3);e=cv2.dilate(g,np.ones((7,7)))-g;e=np.clip(cv2.GaussianBlur(e,(0,0),.8)*1.2,0,1)[...,None]*a;m=(m*a*.62)[...,None];o*=1-m;o+=m*np.array([18,42,92],f4);o*=1-e;o+=e*np.array([255,255,255],f4)
def lab(o,s,x,y,a,F=F1,col=WH,sub=None):
    if a<=0:return
    im=Image.new('RGBA',(W,H),(0,0,0,0));g=ImageDraw.Draw(im);g.text((x,y),s,font=F,fill=col,anchor='mm')
    if sub:g.text((x,y-58),sub,font=F2_,fill=(255,255,255,225),anchor='mm')
    put(o,lay(im,46,1.1),a)
fade=lambda t,a,b,d=.25:float(ss(a,a+d,t)*(1-ss(b-d,b,t)))
def ages(t):
    if t<14.9:return "8분 전"
    if t<21:
        y=np.exp(np.interp(t,[14.9,16.6],[np.log(10),np.log(68000)]))
    else:y=np.interp(t,[25.5,26.9],[68000,170000])
    if 32.4<t:return "8분 전" if t>33.35 else "약 %s년 전"%km(np.exp(np.interp(t,[32.6,33.35],[np.log(170000),np.log(10)])))
    return "약 %s년 전"%km(y)
def km(y):
    if y>=1e4:return "%d만 "%round(y/1e4)
    if y>=1e3:return "%d천 "%int(y/1e3)
    return "%d"%(int(y/10)*10 or 10)
def hud(o,t):
    a=max(fade(t,5.2,20.6),fade(t,25.45,37.2));
    if 7.9<t<10.1:a=0
    a*=1-fade(t,7.7,10.4,.2)
    if a>0:lab(o,ages(t),W/2,350,a,F1,YL,"빛의 시간")
def extra(o,t):
    a=fade(t,8.55,9.95)
    if a>0:
        x,y,r=drv.earthmark(t);lab(o,"지구",x,y+r+52,a,ImageFont.truetype(FB,50,index=1),(170,215,255,255))
    korea(o,t);a=fade(t,11.2,13.5)
    if a>0:
        l=1000/696000*drv.F0/drv.Dk(t)*float(ss(11.2,11.8,t));im=Image.new('RGBA',(W,H),(0,0,0,0));g=ImageDraw.Draw(im);yy=1290;g.line((W/2-l/2,yy,W/2+l/2,yy),fill=WH,width=6)
        for q in (-1,1):g.line((W/2+q*l/2,yy-18,W/2+q*l/2,yy+18),fill=WH,width=6)
        g.text((W/2,yy+58),"약 1,000km",font=F1,fill=YL,anchor='mm');put(o,lay(im,46,1.2),a)
    # straight way vs wandering way
    if 22.9<t<25.32:
        P,cam,D,hi=drv.photcam(t);dr=np.array([-.50,0,.866])*drv.R3;x,y,z=drv.proj(np.array([[0,0,0],dr])-P,cam,drv.F0,W,H);a=fade(t,22.95,25.3);im=Image.new('RGBA',(W,H),(0,0,0,0));g=ImageDraw.Draw(im);u1=float(ss(23.0,23.5,t));p0=np.array([x[0],y[0]]);p1=np.array([x[1],y[1]]);n=26
        for i in range(n):
            if (i+.6)/n<=u1 and i>2:q0=p0+(p1-p0)*i/n;q1=p0+(p1-p0)*(i+.6)/n;g.line((*q0,*q1),fill=(150,225,255,255),width=8)
        e=p0+(p1-p0)*u1;g.ellipse((e[0]-13,e[1]-13,e[0]+13,e[1]+13),fill=(230,250,255,255));put(o,lay(im,40,.8),a)
        F=ImageFont.truetype(FB,54,index=1);lab(o,"직선이면 약 2초",W/2-215,max(p1[1]-150,400),fade(t,23.0,25.3),F,(165,228,255,255));lab(o,"헤매면 약 17만 년",W/2+230,max(p1[1]-235,315),fade(t,23.75,25.3),F,YL)
    lab(o,"1,500만 ℃",W/2,640,fade(t,27.0,28.9),ImageFont.truetype(FB,100,index=1),(255,235,200,255))
    lab(o,"수소",W/2,640,fade(t,29.1,30.9),ImageFont.truetype(FB,88,index=1),(255,190,110,255));lab(o,"헬륨 + 빛",W/2,560,fade(t,31.3,32.15,.12),ImageFont.truetype(FB,88,index=1),(255,255,255,255))
yy,xx=np.mgrid[0:H,0:W].astype(f4);VG=(1-.17*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.7)/.8,0,1)**1.2)[...,None];g2=np.random.RandomState(1);GR=[g2.normal(0,1.7,(H,W,1)).astype(f4) for _ in range(5)]
def out(k):
    t=k/FPS;im=RD.last(k).astype(f4);o=im*VG+GR[(k*3)%5];put(o,HOOK,float(max(1-ss(4.25,4.55,t),0)));put(o,END,float(ss(40.25,40.6,t)));hud(o,t);extra(o,t)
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
        a,b,f=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset medium -crf 21 -maxrate 14M -bufsize 20M -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 tmp_{f}'.split(),stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(out(i).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename('tmp_'+f,f)
