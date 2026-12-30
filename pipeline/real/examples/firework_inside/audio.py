import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
sr=44100;DUR=43.4;n=int(sr*DUR);t=np.arange(n)/sr;r=np.random.RandomState(5)
hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2,b='low'):return sosfilt(butter(o,f,b,fs=sr,output='sos'),x)
AT=[.3,4.15,8.75,11.5,14.6,18.2,24.1,25.95,28.8,32.5,37.6]
def pl(m,L,k):
    tt=np.arange(int(L*sr))/sr;f=hz(m);return sum(a*np.sin(2*np.pi*f*q*tt+.3*q)*np.exp(-tt*d) for q,a,d in k)*np.clip(tt/.004,0,1)
EP=((1,1,1.6),(2,.35,2.6),(3,.10,4),(4,.12,7),(7,.05,16));BA=((1,1,1.3),(2,.3,2.2),(3,.08,4))
def put(b,s,at,g,pan=.5):
    k=int(at*sr);e=min(len(b),k+len(s))
    if e>k>=0:b[k:e,0]+=s[:e-k]*g*(1-pan)*2;b[k:e,1]+=s[:e-k]*g*pan*2
pad=np.zeros((n,2));CH=[(0,[45,57,60,64,71]),(4.0,[41,53,57,60,67]),(8.6,[43,55,59,62,69]),(11.4,[45,52,57,60,67]),(14.5,[41,53,57,64,67]),(18.1,[48,55,60,64,71]),(19.9,[43,55,59,62,69]),(21.1,[45,57,60,64,71]),(24.0,[38,50,57,60,65]),(28.4,[41,53,57,60,67]),(32.4,[43,55,59,62,69]),(36.75,[48,55,60,64,72]),(38.8,[43,55,62,67,71]),(40.4,[45,57,64,69,72]),(41.9,[41,53,60,65,69])];EN=DUR
for i,(a,c) in enumerate(CH):
    b=(CH[i+1][0] if i+1<len(CH) else EN)+1.6;k0,k1=int(a*sr),min(n,int(b*sr));tt=np.arange(k1-k0)/sr;L=(k1-k0)/sr;env=np.clip(tt/1.6,0,1)**1.3*np.clip((L-tt)/1.6,0,1)
    for m in c:
        for ch in (0,1):
            s=0
            for d in (-.06,0,.07):
                fq=hz(m+d*(1 if ch else -1));p=r.rand()*6.28
                for h in range(1,7):
                    if fq*h<3200:s=s+np.sin(2*np.pi*fq*h*tt+p*h)/h**1.9
            pad[k0:k1,ch]+=s*env*(1+.12*np.sin(2*np.pi*.17*tt+m))*(.05 if m>46 else .07)
BE=((1,1,1.7),(2,.5,2.6),(3.01,.25,4),(5.4,.1,7));x=.4
while x<41:
    if not 36<x<37:put(pad,pl([76,79,81,84,86,88,91][r.randint(7)],3.2,BE),x,(.042 if x>37 else .027)*r.uniform(.5,1),r.uniform(.25,.75))
    x+=r.choice([.36,.72,.72] if x>37 else [.72,1.44,1.44,2.16])
fx=np.zeros((n,2))
def whoosh(L,f0,f1,pk=.7):
    m=int(L*sr);x=r.randn(m);u=np.arange(m)/m;o=np.zeros(m);B=2048;w=np.hanning(B)
    for i in range(0,m-B,B//2):
        q=f0*(f1/f0)**(i/m);X=np.fft.rfft(x[i:i+B]*w);fr=np.fft.rfftfreq(B,1/sr);o[i:i+B]+=np.fft.irfft(X*np.exp(-(np.log(np.maximum(fr,20)/q)/.45)**2))
    o*=np.where(u<pk,(u/pk)**2.2,((1-u)/(1-pk))**1.6);return o/np.abs(o).max()
def boom(f=46,L=2.2):
    tt=np.arange(int(L*sr))/sr;return np.sin(2*np.pi*(f*tt+22*(1-np.exp(-tt*9))/9))*np.exp(-tt*2.2)
def bang(L=2.6,f=62):
    q=int(L*sr);tt=np.arange(q)/sr;z=lp(r.randn(q),900)*np.exp(-tt*7)*2.2+lp(r.randn(q),220)*np.exp(-tt*2.0)*3+np.sin(2*np.pi*(f*tt*.6+14*(1-np.exp(-tt*12))/12*3))*np.exp(-tt*3)*.9;z*=np.clip(tt/.002,0,1);return z/np.abs(z).max()
def crackle(L,rate):
    q=int(L*sr);o=np.zeros(q)
    for p in np.where(r.rand(q)<rate/sr)[0]:
        w=r.randint(60,420);e=min(q,p+w);o[p:e]+=(r.randn(w)*np.exp(-np.arange(w)/(w*.22)))[:e-p]*r.uniform(.15,1)**2
    u=np.arange(q)/q;return lp(o,1500,1,'high')*np.clip(u/.15,0,1)*(1-u)**1.2
for at,L,a_,b_,g in ((3.7,2.6,300,1500,.18),(8.5,3.3,250,2200,.34),(15.0,1.2,1400,400,.12),(27.3,1.5,400,1400,.18),(32.3,1.3,500,1500,.12),(35.6,1.1,1500,500,.12)):put(fx,whoosh(L,a_,b_),at,g)
# opening bangs, then time stops: pitch-down sweep
put(fx,bang(),.0,.42);put(fx,bang(2.,75),.35,.16,.25);put(fx,bang(2.,80),.6,.16,.75);put(fx,crackle(2.6,130),.25,.20)
q=int(1.5*sr);tt=np.arange(q)/sr;put(fx,np.sin(2*np.pi*(340*tt-105*tt*tt))*np.sin(np.pi*tt/1.5)**1.5,2.1,.05)
# the bead burning, close
fire_=lp(r.randn(n),700)*(1+.7*lp(r.randn(n),9)*6)*np.interp(t,[11,12.8,23.8,24.8],[0,1,1,0]);fx+=(fire_*.075)[:,None];put(fx,crackle(12.,26)[:],12.2,.10,.6)
for at,m_ in ((18.25,76),(19.9,79),(21.1,83)):
    for d_ in (0,.09):put(fx,pl(m_+(12 if d_ else 0),2.4,BE),at+d_,.09)
# rewind: a bang played backwards, tape flutter
z=bang(3.6)[::-1];put(fx,z*np.linspace(0,1,len(z))**1.5,24.15,.40);q=int(3.4*sr);u=np.arange(q)/q;put(fx,np.sin(2*np.pi*np.cumsum(180+900*u**2.5)/sr)*np.sin(np.pi*u)**.8*(.6+.4*np.sin(2*np.pi*np.cumsum(9+20*u)/sr)),24.2,.035)
for at,g in ((28.72,.5),(36.30,.35)):
    q=int(.35*sr);tt=np.arange(q)/sr;put(fx,(np.sin(2*np.pi*110*tt)*np.exp(-tt*22)+lp(r.randn(q),1800)*np.exp(-tt*60)*.8),at,g*.5)
q=int(.45*sr);put(fx,lp(r.randn(q),5000,1,'high')*np.linspace(0,1,q)**2,36.3,.05)
# finale
put(fx,bang(3.4,52),36.75,.75);put(fx,crackle(3.4,220),37.0,.26)
import drv
for b in drv.F2[1:]:put(fx,bang(2.2,r.uniform(58,85)),36.75+b.b+.12,.17,.5+float(np.clip(b.c[0]/500,-.4,.4)));put(fx,crackle(1.8,90),36.75+b.b+.3,.09,.5+float(np.clip(b.c[0]/500,-.4,.4)))
L=int(2.4*sr);ir=r.randn(L,2)*np.exp(-np.arange(L)/sr*2.6)[:,None];ir=np.stack([lp(ir[:,c],4500) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
mus=pad*.8;wet=np.stack([fftconvolve((pad+0+fx*.6)[:,c],ir[:,c])[:n] for c in (0,1)],1);mix=mus*.8+fx+wet*.45
v=np.zeros(n)
for i,a in enumerate(AT):
    s,q=sf.read(f'n{i}.wav');s=s/np.sqrt(np.mean(s[np.abs(s)>.02]**2))*.125;k=int(a*sr);e=min(n,k+len(s));v[k:e]+=s[:e-k];print(a,round(a+len(s)/sr,2))
v=lp(v,80,2,'high');env=np.sqrt(np.maximum(lp(v**2,3,1),0));duck=1-.55*np.clip(env/.06,0,1);rv=np.stack([fftconvolve(v,ir[:,c])[:n] for c in (0,1)],1)
for a,b in ((0,7),(8,34),(37,43)):print(a,b,'mus rms',np.sqrt(np.mean(mix[int(a*sr):int(b*sr)]**2)).round(3))
mix=mix/np.sqrt(np.mean(mix**2))*.085;out=mix*duck[:,None]+v[:,None]+rv*.05
out*=np.clip(t/.03,0,1)[:,None]*np.clip((DUR-t)/.6,0,1)[:,None];out=np.tanh(out*1.25)/1.25;out*=min(1.6,.93/np.abs(out).max());sf.write('mix.wav',out,sr);print('peak',np.abs(out).max(),'rms',20*np.log10(np.sqrt(np.mean(out**2))))
