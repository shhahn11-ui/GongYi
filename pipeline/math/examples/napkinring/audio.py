import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
sr=44100;DUR=44.6;n=int(sr*DUR);t=np.arange(n)/sr;r=np.random.RandomState(129)
hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2,b='low'):return sosfilt(butter(o,f,b,fs=sr,output='sos'),x)
mus=np.zeros((n,2))
# pads: slow chords
CH=[(0,[41,53,57,60,65,69]),(3.9,[46,53,58,62,65]),(6.9,[38,50,57,60,65]),(10.2,[43,55,58,62,65]),(12.6,[36,48,55,60,64]),(15.0,[41,53,57,60,65,72]),(16.6,[38,50,57,62,65]),(20.0,[46,53,58,62,65]),(23.0,[43,55,58,62,67]),(25.8,[48,55,60,64,67]),(27.3,[38,50,57,60,65]),(30.7,[41,53,57,60,65,69]),(32.0,[46,53,58,62,65]),(35.6,[48,55,60,64,67]),(37.1,[46,53,58,62,65]),(41.3,[41,53,57,60,65,69,77])]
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
SC_=[72,74,77,79,81,84,86,89];
x=1.;j=0
while x<42.5:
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
def tick(f,L=.35):
    tt=np.arange(int(L*sr))/sr;return sum(a*np.sin(2*np.pi*f*q*tt)*np.exp(-tt*d) for q,a,d in ((1,1,22),(2.76,.6,34),(5.4,.3,50)))
def knock(f=170,L=.3): # 나무 두드림
    m=int(L*sr);tt=np.arange(m)/sr;return sum(a*np.sin(2*np.pi*f*q*tt)*np.exp(-tt*d) for q,a,d in ((1,1,26),(2.3,.55,40),(4.1,.35,60)))+lp(r.randn(m),2500)*np.exp(-tt*120)*.8
def pluck(m,L=.5):
    k=int(sr/hz(m));z=lp(r.randn(k),5000);o=np.zeros(int(L*sr));o[:k]=z
    for i in range(k,len(o),k):
        q=z*.5+np.roll(z,1)*.5;z=q*.985;e=min(len(o),i+k);o[i:e]=z[:e-i]
    return o/np.abs(o).max()
add(boom(),.03,.3)
def chime(at,g=.07):
    for i,m_ in enumerate([77,81,84,89]):add(bell(m_,3.),at+i*.05,g,.3+.13*i)
def grind(L):
    m=int(L*sr);u=np.arange(m)/m;return lp(lp(r.randn(m),1800),250,2,'high')*np.sin(np.pi*u)**.6*(.7+.3*np.sin(np.arange(m)/sr*2*np.pi*13))
def cut(L=.5):
    m=int(L*sr);u=np.arange(m)/m;return lp(lp(r.randn(m),6500),1800,2,'high')*np.sin(np.pi*u)**1.5
chime(4.15);add(boom(),4.15,.3)
add(knock(140),6.85,.1);add(whoosh(1.5,250,1300,.8),7.0,.08)
add(grind(2.5),8.5,.05);add(tick(hz(84),.9),11.05,.1);add(knock(220),11.05,.08)
for at,g_ in ((13.0,.05),(13.7,.035),(14.4,.022)):add(tick(1900,.5),at,g_)
chime(15.2);add(boom(),15.2,.35)
add(cut(.9),18.2,.05);add(knock(260),19.4,.07);add(tick(hz(77),.8),19.65,.06,.3);add(tick(hz(81),.8),20.85,.06,.7)
add(tick(hz(77),.8),23.25,.055);add(tick(hz(79),.8),24.05,.055);add(cut(.3),25.75,.09);add(tick(hz(84),.9),25.95,.07);add(tick(hz(89),1.),26.4,.07)
add(whoosh(2.9,350,900,.5),27.4,.05);chime(30.85);add(boom(),30.85,.4)
add(whoosh(3.2,250,1500,.85),32.1,.08);add(tick(hz(89),1.1),34.95,.07)
add(knock(300),37.2,.07);add(tick(hz(81),.8),38.85,.06);chime(42.3);add(boom(),42.3,.35)
# reverb
L=int(2.6*sr);ir=r.randn(L,2)*np.exp(-np.arange(L)/sr*2.4)[:,None];ir=np.stack([lp(ir[:,c],4500) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve((mus+fx*.6)[:,c],ir[:,c])[:n] for c in (0,1)],1);mix=mus*.8+fx+wet*.45
# narration
AT=[.25,7.0,12.75,16.75,23.0,27.4,32.0,37.2];FNM=['n%d'%i for i in range(8)];v=np.zeros(n)
for i,a in enumerate(AT):
    s,q=sf.read(FNM[i]+'.wav');s=s/np.sqrt(np.mean(s[np.abs(s)>.02]**2))*.125;k=int(a*sr);e=min(n,k+len(s));v[k:e]+=s[:e-k];print(a,round(a+len(s)/sr,2))
v=lp(v,80,2,'high');env=np.sqrt(np.maximum(lp(v**2,3,1),0));duck=1-.55*np.clip(env/.06,0,1)
rv=np.stack([fftconvolve(v,ir[:,c])[:n] for c in (0,1)],1)
mix=mix/np.sqrt(np.mean(mix**2))*.085;out=mix*duck[:,None]+v[:,None]*1.0+rv*.05
out*=np.clip(t/.05,0,1)[:,None]*np.clip((DUR-t)/.8,0,1)[:,None];out=np.tanh(out*1.25)/1.25;out*=min(1.6,.93/np.abs(out).max());sf.write('mix.wav',out,sr);print('peak',np.abs(out).max(),'rms',20*np.log10(np.sqrt(np.mean(out**2))))
