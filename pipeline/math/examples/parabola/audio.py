import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
sr=44100;DUR=57.3;n=int(sr*DUR);t=np.arange(n)/sr;r=np.random.RandomState(12)
hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2,b='low'):return sosfilt(butter(o,f,b,fs=sr,output='sos'),x)
mus=np.zeros((n,2))
# pads: slow chords
CH=[(0,[40,52,59,64,67]),(6.0,[36,48,55,64,67]),(10.4,[33,45,57,60,64]),(12.95,[43,50,59,62,67,71]),(16.0,[40,52,59,64,67]),(19.2,[36,48,55,64,67]),(22.2,[33,45,57,60,64]),(25.6,[36,48,55,60,67]),(28.3,[40,52,59,64,67]),(31.0,[38,50,57,62,66]),(35.95,[43,50,59,62,67,71]),(39.2,[36,48,55,64,67]),(41.7,[40,52,59,64,67]),(45.2,[43,50,59,62,67,71]),(48.7,[36,48,55,60,67]),(52.5,[43,50,59,62,67,71])]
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
SC_=[74,76,79,81,83,86,88,91];
x=1.;j=0
while x<55.8:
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
hum=sum(np.sin(2*np.pi*60*h*t+h)/h**1.3 for h in (1,2,3,4,6))*(.8+.2*np.sin(t*7.1)*np.sin(t*3.3));fx+=(hum*.009)[:,None]
def tick(f,L=.35):
    tt=np.arange(int(L*sr))/sr;return sum(a*np.sin(2*np.pi*f*q*tt)*np.exp(-tt*d) for q,a,d in ((1,1,22),(2.76,.6,34),(5.4,.3,50)))
def zap(L=.28):
    m=int(L*sr);return lp(r.randn(m),1800,2,'high')*np.exp(-np.arange(m)/sr*16)*(r.rand(m)<.35)
D_=21.3
add(whoosh(5.9,160,2600,.93),7.1,.40)
for at,g_ in ((.03,.4),(12.98,.75),(36.0,.75),(24.0+D_,.5),(31.2+D_,.6)):add(boom(),at,g_)
for i,m_ in enumerate([79,83,86,91]):
    for at in (13.0,36.0,24.02+D_,31.24+D_):add(bell(m_,3.),at+i*.05,.07,.3+.13*i)
for at in (.02,6.0,14.6):add(zap(),at,.10)
for at,m_ in ((16.4,83),(17.5,79),(21.0,81),(22.5,83),(25.8,86),(28.5,88),(31.7,91)):add(tick(hz(m_),1.),at,.06)
add(whoosh(1.9,300,1900,.85),19.5,.22);add(whoosh(2.2,900,300,.5),31.3,.12);add(whoosh(2.5,300,1100,.6),33.5,.14);add(whoosh(1.6,2000,500,.6),39.3,.20)
for i in range(3):add(zap(.2),37.4+i*.12,.09,.25+.25*i)
for i in range(6):add(zap(.18),20.35+D_+i*.22,.09,.2+.12*i);add(tick(hz([76,79,81,83,86,88][i]),1.),20.4+D_+i*.22,.06,.2+.12*i)
add(whoosh(1.8,2400,500,.6),22.3+D_,.22);add(whoosh(1.7,300,2200,.8),29.6+D_,.28)
sp=lp(lp(r.randn(n),7000),1200,2,'high');fx+=(sp*np.interp(t,np.array([0,25,25.6,29.4,30,36])+D_,[0,0,1,1,0,0])*.035)[:,None]
add(whoosh(1.7,350,900,.5),26.5+D_,.16);add(tick(420,.8),28.2+D_,.10,.75)
# reverb
L=int(2.6*sr);ir=r.randn(L,2)*np.exp(-np.arange(L)/sr*2.4)[:,None];ir=np.stack([lp(ir[:,c],4500) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve((mus+fx*.6)[:,c],ir[:,c])[:n] for c in (0,1)],1);mix=mus*.8+fx+wet*.45
# narration
AT=[.3,6.3,10.6,12.9,14.7,16.2,19.3,22.3,28.4,31.1,34.2,37.2,20.5+21.3,25.2+21.3,31.2+21.3];FNM=['n0','n1','n2','n3']+['p%d'%i for i in range(8)]+['n6','n7','n8'];v=np.zeros(n)
for i,a in enumerate(AT):
    s,q=sf.read(FNM[i]+'.wav');s=s/np.sqrt(np.mean(s[np.abs(s)>.02]**2))*.125;k=int(a*sr);e=min(n,k+len(s));v[k:e]+=s[:e-k];print(a,round(a+len(s)/sr,2))
v=lp(v,80,2,'high');env=np.sqrt(np.maximum(lp(v**2,3,1),0));duck=1-.55*np.clip(env/.06,0,1)
rv=np.stack([fftconvolve(v,ir[:,c])[:n] for c in (0,1)],1)
mix=mix/np.sqrt(np.mean(mix**2))*.085;out=mix*duck[:,None]+v[:,None]*1.0+rv*.05
out*=np.clip(t/.05,0,1)[:,None]*np.clip((DUR-t)/.8,0,1)[:,None];out=np.tanh(out*1.25)/1.25;out*=min(1.6,.93/np.abs(out).max());sf.write('mix.wav',out,sr);print('peak',np.abs(out).max(),'rms',20*np.log10(np.sqrt(np.mean(out**2))))
