import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
sr=44100;DUR=39.4;n=int(sr*DUR);t=np.arange(n)/sr;r=np.random.RandomState(2)
hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2,b='low'):return sosfilt(butter(o,f,b,fs=sr,output='sos'),x)
mus=np.zeros((n,2))
# pads: slow chords
CH=[(0,[38,50,57,62,66]),(5.8,[35,47,54,62,66]),(11.2,[31,43,55,59,66]),(18.2,[33,45,52,61,64]),(23.4,[35,47,54,62,69]),(26.8,[31,43,50,59,66]),(30.4,[33,45,52,61,64]),(33.4,[38,50,57,66,69])]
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
SC_=[74,78,81,83,86,90,93];
x=1.;j=0
while x<37:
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
# winter air
air=lp(r.randn(n),700);gust=.6+.4*np.sin(t*.8)*np.sin(t*.31+1);fx+=(air*gust*np.interp(t,[0,4,8,18,20,27,31,34,39.4],[1,.8,.35,.3,.5,.4,.5,1,.8])*.10)[:,None]
for at,L_,a_,b_,gg in ((5.0,3.4,220,1700,.20),(9.2,2.8,300,2400,.24),(18.2,2.6,300,3600,.34),(22.9,2.4,400,2200,.22),(26.9,2.4,2600,260,.38),(33.2,3.2,900,240,.18)):add(whoosh(L_,a_,b_),at,gg)
for at,g_ in ((.05,.40),(12.3,.50),(20.5,.40),(28.9,.45),(35.6,.30)):add(boom(),at,g_)
def tick(f,L=.35):
    tt=np.arange(int(L*sr))/sr;return sum(a*np.sin(2*np.pi*f*q*tt)*np.exp(-tt*d) for q,a,d in ((1,1,22),(2.76,.6,34),(5.4,.3,50)))
for i in range(34):add(tick(r.uniform(1800,4600)),r.uniform(15.0,18.4),r.uniform(.006,.018),r.rand())
# hexagons lighting up
for i in range(7):add(tick(hz([74,78,81,86,90,93,98][i]),1.2),21.4+i*.17,.05,.25+.5*(i%2))
for i in range(12):add(tick(hz(86+[0,4,7,12][i%4]),.6),23.2+i*.29,.022,r.rand())
# ice growing outward: rising crackle
for i in range(70):
    q=r.beta(1.6,1.4);add(tick(1500+3600*q+r.uniform(-300,300),.25),29.0+q*4.4,.016*r.uniform(.3,1),r.rand())
for i,m in enumerate([74,78,81,86]):add(bell(m+12,3.),33.0+i*.14,.05,.3+.13*i)
# reverb
L=int(2.6*sr);ir=r.randn(L,2)*np.exp(-np.arange(L)/sr*2.4)[:,None];ir=np.stack([lp(ir[:,c],4500) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve((mus+fx*.6)[:,c],ir[:,c])[:n] for c in (0,1)],1);mix=mus*.8+fx+wet*.45
# narration
AT=[.35,3.9,7.95,11.6,15.2,18.6,20.45,23.9,26.9,28.9,33.6];v=np.zeros(n)
for i,a in enumerate(AT):
    s,q=sf.read(f'n{i}.wav');s=s/np.sqrt(np.mean(s[np.abs(s)>.02]**2))*.125;k=int(a*sr);e=min(n,k+len(s));v[k:e]+=s[:e-k];print(a,round(a+len(s)/sr,2))
v=lp(v,80,2,'high');env=np.sqrt(np.maximum(lp(v**2,3,1),0));duck=1-.55*np.clip(env/.06,0,1)
rv=np.stack([fftconvolve(v,ir[:,c])[:n] for c in (0,1)],1)
mix=mix/np.sqrt(np.mean(mix**2))*.085;out=mix*duck[:,None]+v[:,None]*1.0+rv*.05
out*=np.clip(t/.05,0,1)[:,None]*np.clip((DUR-t)/.8,0,1)[:,None];out=np.tanh(out*1.25)/1.25;out*=min(1.6,.93/np.abs(out).max());sf.write('mix.wav',out,sr);print('peak',np.abs(out).max(),'rms',20*np.log10(np.sqrt(np.mean(out**2))))
