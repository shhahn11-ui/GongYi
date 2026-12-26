import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
sr=44100;DUR=41.;n=int(sr*DUR);t=np.arange(n)/sr;r=np.random.RandomState(3);hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2,b='low'):return sosfilt(butter(o,f,b,fs=sr,output='sos'),x)
mus=np.zeros((n,2));fx=np.zeros((n,2))
def add(s,at,g=1.,pan=.5,d=None):
    d=fx if d is None else d;k=int(at*sr);e=min(n,k+len(s))
    if k<0 or e<=k:return
    d[k:e,0]+=s[:e-k]*g*(1-pan)*2;d[k:e,1]+=s[:e-k]*g*pan*2
CH=[(0,[38,53,57,62]),(2.6,[36,51,55,60]),(6.2,[34,50,53,58]),(9.6,[31,46,50,58]),(12.6,[41,53,57,60,65]),(15.1,[38,53,57,62]),(19.1,[36,51,55,63]),(23.7,[37,52,55,61,64]),(29.0,[33,45,52,57]),(30.9,[31,43,50,58]),(33.9,[36,48,55,60,64]),(38.0,[41,53,57,60,65,69])]
for i,(a,c) in enumerate(CH):
    b=(CH[i+1][0] if i+1<len(CH) else DUR)+1.;b=27.08 if a==23.7 else b;k0,k1=int(a*sr),min(n,int(b*sr));tt=np.arange(k1-k0)/sr;L=(k1-k0)/sr;env=np.clip(tt/.8,0,1)*np.clip((L-tt)/(.9 if a!=23.7 else .03),0,1)
    for m in c:
        for ch in (0,1):
            s=0
            for d in (-.07,.06):
                for h in range(1,8):
                    if hz(m)*h<3200:s=s+np.sin(2*np.pi*hz(m+d*(1 if ch else -1))*h*tt+r.rand()*6)/h**1.8
            mus[k0:k1,ch]+=s*env*(.05 if m>42 else .08)
def pl(m,L=.5,k=9.):
    tt=np.arange(int(L*sr))/sr;return sum(np.sin(2*np.pi*hz(m)*h*tt)/h**1.4*np.exp(-tt*(k+h*2)) for h in range(1,7))
bt=60/112/2;q=0;x=0.
while x<DUR-.2:
    if not (27.05<x<29.0):
        c=[c for a,c in CH if a<=x][-1];up=c[1:];m=up[[0,2,1,2][q%4]%len(up)]+12;add(pl(m),x,.050*(1+.3*(q%4==0)),.32+.36*(q%2),mus)
        if q%4==0:tt=np.arange(int(.35*sr))/sr;add(np.sin(2*np.pi*(46*tt+7*(1-np.exp(-tt*30))/1.2))*np.exp(-tt*11),x,.26,d=mus)
        if q%4==2 and x>2.5:add(lp(r.randn(int(.06*sr)),5000,2,'high')*np.exp(-np.arange(int(.06*sr))/sr*60),x,.05,d=mus)
    x+=bt;q+=1
def noise(L,a,b,k=1.):
    m=int(L*sr);tt=np.arange(m)/sr;return lp(lp(r.randn(m),b),a,2,'high')*np.exp(-tt*k)
def whoosh(L,f0,f1,pk=.6):
    m=int(L*sr);x=r.randn(m);u=np.arange(m)/m;o=np.zeros(m);B=2048;w=np.hanning(B)
    for i in range(0,m-B,B//2):
        q=f0*(f1/f0)**(i/m);X=np.fft.rfft(x[i:i+B]*w);fr=np.fft.rfftfreq(B,1/sr);o[i:i+B]+=np.fft.irfft(X*np.exp(-(np.log(np.maximum(fr,20)/q)/.45)**2))
    o*=np.where(u<pk,(u/pk)**2.2,((1-u)/(1-pk))**1.6);return o/np.abs(o).max()
def tone(f,L,k,p=((1,1),(2.76,.6),(5.4,.3))):
    tt=np.arange(int(L*sr))/sr;return sum(a*np.sin(2*np.pi*f*q*tt)*np.exp(-tt*k*(1+.3*q)) for q,a in p)
def bub(f,L=.08):
    tt=np.arange(int(L*sr))/sr;return np.sin(2*np.pi*(f*tt+f*4*tt*tt))*np.sin(np.pi*tt/L)**2
def boom(f=46,L=1.6):
    tt=np.arange(int(L*sr))/sr;return np.sin(2*np.pi*(f*tt+20*(1-np.exp(-tt*10))/10))*np.exp(-tt*3)
add(boom(),.02,.4);add(whoosh(.5,300,1400,.85),.80,.30);add(tone(1350,.4,16),1.27,.34);add(boom(70),1.27,.5);add(noise(.35,300,2500,14),1.30,.5)
for i in range(10):add(bub(r.uniform(200,500),.10),1.45+i*.05,.10,r.rand())
add(whoosh(1.7,250,1600),2.35,.34)
for i in range(120):add(bub(r.uniform(350,1300),r.uniform(.03,.08)),r.uniform(3.,9.4),.05*r.uniform(.3,1),r.rand())
fz=lp(r.randn(n),4200,2,'high');fx+=(fz*np.interp(t,[4.3,5.2,6.8,9.0,9.7],[0,.4,1,1,0])*.035*(1+.6*np.sin(t*23)*np.sin(t*7)))[:,None]
add(whoosh(1.2,300,1900),5.8,.28);add(whoosh(1.1,1600,300),9.3,.28)
def rew(L):
    m=int(L*sr);tt=np.arange(m)/sr;return np.sin(2*np.pi*(500*tt+900*tt*tt/L))*np.sign(np.sin(2*np.pi*19*tt))*.5*np.hanning(m)+whoosh(L,600,5000,.7)*.8
add(rew(.6),12.4,.22)
for i in range(34):add(tone(r.choice([1397,1568,1760,2093,2349,2637]),.5,9,((1,1),(2,.3))),r.uniform(12.8,14.9),.020,r.rand())
add(rew(.35),15.0,.15)
for i in range(26):add(noise(.05,900,6000,70),15.3+3.6*(i/26)**.8+r.uniform(0,.06),.35*r.uniform(.3,1),r.uniform(.3,.7))
add(boom(55),16.6,.35);add(whoosh(1.0,300,1500),18.9,.26)
add(bub(620,.16),20.43,.45);add(noise(.4,1500,7000,12),20.45,.18)
def zap(L=.35):
    m=int(L*sr);tt=np.arange(m)/sr;return (np.sign(np.sin(2*np.pi*(95*tt+3*np.sin(tt*170))))*lp(r.randn(m),6000,2)*np.exp(-tt*9))
for a,g in ((20.62,.34),(21.05,.24),(21.5,.2),(22.0,.2),(22.5,.16),(24.5,.24),(25.0,.26),(25.45,.26),(25.9,.3),(26.35,.3),(26.75,.34)):add(zap(),a,g,r.uniform(.3,.7))
x=np.arange(n)/sr
for k in range(int(23.9*1.35),int(25*1.35)+1):
    for d,g in ((.12,.75),(.34,.5)):add(boom(50,.5)*np.exp(-np.arange(int(.5*sr))/sr*8),(k+d)/1.35,g)
for k in range(int(25*1.8)+1,int(27*1.8)):
    for d,g in ((.12,.95),(.34,.65)):add(boom(52,.5)*np.exp(-np.arange(int(.5*sr))/sr*8),(k+d)/1.8,g)
add(boom(34,2.8),27.08,.55);tt=np.arange(int(1.75*sr))/sr;add(np.sin(2*np.pi*880*tt)*np.clip(tt/.01,0,1)*np.clip((1.75-tt)/.25,0,1),27.12,.030)
add(boom(40,2),29.05,.5);add(whoosh(1.6,900,150),30.2,.34);add(boom(38,2.2),31.7,.5)
for i in range(26):add(bub(r.uniform(90,240),.16),r.uniform(31.3,33.7),.16*r.uniform(.3,1),r.rand())
add(whoosh(.9,200,1500),33.6,.28);m=int(1.05*sr);tt=np.arange(m)/sr;f=2300+900*np.clip(tt/.3,0,1)-500*np.clip((tt-.7)/.3,0,1);add(sum(np.sin(2*np.pi*np.cumsum(f*h)/sr)/h for h in (1,2,3))*np.clip(tt/.1,0,1)*np.clip((1.05-tt)/.2,0,1),33.95,.022);add(lp(r.randn(m),3000,2,'high')*np.hanning(m),33.95,.05)
for i in range(22):add(bub(300+i*22,.09),35.05+i*.07,.07,.4+.2*(i%2))
add(whoosh(.7,400,2200,.9),36.4,.28);add(tone(1760,1.2,5),37.05,.20);add(boom(64),37.05,.55)
for i,m_ in enumerate((77,81,84,89)):add(tone(hz(m_),1.6,3,((1,1),(2,.4))),37.1+i*.05,.05)
add(rew(.95),37.98,.30)
for i in range(9):add(noise(.13,1800,7500,3)*np.hanning(int(.13*sr)),39.08+i*.135,.42,.35+.3*(i%2))
for i,m_ in enumerate((89,93,96,101)):add(tone(hz(m_),1.2,4,((1,1),(2,.3))),40.28+i*.07,.05,.3+.13*i)
gate=np.interp(t,[27.05,27.1,28.95,29.05],[1,.0,.0,1]);mus*=gate[:,None]
L=int(1.8*sr);ir=r.randn(L,2)*np.exp(-np.arange(L)/sr*3.2)[:,None];ir=np.stack([lp(ir[:,c],4500) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0));wet=np.stack([fftconvolve((mus+fx*.5)[:,c],ir[:,c])[:n] for c in (0,1)],1)
mus/=np.sqrt(np.mean(mus**2));out=mus*.075+fx*.62+wet*.20;out*=np.clip(t/.01,0,1)[:,None]*np.clip((DUR-t)/.25,0,1)[:,None];out=np.tanh(out*1.6)/1.25;out*=.92/np.abs(out).max();sf.write('mix.wav',out,sr);print('rms',20*np.log10(np.sqrt(np.mean(out**2))),[round(float(20*np.log10(np.sqrt(np.mean(out[int(a*sr):int((a+1)*sr)]**2))+1e-6))) for a in range(41)])
