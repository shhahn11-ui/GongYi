import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
sr=44100;DUR=53.2;n=int(sr*DUR);t=np.arange(n)/sr;r=np.random.RandomState(128)
hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2,b='low'):return sosfilt(butter(o,f,b,fs=sr,output='sos'),x)
mus=np.zeros((n,2))
# pads: slow chords
CH=[(0,[40,52,56,59,64,68]),(3.9,[45,52,57,61,64]),(7.7,[40,52,56,59,64,71]),(10.2,[37,49,56,61,64]),(14.4,[45,52,57,61,64]),(18.3,[40,52,56,59,64,68]),(20.8,[42,49,57,61,64]),(22.6,[37,49,56,61,64]),(26.5,[45,52,57,61,64]),(30.8,[42,54,57,61,66]),(35.3,[45,52,57,61,66]),(37.4,[47,54,59,63,66]),(42.8,[40,52,56,59,64,68]),(45.5,[45,52,57,61,64]),(49.0,[47,54,59,63,66]),(50.5,[40,52,56,59,64,68,76])]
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
SC_=[71,73,76,78,80,83,85,88];
x=1.;j=0
while x<51:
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
rl=np.interp(t,[0,.2,9.9,10.2,12.1,12.5,19.2,19.4,22.4,22.7,23.9,24.2,26.0,26.3,40.1,40.6,43.1,43.4,48.9,49.1,52.4,53.1],[0,1,1,0,0,1,1,1,1,0,0,.8,.8,0,0,1,1,0,0,1,1,0])
fx+=(g_*.006*rl*(.75+.25*np.sin(t*7)))[:,None]
def chime(at,g=.07):
    for i,m_ in enumerate([76,80,83,88]):add(bell(m_,3.),at+i*.05,g,.3+.13*i)
add(tick(hz(83),.8),2.05,.07);add(whoosh(.7,500,1300,.7),1.5,.06)
for i,at in enumerate((5.65,6.25,6.7)):add(tick(hz([76,80,88][i]),.8),at,.09,.35+.15*i);add(knock(300+80*i),at+.02,.06)
add(whoosh(.8,500,1400,.7),7.2,.07);chime(7.75);add(boom(),7.75,.35)
add(tick(hz(80),.7),10.6,.05);add(tick(hz(85),.7),11.2,.05);add(whoosh(2.8,300,1500,.9),15.4,.07);chime(18.3);add(boom(),18.3,.45)
add(tick(hz(70),.9),20.85,.07);add(tick(hz(67),1.),21.05,.07)
add(pluck(61,.8),22.95,.08)
for at,m_ in ((26.7,78),(27.7,80),(29.1,85),(31.2,76),(34.9,80),(35.7,85),(37.6,78),(38.7,85)):add(tick(hz(m_),.8),at,.055)
add(whoosh(2.4,300,1200,.7),40.2,.07);chime(42.8);add(boom(),42.8,.45)
x=43.7
while x<48.9:add(knock(900+250*(int(x*8)%2),.06),x,.022,.45);x+=.0805 # 톱니
add(whoosh(.8,400,1100,.6),46.3,.06)
for i in range(8):add(pluck([64,68,71,73,76,80,83,85][i],.7),49.1+.16*i,.05,.25+.07*i)
chime(50.5);add(boom(),50.5,.4)
# reverb
L=int(2.6*sr);ir=r.randn(L,2)*np.exp(-np.arange(L)/sr*2.4)[:,None];ir=np.stack([lp(ir[:,c],4500) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve((mus+fx*.6)[:,c],ir[:,c])[:n] for c in (0,1)],1);mix=mus*.8+fx+wet*.45
# narration
AT=[.3,4.1,10.4,14.4,19.6,22.9,24.1,30.9,37.5,43.8,49.2];FNM=['n%d'%i for i in range(11)];v=np.zeros(n)
for i,a in enumerate(AT):
    s,q=sf.read(FNM[i]+'.wav');s=s/np.sqrt(np.mean(s[np.abs(s)>.02]**2))*.125;k=int(a*sr);e=min(n,k+len(s));v[k:e]+=s[:e-k];print(a,round(a+len(s)/sr,2))
v=lp(v,80,2,'high');env=np.sqrt(np.maximum(lp(v**2,3,1),0));duck=1-.55*np.clip(env/.06,0,1)
rv=np.stack([fftconvolve(v,ir[:,c])[:n] for c in (0,1)],1)
mix=mix/np.sqrt(np.mean(mix**2))*.085;out=mix*duck[:,None]+v[:,None]*1.0+rv*.05
out*=np.clip(t/.05,0,1)[:,None]*np.clip((DUR-t)/.8,0,1)[:,None];out=np.tanh(out*1.25)/1.25;out*=min(1.6,.93/np.abs(out).max());sf.write('mix.wav',out,sr);print('peak',np.abs(out).max(),'rms',20*np.log10(np.sqrt(np.mean(out**2))))
