import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
sr=44100;DUR=44.0;n=int(sr*DUR);t=np.arange(n)/sr;r=np.random.RandomState(5)
hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2,b='low'):return sosfilt(butter(o,f,b,fs=sr,output='sos'),x)
AT=[.3,4.3,6.6,10.1,14.7,19.5,22.3,25.3,28.4,32.8,35.9,39.7]
def pl(m,L,k):
    tt=np.arange(int(L*sr))/sr;f=hz(m);return sum(a*np.sin(2*np.pi*f*q*tt+.3*q)*np.exp(-tt*d) for q,a,d in k)*np.clip(tt/.004,0,1)
EP=((1,1,1.6),(2,.35,2.6),(3,.10,4),(4,.12,7),(7,.05,16));BA=((1,1,1.3),(2,.3,2.2),(3,.08,4))
def put(b,s,at,g,pan=.5):
    k=int(at*sr);e=min(len(b),k+len(s))
    if e>k>=0:b[k:e,0]+=s[:e-k]*g*(1-pan)*2;b[k:e,1]+=s[:e-k]*g*pan*2
# ---- slow-time pad
pad=np.zeros((n,2));CH=[(0,[41,53,57,60,64]),(4.4,[38,50,57,60,65]),(9.8,[45,52,57,60,67]),(14.6,[41,48,57,64,67]),(19.3,[43,50,59,62,67]),(22.2,[40,52,55,59,64]),(25.2,[38,50,57,60,64]),(28.2,[45,52,57,60,64]),(33.4,[41,53,57,60,67]),(36.2,[43,55,59,62,67]),(39.6,[36,48,55,60,64])];EN=42.4
for i,(a,c) in enumerate(CH):
    b=(CH[i+1][0] if i+1<len(CH) else EN)+1.6;k0,k1=int(a*sr),min(n,int(b*sr));tt=np.arange(k1-k0)/sr;L=(k1-k0)/sr;env=np.clip(tt/(1.6 if a>1 else .25),0,1)**1.3*np.clip((L-tt)/1.6,0,1)
    for m in c:
        for ch in (0,1):
            s=0
            for d in (-.06,0,.07):
                fq=hz(m+d*(1 if ch else -1));p=r.rand()*6.28
                for h in range(1,7):
                    if fq*h<3200:s=s+np.sin(2*np.pi*fq*h*tt+p*h)/h**1.9
            pad[k0:k1,ch]+=s*env*(1+.12*np.sin(2*np.pi*.17*tt+m))*(.05 if m>46 else .07)
BE=((1,1,1.7),(2,.5,2.6),(3.01,.25,4),(5.4,.1,7));x=.4
while x<43:put(pad,pl([76,79,81,84,86,88,91][r.randint(7)],3.2,BE),x,.027*r.uniform(.5,1),r.uniform(.25,.75));x+=r.choice([.72,1.44,1.44,2.16])
fx=np.zeros((n,2))
def whoosh(L,f0,f1,pk=.7):
    m=int(L*sr);x=r.randn(m);u=np.arange(m)/m;o=np.zeros(m);B=2048;w=np.hanning(B)
    for i in range(0,m-B,B//2):
        q=f0*(f1/f0)**(i/m);X=np.fft.rfft(x[i:i+B]*w);fr=np.fft.rfftfreq(B,1/sr);o[i:i+B]+=np.fft.irfft(X*np.exp(-(np.log(np.maximum(fr,20)/q)/.45)**2))
    o*=np.where(u<pk,(u/pk)**2.2,((1-u)/(1-pk))**1.6);return o/np.abs(o).max()
def boom(f=46,L=2.2):
    tt=np.arange(int(L*sr))/sr;return np.sin(2*np.pi*(f*tt+22*(1-np.exp(-tt*9))/9))*np.exp(-tt*2.2)
for at,L,a,b,g in ((3.6,3.6,250,1900,.34),(8.4,2.2,1500,300,.15),(14.9,2.6,260,1200,.16),(17.4,2.2,1300,300,.14),(21.7,1.8,300,900,.14),(25.0,3.2,250,2400,.34),(34.7,3.8,260,2800,.42)):put(fx,whoosh(L,a,b),at,g)
for at,g in ((.05,.25),(7.6,.30),(19.6,.26),(23.2,.34),(28.1,.42),(33.45,.55),(38.6,.35)):put(fx,boom(),at,g)
# lamps: soft red/green/blue notes when named; lights going out
for at,m in ((13.05,69),(13.55,76),(20.4,69),(20.7,76),(21.0,81)):put(fx,pl(m,2.4,BE),at,.085)
for q,m in enumerate((81,76,69,64)):put(fx,pl(m,1.2,BE),23.3+.16*q,.06,.3+.12*q)
# hops of electrons (left) and holes (right), then sparks
x=28.6
while x<33.3:put(fx,pl([88,91,93,96][r.randint(4)],.5,BE),x,.020,.3);put(fx,pl([64,67,69,72][r.randint(4)],.6,BE),x+.15,.024,.7);x+=.30
for q,m in enumerate((76,81,88,93)):put(fx,pl(m,3.2,BE),33.45+.03*q,.085,.35+.1*q)
for q in range(13):put(fx,pl([81,84,88,91,93,96][r.randint(6)],1.6,BE),34.0+.95*(q/13)**.8,.040,r.uniform(.2,.8))
L=int(2.4*sr);ir=r.randn(L,2)*np.exp(-np.arange(L)/sr*2.6)[:,None];ir=np.stack([lp(ir[:,c],4500) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
mus=pad*.62;wet=np.stack([fftconvolve((pad+fx*.6)[:,c],ir[:,c])[:n] for c in (0,1)],1);mix=mus*.8+fx+wet*.45
v=np.zeros(n)
for i,a in enumerate(AT):
    s,q=sf.read(f'n{i}.wav');s=s/np.sqrt(np.mean(s[np.abs(s)>.02]**2))*.125;k=int(a*sr);e=min(n,k+len(s));v[k:e]+=s[:e-k];print(a,round(a+len(s)/sr,2))
v=lp(v,80,2,'high');env=np.sqrt(np.maximum(lp(v**2,3,1),0));duck=1-.55*np.clip(env/.06,0,1);rv=np.stack([fftconvolve(v,ir[:,c])[:n] for c in (0,1)],1)
for a,b in ((0,7),(8,28),(28,44)):print(a,b,'mus rms',np.sqrt(np.mean(mix[int(a*sr):int(b*sr)]**2)).round(3))
mix=mix/np.sqrt(np.mean(mix**2))*.085;out=mix*duck[:,None]+v[:,None]+rv*.05
out*=np.clip(t/.03,0,1)[:,None]*np.clip((DUR-t)/.6,0,1)[:,None];out=np.tanh(out*1.25)/1.25;out*=min(1.6,.93/np.abs(out).max());sf.write('mix.wav',out,sr);print('peak',np.abs(out).max(),'rms',20*np.log10(np.sqrt(np.mean(out**2))))
