import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
sr=44100;DUR=45.4;n=int(sr*DUR);t=np.arange(n)/sr;r=np.random.RandomState(6)
hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2,b='low'):return sosfilt(butter(o,f,b,fs=sr,output='sos'),x)
mus=np.zeros((n,2))
# pads: slow chords
CH=[(0,[38,50,57,60,65]),(4.8,[34,46,53,58,62]),(8.8,[31,43,50,58,62]),(11.8,[36,48,55,60,64]),(16.2,[33,45,52,60,64]),(18.8,[38,50,57,60,65]),(23.2,[34,46,53,57,62]),(27.4,[31,43,50,55,58]),(33.3,[41,53,60,64,69]),(37.4,[36,48,55,62,64]),(40.3,[41,53,60,65,69,72])]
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
SC_=[74,77,79,81,84,86,89,93];
x=1.;j=0
while x<44:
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
air=lp(r.randn(n),500);fx+=(air*(.6+.4*np.sin(t*.8)*np.sin(t*.31+1))*np.interp(t,[0,3,4.5,8,22,24,33,37,38.5,39.6,40.3,41,45.4],[.35,.5,1,.7,.5,.9,.45,.4,1.2,.8,1.,.5,.6])*.10)[:,None]
rum=lp(r.randn(n),75,3);fx+=(rum*np.interp(t,[0,4,12,22,23.5,28,30.5,33,37,38.4,39.5,40,45.4],[0,.2,.45,.6,1.6,1.4,.9,.5,.5,1.6,.6,0,0])*.55)[:,None]
for at,L_,a_,b_,gg in ((2.4,2.6,300,1500,.30),(10.6,2.4,260,1700,.20),(17.6,2.2,400,2600,.16),(22.6,2.4,700,180,.34),(29.2,2.2,300,1200,.24),(37.0,2.9,180,2600,.50)):add(whoosh(L_,a_,b_),at,gg)
for at,g_ in ((.05,.35),(3.6,.40),(8.4,.30),(11.9,.42),(23.4,.55),(30.2,.50),(33.5,.35),(40.32,.55)):add(boom(),at,g_)
def tick(f,L=.35):
    tt=np.arange(int(L*sr))/sr;return sum(a*np.sin(2*np.pi*f*q*tt)*np.exp(-tt*d) for q,a,d in ((1,1,22),(2.76,.6,34),(5.4,.3,50)))
# pebbles falling down the shaft
for i in range(46):
    q=r.uniform(3.6,11.4);b=lp(r.randn(int(.07*sr)),r.uniform(500,1800),2)*np.exp(-np.arange(int(.07*sr))/sr*70);add(b,q,.16*r.uniform(.3,1),r.uniform(.2,.8))
# drill pipe knock
for at in (7.3,7.9,8.5):add(tick(310,.9)*.7+tick(523,.9)*.4,at,.05,.75)
# crystal chimes
for i in range(60):add(tick(r.uniform(1700,4800),.6),r.uniform(11.9,23.0),r.uniform(.006,.020),r.rand())
# molten bubbling
for i in range(40):
    m=int(.22*sr);tt=np.arange(m)/sr;f=r.uniform(70,170);add(np.sin(2*np.pi*(f*tt+f*1.6*tt*tt))*np.sin(np.pi*tt/.22)**2,r.uniform(23.4,29.6),.07*r.uniform(.3,1),r.uniform(.2,.8))
# under water bubbles, splash and waves
for i in range(26):
    m=int(.09*sr);tt=np.arange(m)/sr;f=r.uniform(400,1100);add(np.sin(2*np.pi*(f*tt+f*3*tt*tt))*np.exp(-tt*40),r.uniform(39.2,40.3),.06*r.uniform(.3,1),r.rand())
m=int(1.9*sr);tt=np.arange(m)/sr;add(lp(lp(r.randn(m),6500),350,2,'high')*np.exp(-tt*2.6)*np.clip(tt/.02,0,1),40.3,.30)
wv=lp(lp(r.randn(n),2600),180,2,'high');fx+=(wv*np.interp(t,[0,40.6,41.8,45.4],[0,0,1,1])*(.55+.45*np.sin((t-41)*1.5))*.10)[:,None]
for i,m_ in enumerate([77,81,84,89]):add(bell(m_,3.),41.0+i*.16,.05,.3+.13*i)
# reverb
L=int(2.6*sr);ir=r.randn(L,2)*np.exp(-np.arange(L)/sr*2.4)[:,None];ir=np.stack([lp(ir[:,c],4500) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve((mus+fx*.6)[:,c],ir[:,c])[:n] for c in (0,1)],1);mix=mus*.8+fx+wet*.45
# narration
AT=[.35,4.95,8.85,11.9,16.35,18.9,23.3,27.5,33.45,37.45,42.0];v=np.zeros(n)
for i,a in enumerate(AT):
    s,q=sf.read(f'n{i}.wav');s=s/np.sqrt(np.mean(s[np.abs(s)>.02]**2))*.125;k=int(a*sr);e=min(n,k+len(s));v[k:e]+=s[:e-k];print(a,round(a+len(s)/sr,2))
v=lp(v,80,2,'high');env=np.sqrt(np.maximum(lp(v**2,3,1),0));duck=1-.55*np.clip(env/.06,0,1)
rv=np.stack([fftconvolve(v,ir[:,c])[:n] for c in (0,1)],1)
mix=mix/np.sqrt(np.mean(mix**2))*.085;out=mix*duck[:,None]+v[:,None]*1.0+rv*.05
out*=np.clip(t/.05,0,1)[:,None]*np.clip((DUR-t)/.8,0,1)[:,None];out=np.tanh(out*1.25)/1.25;out*=min(1.6,.93/np.abs(out).max());sf.write('mix.wav',out,sr);print('peak',np.abs(out).max(),'rms',20*np.log10(np.sqrt(np.mean(out**2))))
