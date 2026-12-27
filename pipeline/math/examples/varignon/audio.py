import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
sr=44100;DUR=51.5;n=int(sr*DUR);t=np.arange(n)/sr;r=np.random.RandomState(91)
hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2,b='low'):return sosfilt(butter(o,f,b,fs=sr,output='sos'),x)
mus=np.zeros((n,2))
# pads: slow chords
CH=[(0,[38,50,57,62,66,69]),(5.3,[43,50,59,62,66]),(9.8,[35,47,54,62,66]),(15.4,[40,52,59,62,67]),(19.4,[43,50,59,62,66]),(25.4,[35,47,54,59,62,66]),(29.2,[43,50,59,62,67]),(31.8,[45,52,57,61,64]),(34.2,[38,50,57,62,66,69]),(36.9,[43,50,59,62,66]),(41.2,[35,47,54,59,62,66]),(44.9,[45,52,57,61,64]),(46.7,[38,50,57,62,66,69,74])]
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
SC_=[71,74,76,78,81,83,86,88];
x=1.;j=0
while x<49.8:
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
for at in (.3,1.3,2.3,3.3,10.0,11.1):add(whoosh(.9,350,900,.5),at,.05,.35+.3*r.rand())
for i in range(4):
    add(tick(hz([78,81,83,86][i]),.7),6.13+.26*i,.07,.35+.1*i);add(pluck([62,66,69,74][i]),7.5+.36*i,.07,.35+.1*i)
def chime(at,g=.07):
    for i,m_ in enumerate([74,78,81,86]):add(bell(m_,3.),at+i*.05,g,.3+.13*i)
chime(8.95);add(boom(),8.95,.35)
for at in (13.1,14.2):add(tick(hz(83),.9),at,.06)
add(pluck(57,.8),17.2,.09);add(tick(hz(78),.8),18.2,.06);add(tick(hz(74),.8),18.5,.06)
add(whoosh(1.9,400,1500,.8),21.3,.10);add(tick(hz(86),1.),23.15,.09);add(whoosh(1.1,1300,500,.4),25.5,.06)
add(tick(hz(81),.9),26.4,.05);add(tick(hz(86),.9),27.8,.06);add(whoosh(1.1,450,1500,.8),29.7,.09);add(tick(hz(86),1.),30.72,.08);add(tick(hz(81),.9),32.2,.05)
chime(34.2,.05);chime(35.85);add(boom(),35.85,.45)
add(whoosh(2.2,250,1100,.75),37.4,.12);add(bell(86,2.5),39.3,.06)
for i in range(4):add(tick(hz([78,81,83,86][i]),.8),43.12+.16*i,.06,.35+.1*i);add(pluck([62,66,69,74][i]),43.85+.32*i,.05,.35+.1*i)
g_=lp(lp(r.randn(n),1800),350,2,'high');g_/=g_.std();fx+=(g_*.004*np.interp(t,[41.1,41.8,46.2,47],[0,1,1,0])*(.7+.3*np.sin(t*1.9)))[:,None]
chime(45.2);chime(48.3);add(boom(),48.3,.4)
# reverb
L=int(2.6*sr);ir=r.randn(L,2)*np.exp(-np.arange(L)/sr*2.4)[:,None];ir=np.stack([lp(ir[:,c],4500) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve((mus+fx*.6)[:,c],ir[:,c])[:n] for c in (0,1)],1);mix=mus*.8+fx+wet*.45
# narration
AT=[.3,5.5,10.,15.6,16.9,19.4,25.5,29.3,31.9,37.1,41.4,46.95];FNM=['n%d'%i for i in range(12)];v=np.zeros(n)
for i,a in enumerate(AT):
    s,q=sf.read(FNM[i]+'.wav');s=s/np.sqrt(np.mean(s[np.abs(s)>.02]**2))*.125;k=int(a*sr);e=min(n,k+len(s));v[k:e]+=s[:e-k];print(a,round(a+len(s)/sr,2))
v=lp(v,80,2,'high');env=np.sqrt(np.maximum(lp(v**2,3,1),0));duck=1-.55*np.clip(env/.06,0,1)
rv=np.stack([fftconvolve(v,ir[:,c])[:n] for c in (0,1)],1)
mix=mix/np.sqrt(np.mean(mix**2))*.085;out=mix*duck[:,None]+v[:,None]*1.0+rv*.05
out*=np.clip(t/.05,0,1)[:,None]*np.clip((DUR-t)/.8,0,1)[:,None];out=np.tanh(out*1.25)/1.25;out*=min(1.6,.93/np.abs(out).max());sf.write('mix.wav',out,sr);print('peak',np.abs(out).max(),'rms',20*np.log10(np.sqrt(np.mean(out**2))))
