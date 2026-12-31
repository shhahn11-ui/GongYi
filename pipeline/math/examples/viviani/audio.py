import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
sr=44100;DUR=55.2;n=int(sr*DUR);t=np.arange(n)/sr;r=np.random.RandomState(131)
hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2,b='low'):return sosfilt(butter(o,f,b,fs=sr,output='sos'),x)
mus=np.zeros((n,2))
# pads: slow chords
CH=[(0, [43, 55, 59, 62, 66, 71]), (3.2, [48, 55, 60, 64, 67]), (5.4, [43, 55, 59, 62, 66, 71]), (8.3, [40, 52, 55, 59, 64, 67]), (10.4, [50, 57, 62, 66, 69]), (13.0, [40, 52, 55, 59, 64, 67]), (16.9, [48, 55, 60, 64, 67]), (21.2, [43, 55, 59, 62, 66, 71]), (23.7, [48, 55, 60, 64, 67]), (27.4, [50, 57, 62, 66, 69]), (31, [47, 54, 59, 62, 66]), (32.8, [48, 55, 60, 64, 67]), (35.0, [50, 57, 62, 66, 69]), (37.0, [43, 55, 59, 62, 66, 71]), (38.3, [40, 52, 55, 59, 64, 67]), (41.2, [47, 54, 59, 62, 66]), (43.9, [48, 55, 60, 64, 67]), (48.4, [50, 57, 62, 66, 69]), (51.2, [48, 55, 60, 64, 67]), (52.8, [43, 55, 59, 62, 66, 71, 74])]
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
SC_=[71,74,76,79,81,83,86,88];
x=1.;j=0
while x<53:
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
g_=lp(lp(r.randn(n),2600),500,2,'high');g_/=g_.std() # 구르는 소리
sea=lp(lp(r.randn(n),1500),180,2,'high');sea/=sea.std() # 파도
rl=np.interp(t,[0,.1,43.7,44.1,51.0,51.4,54.6,55.2],[1,1,1,0,0,1,1,0])*(.5+.5*np.sin(2*np.pi*t/4.3-1)**2)
sw=lp(r.randn(n),900);sw/=sw.std();fx+=np.stack([sea*.010*rl,np.roll(sea,900)*.010*rl],1)
def chime(at,g=.07):
    for i,m_ in enumerate([74,79,83,86]):add(bell(m_,3.),at+i*.05,g,.3+.13*i)
def slide(at,L=.9):add(whoosh(L,350,900,.55),at,.045);add(knock(210,.25),at+L-.05,.06)
add(boom(),.03,.3);chime(.05,.05)
for a_,L in ((.3,1.),(1.3,1.5),(3.0,1.5),(5.4,.9),(7.5,.9),(8.7,1.2),(10.0,1.1),(11.3,1.4),(30.7,.9),(31.7,.9),(32.7,1.1),(38.8,1.2),(40.1,1.5),(41.7,1.2),(47.1,1.1),(48.4,1.),(49.5,1.)):slide(a_,L)
add(pluck(62,.8),13.2,.08)
for i in range(3):add(tick(hz([74,79,83][i]),.8),14.75+.45*i,.05,.35+.15*i);add(pluck([67,71,74][i],.8),17.0+.3*i,.07);add(tick(hz([79,83,86][i]),.8),18.6+.35*i,.045)
chime(21.5,.045);add(tick(hz(79),.8),25.6,.05);chime(28.85,.06)
for i in range(3):add(whoosh(.9,400,1200,.6),34.75+.28*i,.05);add(knock(260+60*i),35.68+.28*i,.10)
chime(36.95);add(boom(),36.95,.45)
add(tick(hz(65),.9),42.0,.06);add(tick(hz(64),1.),42.2,.06);chime(45.4,.05);chime(52.8);add(boom(),52.8,.4)
# reverb
L=int(2.6*sr);ir=r.randn(L,2)*np.exp(-np.arange(L)/sr*2.4)[:,None];ir=np.stack([lp(ir[:,c],4500) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve((mus+fx*.6)[:,c],ir[:,c])[:n] for c in (0,1)],1);mix=mus*.8+fx+wet*.45
# narration
AT=[.3,5.7,13.2,14.6,23.75,32.9,38.55,44.2,51.6];FNM=['n%d'%i for i in range(9)];v=np.zeros(n)
for i,a in enumerate(AT):
    s,q=sf.read(FNM[i]+'.wav');s=s/np.sqrt(np.mean(s[np.abs(s)>.02]**2))*.125;k=int(a*sr);e=min(n,k+len(s));v[k:e]+=s[:e-k];print(a,round(a+len(s)/sr,2))
v=lp(v,80,2,'high');env=np.sqrt(np.maximum(lp(v**2,3,1),0));duck=1-.55*np.clip(env/.06,0,1)
rv=np.stack([fftconvolve(v,ir[:,c])[:n] for c in (0,1)],1)
mix=mix/np.sqrt(np.mean(mix**2))*.085;out=mix*duck[:,None]+v[:,None]*1.0+rv*.05
out*=np.clip(t/.05,0,1)[:,None]*np.clip((DUR-t)/.8,0,1)[:,None];out=np.tanh(out*1.25)/1.25;out*=min(1.6,.93/np.abs(out).max());sf.write('mix.wav',out,sr);print('peak',np.abs(out).max(),'rms',20*np.log10(np.sqrt(np.mean(out**2))))
