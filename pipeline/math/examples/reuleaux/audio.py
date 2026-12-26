import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
sr=44100;DUR=49.2;n=int(sr*DUR);t=np.arange(n)/sr;r=np.random.RandomState(27)
hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2,b='low'):return sosfilt(butter(o,f,b,fs=sr,output='sos'),x)
mus=np.zeros((n,2))
# pads: slow chords
CH=[(0,[41,53,60,65,69]),(5.3,[38,50,57,62,65]),(8.1,[34,46,58,62,65]),(13.1,[41,53,60,65,69]),(16.4,[36,48,55,60,64]),(19.7,[38,50,57,60,65]),(23.4,[34,46,53,58,62,65]),(26.8,[36,48,55,60,64]),(30.9,[41,53,60,65,69,72]),(34.2,[34,46,58,62,65]),(36.5,[38,50,57,62,65]),(39.8,[36,48,55,60,64]),(42.5,[34,46,58,62,65]),(45.6,[41,53,60,65,69,72])]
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
while x<47.6:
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
# 나무 구르는 소리
ro=lp(lp(r.randn(n),420),70,2,'high');ro/=ro.std();gr=lp(lp(r.randn(n),2600),900,2,'high');gr/=gr.std();mod=.7+.3*np.sin(t*5.3)*np.sin(t*2.1+1)
T_=[0,.05,5.2,5.4,8.0,8.2,12.9,13.2,19.6,19.9,31.8,32,36.4,36.6,42.4,42.7,48.2,49.2];G_=[0,1,1,.6,.6,.8,.8,0,0,.55,.55,1,1,.35,.35,.8,.8,0]
fx+=((ro*.020+gr*.0035)*mod*np.interp(t,T_,G_))[:,None]
for k in range(1,3):
    at=5.3+1.0472*k;add(knock(120,.4),at,.5);add(knock(230),at+.03,.25,.35);add(tick(1900,.25),at+.05,.05,.4);add(knock(300),at+.32,.13,.7)
add(knock(150),.02,.3)
for i in range(3):add(tick(hz([77,81,84][i]),.8),14.0+.4*i+.42,.05,.4+.1*i);add(whoosh(.55,700,1900,.6),16.7+.6*i,.10,.35+.15*i);add(tick(hz([84,86,89][i]),1.),17.25+.6*i,.07,.35+.15*i)
add(knock(140,.4),18.95,.35)
for at,m_ in ((21.3,81),(24.05,84),(26.8,86),(28.9,88)):add(tick(hz(m_),1.),at,.07)
for i,m_ in enumerate([77,81,84,89]):
    for at in (30.92,46.25):add(bell(m_,3.),at+i*.05,.07,.3+.13*i)
add(boom(),30.92,.45);add(boom(),46.25,.45);add(boom(),.03,.3)
for i in range(7):add(tick(2350+40*i,.5),36.75+.9*i*.8,.035,.5) # 동전 모서리
add(bell(96,2.),36.6,.05);add(whoosh(1.2,1800,500,.5),31.6,.10);add(whoosh(1.,1800,500,.5),42.2,.12);add(whoosh(.9,500,1700,.6),7.7,.10)
# reverb
L=int(2.6*sr);ir=r.randn(L,2)*np.exp(-np.arange(L)/sr*2.4)[:,None];ir=np.stack([lp(ir[:,c],4500) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve((mus+fx*.6)[:,c],ir[:,c])[:n] for c in (0,1)],1);mix=mus*.8+fx+wet*.45
# narration
AT=[.3,5.5,8.3,13.3,19.9,21.3,26.8,32.0,36.7,42.8,45.6];FNM=['n%d'%i for i in range(11)];v=np.zeros(n)
for i,a in enumerate(AT):
    s,q=sf.read(FNM[i]+'.wav');s=s/np.sqrt(np.mean(s[np.abs(s)>.02]**2))*.125;k=int(a*sr);e=min(n,k+len(s));v[k:e]+=s[:e-k];print(a,round(a+len(s)/sr,2))
v=lp(v,80,2,'high');env=np.sqrt(np.maximum(lp(v**2,3,1),0));duck=1-.55*np.clip(env/.06,0,1)
rv=np.stack([fftconvolve(v,ir[:,c])[:n] for c in (0,1)],1)
mix=mix/np.sqrt(np.mean(mix**2))*.085;out=mix*duck[:,None]+v[:,None]*1.0+rv*.05
out*=np.clip(t/.05,0,1)[:,None]*np.clip((DUR-t)/.8,0,1)[:,None];out=np.tanh(out*1.25)/1.25;out*=min(1.6,.93/np.abs(out).max());sf.write('mix.wav',out,sr);print('peak',np.abs(out).max(),'rms',20*np.log10(np.sqrt(np.mean(out**2))))
