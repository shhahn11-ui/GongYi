import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
sr=44100;DUR=43.6;n=int(sr*DUR);t=np.arange(n)/sr;r=np.random.RandomState(8)
hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2,b='low'):return sosfilt(butter(o,f,b,fs=sr,output='sos'),x)
mus=np.zeros((n,2))
CH=[(0,[48,55,60,64,67]),(4.0,[45,52,60,64,67]),(7.8,[41,53,57,60,64]),(11.3,[43,50,55,59,62]),(14.8,[45,52,57,60,64]),(18.8,[41,48,57,60,65]),(23.6,[38,50,53,57,62]),(27.0,[43,50,55,60,62]),(30.7,[40,52,55,59,64]),(33.5,[41,53,57,60,64]),(36.4,[45,52,57,60,64]),(39.2,[41,53,57,60,67]),(41.6,[48,55,60,64,67])]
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

def flapw(at,g):add(lp(r.randn(int(.34*sr)),700)*np.sin(np.pi*np.linspace(0,1,int(.34*sr)))**2,at,g)
for q in (.05,.62,1.18,1.75,2.3):flapw(q,.11)
for q in (35.0,35.5,36.3,39.5,40.1,40.7,41.9,42.5):flapw(q,.12)
for at,L_,a_,b_,gg in ((3.2,2.2,300,1700,.30),(5.6,1.8,400,2000,.16),(8.4,1.6,400,1900,.15),(12.0,2.4,300,2400,.22),(15.0,3.0,1500,260,.26),(28.2,1.5,300,1800,.26),(29.6,2.8,2600,260,.42),(36.0,1.4,300,1200,.16)):add(whoosh(L_,a_,b_,.7),at,gg)
for at,g_ in ((.05,.35),(4.9,.28),(8.7,.24),(14.4,.30),(17.2,.42),(21.4,.30),(28.35,.32),(31.6,.40),(37.0,.42),(40.2,.40)):add(boom(),at,g_)
def tick(f,L=.35):
    tt=np.arange(int(L*sr))/sr;return sum(a*np.sin(2*np.pi*f*q*tt)*np.exp(-tt*d) for q,a,d in ((1,1,22),(2.76,.6,34),(5.4,.3,50)))
for i in range(26):add(tick(r.uniform(1700,4600),.6),r.uniform(5,14),r.uniform(.004,.012),r.rand())
# light packets: down-glide, then a rising chord when the blue comes back
PK=[19.2,19.9,20.5,21.1,21.6,21.9,22.3,22.7,23.1,23.4,23.9,24.4,24.7,25.2]
for i,a in enumerate(PK):
    m=int(.55*sr);tt=np.arange(m)/sr;add(np.sin(2*np.pi*(2400*tt-1100*tt*tt))*np.sin(np.pi*tt/.55)**2,a,.018,.3+.4*(i%2))
    for k,m_ in enumerate((84,88,91,96)):add(bell(m_,1.6),a+.56+.07*k,.018,.3+.13*k)
    add(tick(180,.5),a+1.45,.05)
# liquid rising
m=int(1.5*sr);tt=np.arange(m)/sr;add(lp(r.randn(m),900)*np.sin(np.pi*tt/1.5)**2,26.95,.10)
for i in range(16):
    f=r.uniform(420,980);m=int(.09*sr);tt=np.arange(m)/sr;add(np.sin(2*np.pi*(f*tt+f*3.*tt*tt))*np.sin(np.pi*tt/.09),r.uniform(27.0,28.4),r.uniform(.02,.05),r.rand())
for k,m_ in enumerate((76,79,83,88)):add(bell(m_,2.6),31.5+.06*k,.045,.3+.1*k)
for k,m_ in enumerate((79,84,88,91)):add(bell(m_,3.),40.15+.07*k,.05,.3+.1*k)
L=int(2.6*sr);ir=r.randn(L,2)*np.exp(-np.arange(L)/sr*2.4)[:,None];ir=np.stack([lp(ir[:,c],4500) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve((mus+fx*.6)[:,c],ir[:,c])[:n] for c in (0,1)],1);mix=mus*.8+fx+wet*.45
AT=[.35,4.0,8.0,11.5,15.2,18.9,23.8,27.2,30.9,36.5,39.3];v=np.zeros(n)
for i,a in enumerate(AT):
    s,q=sf.read(f'n{i}.wav');s=s/np.sqrt(np.mean(s[np.abs(s)>.02]**2))*.125;k=int(a*sr);e=min(n,k+len(s));v[k:e]+=s[:e-k];print(a,round(a+len(s)/sr,2))
v=lp(v,80,2,'high');env=np.sqrt(np.maximum(lp(v**2,3,1),0));duck=1-.55*np.clip(env/.06,0,1);rv=np.stack([fftconvolve(v,ir[:,c])[:n] for c in (0,1)],1)
mix=mix/np.sqrt(np.mean(mix**2))*.085;out=mix*duck[:,None]+v[:,None]+rv*.05
out*=np.clip(t/.05,0,1)[:,None]*np.clip((DUR-t)/.6,0,1)[:,None];out=np.tanh(out*1.25)/1.25;out*=min(1.6,.93/np.abs(out).max());sf.write('mix.wav',out,sr);print('peak',np.abs(out).max(),'rms',20*np.log10(np.sqrt(np.mean(out**2))))
