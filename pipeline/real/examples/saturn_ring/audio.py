import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
sr=44100;DUR=42.6;n=int(sr*DUR);t=np.arange(n)/sr;r=np.random.RandomState(2)
hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2,b='low'):return sosfilt(butter(o,f,b,fs=sr,output='sos'),x)
mus=np.zeros((n,2))
# pads: slow chords
CH=[(0,[36,43,55,62,67]),(6.3,[33,45,52,59,64]),(10.3,[29,41,53,57,64]),(16.7,[38,50,57,64,69]),(24.6,[31,43,50,59,62]),(30.1,[33,45,52,60,64]),(34.2,[29,41,48,57,64]),(37.4,[36,43,55,64,67])]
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
SC_=[72,76,79,81,84,86,91];
x=1.;j=0
while x<40:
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
# deep space drone
hum=np.sin(2*np.pi*49*t)+.5*np.sin(2*np.pi*98.3*t+np.sin(t*.7));fx+=(hum*np.interp(t,[0,1,16,18,25,28,41,42.6],[.6,1,.8,.35,.4,1,.8,0])*(.8+.2*np.sin(t*.9))*.032)[:,None]
air=lp(r.randn(n),500);fx+=(air*np.interp(t,[0,9,11,16,18,24.6,25,28,29,42],[.2,.4,1,1,.35,.3,1.3,.6,.2,.15])*.05)[:,None]
for at,L,a,b,gg in ((6.6,3.6,160,900,.18),(10.0,3.4,220,1700,.22),(13.2,3.6,300,2600,.24),(15.6,2.0,400,3000,.20),(24.6,3.4,3200,180,.40),(29.9,3.0,200,700,.12),(37.5,3.2,300,2200,.14)):add(whoosh(L,a,b),at,gg)
for at,g_ in ((.05,.40),(16.9,.55),(27.9,.50),(37.5,.34)):add(boom(),at,g_)
# ice: soft knocks and glassy ticks while inside the ring
def tick(f,L=.35):
    tt=np.arange(int(L*sr))/sr;return sum(a*np.sin(2*np.pi*f*q*tt)*np.exp(-tt*d) for q,a,d in ((1,1,22),(2.76,.6,34),(5.4,.3,50)))
for i in range(46):add(tick(r.uniform(900,3600)),r.uniform(16.2,25.0),r.uniform(.006,.022),r.rand())
for i in range(9):
    tt=np.arange(int(.5*sr))/sr;ff=r.uniform(70,130);add(np.sin(2*np.pi*ff*tt)*np.exp(-tt*12)+lp(r.randn(len(tt)),700)*np.exp(-tt*26)*.6,17.6+i*.8+r.uniform(-.2,.2),r.uniform(.05,.11),r.uniform(.2,.8))
# falling ice shimmer
for i in range(60):
    q=r.beta(2,2);add(tick(4200-2300*q+r.uniform(-200,200),.3),31.2+q*5.6,.012*r.uniform(.4,1),r.rand())
# reverb
L=int(2.6*sr);ir=r.randn(L,2)*np.exp(-np.arange(L)/sr*2.4)[:,None];ir=np.stack([lp(ir[:,c],4500) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve((mus+fx*.6)[:,c],ir[:,c])[:n] for c in (0,1)],1);mix=mus*.8+fx+wet*.45
# narration
AT=[.35,3.9,6.5,10.5,13.35,16.9,19.7,24.75,30.3,34.3,37.6];v=np.zeros(n)
for i,a in enumerate(AT):
    s,q=sf.read(f'n{i}.wav');s=s/np.sqrt(np.mean(s[np.abs(s)>.02]**2))*.125;k=int(a*sr);e=min(n,k+len(s));v[k:e]+=s[:e-k];print(a,round(a+len(s)/sr,2))
v=lp(v,80,2,'high');env=np.sqrt(np.maximum(lp(v**2,3,1),0));duck=1-.55*np.clip(env/.06,0,1)
rv=np.stack([fftconvolve(v,ir[:,c])[:n] for c in (0,1)],1)
mix=mix/np.sqrt(np.mean(mix**2))*.085;out=mix*duck[:,None]+v[:,None]*1.0+rv*.05
out*=np.clip(t/.05,0,1)[:,None]*np.clip((DUR-t)/.8,0,1)[:,None];out=np.tanh(out*1.25)/1.25;out*=min(1.6,.93/np.abs(out).max());sf.write('mix.wav',out,sr);print('peak',np.abs(out).max(),'rms',20*np.log10(np.sqrt(np.mean(out**2))))
