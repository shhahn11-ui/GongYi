import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
sr=44100;DUR=43.8;n=int(sr*DUR);t=np.arange(n)/sr;r=np.random.RandomState(8)
hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2,b='low'):return sosfilt(butter(o,f,b,fs=sr,output='sos'),x)
mus=np.zeros((n,2))
CH=[(0,[45,52,57,60,64]),(4.4,[41,48,57,60,65]),(9.0,[38,45,53,57,62]),(13.2,[43,50,55,59,64]),(15.8,[41,48,53,57,64]),(19.2,[36,48,55,60,67]),(24.3,[45,52,57,60,64]),(28.7,[41,48,57,60,69]),(33.9,[43,50,59,62,67]),(38.0,[45,52,57,60,64]),(39.7,[41,53,60,65,69]),(42.6,[45,52,57,60,64])]
for i,(a,c) in enumerate(CH):
    b=(CH[i+1][0] if i+1<len(CH) else DUR)+1.6;k0,k1=int(a*sr),min(n,int(b*sr));tt=np.arange(k1-k0)/sr;L=(k1-k0)/sr;env=np.clip(tt/1.5,0,1)**1.3*np.clip((L-tt)/1.6,0,1)
    for m in c:
        for ch in (0,1):
            s=0
            for d in (-.06,.0,.07):
                fq=hz(m+d*(1 if ch else -1));p=r.rand()*6.28
                for h in range(1,7):
                    if fq*h<3500:s=s+np.sin(2*np.pi*fq*h*tt+p*h)/h**1.9
            mus[k0:k1,ch]+=s*env*(1+.12*np.sin(2*np.pi*.17*tt+m))*(.055 if m>46 else .075)
def bell(m,L=3.2):
    tt=np.arange(int(L*sr))/sr;f=hz(m);return sum(a*np.sin(2*np.pi*f*q*tt)*np.exp(-tt*d) for q,a,d in ((1,1,1.7),(2.0,.5,2.6),(3.01,.25,4),(5.4,.1,7)))
SC_=[76,79,81,84,86,88,91];x=.9
while x<42:
    m=SC_[r.randint(7)];b=bell(m)*.027*r.uniform(.6,1.1);k=int(x*sr);e=min(n,k+len(b));p=r.uniform(.25,.75);mus[k:e,0]+=b[:e-k]*(1-p)*1.6;mus[k:e,1]+=b[:e-k]*p*1.6;x+=r.choice([.72,1.44,1.44,2.16])
fx=np.zeros((n,2))
def add(s,at,g=1.,pan=.5):
    k=int(at*sr);a=max(0,-k);k=max(k,0);e=min(n,k+len(s)-a)
    if e<=k:return
    s=s[a:a+e-k];fx[k:e,0]+=s*g*(1-pan)*2;fx[k:e,1]+=s*g*pan*2
def whoosh(L,f0,f1,pk=.6):
    m=int(L*sr);x=r.randn(m);u=np.arange(m)/m;o=np.zeros(m);B=2048;w=np.hanning(B)
    for i in range(0,m-B,B//2):
        q=f0*(f1/f0)**(i/m);X=np.fft.rfft(x[i:i+B]*w);fr=np.fft.rfftfreq(B,1/sr);o[i:i+B]+=np.fft.irfft(X*np.exp(-(np.log(np.maximum(fr,20)/q)/.45)**2))
    e=np.where(u<pk,(u/pk)**2.2,((1-u)/(1-pk))**1.6);o*=e;return o/np.abs(o).max()
def boom(f=48,L=2.2):
    tt=np.arange(int(L*sr))/sr;return np.sin(2*np.pi*(f*tt+22*(1-np.exp(-tt*9))/9))*np.exp(-tt*2.2)
air=lp(r.randn(n),420);fx+=(air*np.interp(t,[0,3.5,5,9,12.4,14,18,24,27,29,36,39,40,43.8],[.3,.5,.9,.4,.9,.5,.5,.6,1.1,.5,.4,1.1,.4,.3])*.09)[:,None]
# a slow heartbeat inside the eye
for q in np.arange(13.6,27,1.05):
    for d,g in ((0,.30),(.24,.19)):add(boom(44,.7)*np.exp(-np.arange(int(.7*sr))/sr*7),q+d,g)
for at,L_,a_,b_,gg in ((3.4,2.4,300,1500,.28),(10.6,2.4,260,1500,.24),(14.6,2.0,500,2200,.16),(24.2,3.2,260,3000,.30),(27.7,2.0,1600,300,.20),(37.85,1.95,2800,240,.55)):add(whoosh(L_,a_,b_,.75 if at<37 else .55),at,gg)
for at,g_ in ((.05,.35),(4.6,.30),(12.45,.45),(15.6,.35),(19.3,.30),(28.6,.35),(36.0,.55),(39.75,.50)):add(boom(),at,g_)
def tick(f,L=.35):
    tt=np.arange(int(L*sr))/sr;return sum(a*np.sin(2*np.pi*f*q*tt)*np.exp(-tt*d) for q,a,d in ((1,1,22),(2.76,.6,34),(5.4,.3,50)))
for i in range(34):add(tick(r.uniform(1700,4600),.6),r.uniform(11.4,15.4),r.uniform(.006,.018),r.rand())
for i,(q,m_) in enumerate(((30.6,69),(31.15,76),(31.7,84))):add(bell(m_,2.2),q-.1,.09,.25+.25*i)
for m_ in (69,76,84):add(bell(m_,2.6),32.1,.05)
for i in range(40):add(tick(r.uniform(900,2600),.4),r.uniform(28.6,35),r.uniform(.004,.012),r.rand())
# photon: falling shimmer then a bright hit
m=int(.62*sr);tt=np.arange(m)/sr;add(np.sin(2*np.pi*(3200*tt-1500*tt*tt))*(tt/.62)**2,35.38,.035)
for i,m_ in enumerate((88,95,100)):add(bell(m_,3.),36.0+.03*i,.07,.4+.1*i)
add(lp(r.randn(int(.12*sr)),1400)*np.exp(-np.arange(int(.12*sr))/sr*40),42.74,.10)
L=int(2.6*sr);ir=r.randn(L,2)*np.exp(-np.arange(L)/sr*2.4)[:,None];ir=np.stack([lp(ir[:,c],4500) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve((mus+fx*.6)[:,c],ir[:,c])[:n] for c in (0,1)],1);mix=mus*.8+fx+wet*.45
AT=[.35,4.5,9.2,13.4,15.95,19.3,24.6,28.9,34.2,38.95];v=np.zeros(n)
for i,a in enumerate(AT):
    s,q=sf.read(f'n{i}.wav');s=s/np.sqrt(np.mean(s[np.abs(s)>.02]**2))*.125;k=int(a*sr);e=min(n,k+len(s));v[k:e]+=s[:e-k];print(a,round(a+len(s)/sr,2))
v=lp(v,80,2,'high');env=np.sqrt(np.maximum(lp(v**2,3,1),0));duck=1-.55*np.clip(env/.06,0,1);rv=np.stack([fftconvolve(v,ir[:,c])[:n] for c in (0,1)],1)
mix=mix/np.sqrt(np.mean(mix**2))*.085;out=mix*duck[:,None]+v[:,None]+rv*.05
out*=np.clip(t/.05,0,1)[:,None]*np.clip((DUR-t)/.6,0,1)[:,None];out=np.tanh(out*1.25)/1.25;out*=min(1.6,.93/np.abs(out).max());sf.write('mix.wav',out,sr);print('peak',np.abs(out).max(),'rms',20*np.log10(np.sqrt(np.mean(out**2))))
