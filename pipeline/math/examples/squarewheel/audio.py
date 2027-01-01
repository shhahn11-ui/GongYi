import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
sr=44100;DUR=46.5;n=int(sr*DUR);t=np.arange(n)/sr;r=np.random.RandomState(101)
hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2,b='low'):return sosfilt(butter(o,f,b,fs=sr,output='sos'),x)
mus=np.zeros((n,2))
# pads: slow chords
CH=[(0,[41,53,57,60,64,67]),(4.7,[38,50,57,60,65]),(7.9,[46,53,58,62,65]),(10.7,[41,53,57,60,64,67]),(13.0,[43,55,58,62,65]),(15.4,[36,48,55,60,64]),(17.9,[38,50,57,60,65]),(20.0,[46,53,58,62,65]),(22.6,[43,55,58,62,65]),(25.0,[36,48,55,58,64]),(27.3,[38,50,57,60,65]),(30.0,[46,53,58,62,65]),(32.2,[41,53,57,60,64,67]),(35.4,[46,53,58,62,67]),(38.0,[43,55,58,62,65]),(39.8,[36,48,55,60,65]),(41.5,[46,53,57,60,65]),(43.3,[41,53,57,60,64,67,72])]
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
SC_=[69,72,74,76,79,81,84,86];
x=1.;j=0
while x<44.6:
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
xm=np.arcsinh(1.)
def soft(f=300):return knock(f,.18)*np.hanning(int(.18*sr)*2)[int(.18*sr):]
# 언덕 길: 골마다 작은 또각, 평평한 길: 면이 떨어질 때마다 쿵
k=0
while True: # 1.75t+.5 = (2k+1)xm
    x=((2*k+1)*xm-.5)/1.75;k+=1
    if x>4.6:break
    if x>.1:add(soft(620),x,.05,.35+.1*(k%3))
for k in range(5):
    x=4.75+(2*k+1-.1)/(1.75*1.15)
    if x<7.95:add(knock(95,.5),x,.42);add(knock(240,.3),x+.01,.14,.6);add(tick(1900,.2),x+.03,.03,.4)
add(whoosh(.5,500,1400,.5),5.9,.05);add(lp(r.randn(int(.25*sr)),3000)*np.exp(-np.arange(int(.25*sr))/sr*22),7.18,.16,.6) # 달걀 퍽
k=0
while True:
    x=7.9+((2*k+1)*xm-.3)/(1.75*1.15);k+=1
    if x>12.9:break
    add(soft(620),x,.045,.35+.1*(k%3))
add(whoosh(.8,350,1300,.8),9.85,.06);chime(10.75)
for i in range(3):add(soft(480),13.35+.9+1.8*i,.06)
add(tick(hz(77),.8),13.4,.06,.35);add(tick(hz(81),.8),15.45,.07,.65)
add(tick(hz(84),.9),18.0,.05)
for i in range(7):add(tick(2600+300*(i%3),.15),18.3+i*.23,.012,.3+.07*i)
add(whoosh(1.3,350,1400,.7),19.85,.08);chime(21.25);add(boom(),21.25,.35)
for i in range(9):add(pluck([65,67,69,72,74,76,77,79,81][i],.5),23.5+i*.24,.035,.3+.05*i)
add(tick(hz(84),.8),25.35,.07)
for i in range(9):add(pluck([65,67,69,72,74,76,77,79,81][i],.5),27.75+i*.24,.035,.7-.05*i)
add(tick(hz(84),.8),30.5,.07);add(whoosh(.8,350,1300,.8),31.4,.06);chime(32.1);add(boom(),32.1,.45)
for j,(n_,a) in enumerate(((4,.95),(5,1.08),(6,1.12))):
    m=np.arcsinh(np.tan(np.pi/n_))*a;k=0
    while True:
        x=33.35+((2*k+1)*m-.2-j*.3)/1.5;k+=1
        if x>37.9:break
        if x>33.4:add(soft((420,560,700)[j]),x,.035,.3+.2*j)
chime(35.55,.05)
add(knock(130,.5),39.75,.5);add(knock(300,.3),39.76,.2);add(knock(130,.4),40.17,.2);add(boom(70,.8),39.75,.3)
k=0
while True:
    x=41.45+((2*k+1)*xm-.9)/1.75;k+=1
    if x>45.6:break
    add(soft(620),x,.045,.35+.1*(k%3))
add(whoosh(.9,350,1200,.7),42.5,.05);chime(43.4);add(boom(),43.4,.4)
# reverb
L=int(2.6*sr);ir=r.randn(L,2)*np.exp(-np.arange(L)/sr*2.4)[:,None];ir=np.stack([lp(ir[:,c],4500) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve((mus+fx*.6)[:,c],ir[:,c])[:n] for c in (0,1)],1);mix=mus*.8+fx+wet*.45
# narration
AT=[.3,4.95,8.1,13.2,18.1,22.8,27.4,33.6,38.2,41.7];FNM=['n%d'%i for i in range(10)];v=np.zeros(n)
for i,a in enumerate(AT):
    s,q=sf.read(FNM[i]+'.wav');s=s/np.sqrt(np.mean(s[np.abs(s)>.02]**2))*.125;k=int(a*sr);e=min(n,k+len(s));v[k:e]+=s[:e-k];print(a,round(a+len(s)/sr,2))
v=lp(v,80,2,'high');env=np.sqrt(np.maximum(lp(v**2,3,1),0));duck=1-.55*np.clip(env/.06,0,1)
rv=np.stack([fftconvolve(v,ir[:,c])[:n] for c in (0,1)],1)
mix=mix/np.sqrt(np.mean(mix**2))*.085;out=mix*duck[:,None]+v[:,None]*1.0+rv*.05
out*=np.clip(t/.05,0,1)[:,None]*np.clip((DUR-t)/.8,0,1)[:,None];out=np.tanh(out*1.25)/1.25;out*=min(1.6,.93/np.abs(out).max());sf.write('mix.wav',out,sr);print('peak',np.abs(out).max(),'rms',20*np.log10(np.sqrt(np.mean(out**2))))
