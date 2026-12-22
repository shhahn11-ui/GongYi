import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
sr=44100;DUR=44.8;n=int(sr*DUR);t=np.arange(n)/sr;r=np.random.RandomState(2)
hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2,b='low'):return sosfilt(butter(o,f,b,fs=sr,output='sos'),x)
mus=np.zeros((n,2))
# pads: slow chords
CH=[(0,[38,45,54,57,64]),(7.4,[35,42,54,57,62]),(14.6,[43,50,55,59,66]),(20.6,[33,45,52,59,61]),(25.4,[31,43,50,57,62]),(32.2,[35,42,50,54,61]),(36.8,[38,45,54,57,66]),(41.4,[38,45,57,62,66])]
for i,(a,c) in enumerate(CH):
    b=(CH[i+1][0] if i+1<len(CH) else DUR)+1.6;k0,k1=int(a*sr),min(n,int(b*sr));tt=np.arange(k1-k0)/sr;L=(k1-k0)/sr
    env=np.clip(tt/1.6,0,1)**1.3*np.clip((L-tt)/1.6,0,1)
    for m in c:
        for ch in (0,1):
            s=0
            for d in (-.06,.0,.07):
                fq=hz(m+d*(1 if ch else -1));p=r.rand()*6.28
                for h in range(1,7):
                    if fq*h<3500:s=s+np.sin(2*np.pi*fq*h*tt+p*h)/h**1.9
            mus[k0:k1,ch]+=s*env*(1+.12*np.sin(2*np.pi*.17*tt+m))*(.055 if m>40 else .075)
# bells
def bell(m,L=3.2):
    tt=np.arange(int(L*sr))/sr;f=hz(m);return sum(a*np.sin(2*np.pi*f*q*tt)*np.exp(-tt*d) for q,a,d in ((1,1,1.7),(2.0,.5,2.6),(3.01,.25,4),(5.4,.1,7)))
SC_=[74,78,81,83,86,88,90];
x=1.;j=0
while x<42:
    m=SC_[r.randint(7)];b=bell(m)*.028*r.uniform(.6,1.1);k=int(x*sr);e=min(n,k+len(b));p=r.uniform(.25,.75);mus[k:e,0]+=b[:e-k]*(1-p)*1.6;mus[k:e,1]+=b[:e-k]*p*1.6;x+=r.choice([.75,1.5,1.5,2.25])
fx=np.zeros((n,2))
def add(s,at,g=1.,pan=.5):
    k=int(at*sr);a=max(0,-k);k=max(k,0);e=min(n,k+len(s)-a);s=s[a:a+e-k];fx[k:e,0]+=s*g*(1-pan)*2;fx[k:e,1]+=s*g*pan*2
def whoosh(L,f0,f1,pk=.6):
    m=int(L*sr);x=r.randn(m);u=np.arange(m)/m;o=np.zeros(m);B=2048;w=np.hanning(B)
    for i in range(0,m-B,B//2):
        q=f0*(f1/f0)**(i/m);X=np.fft.rfft(x[i:i+B]*w);fr=np.fft.rfftfreq(B,1/sr);o[i:i+B]+=np.fft.irfft(X*np.exp(-(np.log(np.maximum(fr,20)/q)/.45)**2))
    e=np.where(u<pk,(u/pk)**2.2,((1-u)/(1-pk))**1.6);o*=e;return o/np.abs(o).max()
def boom(f=48,L=2.2):
    tt=np.arange(int(L*sr))/sr;return np.sin(2*np.pi*(f*tt+22*(1-np.exp(-tt*9))/9))*np.exp(-tt*2.2)
# forest ambience: wind + birds fading into leaf
w=lp(r.randn(n),700)*.5;w2=lp(r.randn(n),420);am=np.clip((8.5-t)/5,0,1);am=am*np.clip(t/.3,0,1);g=.6+.4*np.sin(t*1.1)
fx[:,0]+=w*am*g*.11;fx[:,1]+=w2*am*(1.4-g)*.16
for at,f,k,pan in ((.5,3400,4,.25),(1.9,4300,6,.8),(3.0,2900,3,.35),(4.3,3900,5,.7),(5.5,3300,4,.3)):
    for q in range(k):
        L=.075+.04*r.rand();tt=np.arange(int(L*sr))/sr;ff=f*(1+.16*np.sin(2*np.pi*tt/L*1.0+q))+r.randint(-150,150);add(np.sin(2*np.pi*np.cumsum(ff)/sr)*np.sin(np.pi*tt/L)**2,at+q*.125,.030,pan)
for at,L,a,b,gg in ((3.1,2.2,250,1800,.16),(6.0,2.2,400,2600,.13),(9.0,2.0,500,2400,.10),(13.5,1.9,300,1400,.24),(23.5,2.4,260,1700,.24),(31.6,2.2,350,3000,.20),(34.2,3.4,200,4200,.24)):add(whoosh(L,a,b),at,gg)
for at,g_ in ((.05,.30),(14.85,.42),(25.5,.42),(32.95,.34),(37.4,.55)):add(boom(),at,g_)
# bubbles inside the cell
for i in range(46):
    at=r.uniform(15,24.6);f=r.uniform(260,900);L=r.uniform(.05,.12);tt=np.arange(int(L*sr))/sr;add(np.sin(2*np.pi*(f*tt+f*2.2*tt**2))*np.sin(np.pi*tt/L)**2,at,r.uniform(.012,.035),r.rand())
# electric shimmer in the electron cloud
sh=lp(lp(r.randn(n),5200,2,'high'),9000);e=np.interp(t,[32.8,33.6,35.6,37.2],[0,1,1,0]);fx+=(sh*e*(.5+.5*np.sin(t*37)**2)*.022)[:,None]
hum=np.sin(2*np.pi*55*t)+.5*np.sin(2*np.pi*110.4*t);fx+=(hum*np.interp(t,[36.6,37.6,41.5,44.4],[0,1,.7,0])*(.8+.2*np.sin(t*5))*.045)[:,None]
# reverb
L=int(2.6*sr);ir=r.randn(L,2)*np.exp(-np.arange(L)/sr*2.4)[:,None];ir=np.stack([lp(ir[:,c],4500) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve((mus+fx*.6)[:,c],ir[:,c])[:n] for c in (0,1)],1);mix=mus*.8+fx+wet*.45
# narration
AT=[.35,4.7,6.6,9.7,15.0,20.9,25.3,28.9,32.6,36.2,39.8];v=np.zeros(n)
for i,a in enumerate(AT):
    s,q=sf.read(f'n{i}.wav');s=s/np.sqrt(np.mean(s[np.abs(s)>.02]**2))*.125;k=int(a*sr);e=min(n,k+len(s));v[k:e]+=s[:e-k];print(a,round(a+len(s)/sr,2))
v=lp(v,80,2,'high');env=np.sqrt(np.maximum(lp(v**2,3,1),0));duck=1-.55*np.clip(env/.06,0,1)
rv=np.stack([fftconvolve(v,ir[:,c])[:n] for c in (0,1)],1)
mix=mix/np.sqrt(np.mean(mix**2))*.085;out=mix*duck[:,None]+v[:,None]*1.0+rv*.05
out*=np.clip(t/.05,0,1)[:,None]*np.clip((DUR-t)/1.4,0,1)[:,None];out=np.tanh(out*1.25)/1.25;out*=min(1.6,.93/np.abs(out).max());sf.write('mix.wav',out,sr);print('peak',np.abs(out).max(),'rms',20*np.log10(np.sqrt(np.mean(out**2))))
