import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
sr=44100;DUR=48.6;n=int(sr*DUR);t=np.arange(n)/sr;r=np.random.RandomState(130)
hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2,b='low'):return sosfilt(butter(o,f,b,fs=sr,output='sos'),x)
mus=np.zeros((n,2))
# pads: slow chords
CH=[(0,[38,50,57,62,66,69]),(3.6,[43,50,57,59,62]),(7.5,[38,50,57,62,66]),(10.3,[45,52,57,61,64]),(12.5,[38,50,57,62,66,69,74]),(15.8,[47,54,57,62,66]),(20.9,[43,50,55,59,62]),(24.1,[45,52,57,61,64]),(26.3,[47,54,57,62,66]),(28.8,[43,50,55,59,66]),(31.2,[45,52,57,61,64]),(33.0,[38,50,57,62,66,69]),(34.1,[40,52,55,59,64]),(38.3,[38,50,57,62,66,69]),(40.1,[43,50,55,59,62]),(42.6,[45,52,57,61,64]),(44.6,[43,50,57,59,62]),(46.5,[38,50,57,62,66,69,74])]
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
SC_=[69,71,74,76,78,81,83,86];
x=1.;j=0
while x<46.5:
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
def snip():
    m=int(.16*sr);tt=np.arange(m)/sr;a=lp(r.randn(m),3200,2,'high')*np.exp(-((tt-.055)/.03)**2)*.7;b=sum(np.sin(2*np.pi*f*tt)*np.exp(-np.maximum(tt-.09,0)*90)*(tt>.09) for f in (3100,4700,6900))*.35;return a+b
def paper(L=.5):
    m=int(L*sr);tt=np.arange(m)/sr;return lp(lp(r.randn(m),6500),900,2,'high')*np.sin(np.pi*tt/L)**1.5*(.6+.4*np.abs(lp(r.randn(m),18))/ .02).clip(0,1.3)
def chime(at,g=.07):
    for i,m_ in enumerate([74,78,81,86]):add(bell(m_,3.),at+i*.05,g,.3+.13*i)
for x in np.arange(.2,3.3,1/2.1):add(snip(),x,.045,.6)
add(paper(.9),4.0,.05);add(paper(1.2),4.9,.05);add(tick(hz(78),.8),6.1,.06)
for x in np.arange(7.75,10.5,1/2.1):add(snip(),x,.055,.55)
add(tick(hz(66),.9),11.1,.06);add(whoosh(.9,350,1300,.8),11.85,.08);chime(12.58);add(boom(),12.58,.5);add(paper(.8),13.2,.03)
add(pluck(62,.8),16.1,.07);add(tick(hz(78),.8),17.4,.06,.3);add(tick(hz(81),.8),18.65,.06,.7)
add(paper(.8),20.95,.05);add(paper(1.),21.7,.05);add(tick(hz(78),.8),22.75,.07,.35);add(tick(hz(81),.8),24.3,.07,.65)
for i,x in enumerate(np.arange(26.45,30.4,.5)):add(pluck([62,66,69,74,71,74,78,81][i%8],.5),x,.035,.3+.05*i)
add(tick(hz(81),.8),28.4,.06);add(whoosh(1.,350,1300,.7),31.2,.07);chime(33.05);add(boom(),33.05,.45)
for x in (34.4,34.85,35.3):add(snip(),x,.05,.55)
add(whoosh(1.6,300,1300,.8),36.6,.07);chime(38.1);add(boom(),38.1,.4)
x=40.1
while x<44.4:add(knock(700+200*(int(x*8)%2),.06),x,.012,.45);x+=.125
add(tick(hz(78),.8),42.7,.06);add(whoosh(.9,350,1200,.7),45.3,.06);chime(46.65);add(boom(),46.65,.4)
# reverb
L=int(2.6*sr);ir=r.randn(L,2)*np.exp(-np.arange(L)/sr*2.4)[:,None];ir=np.stack([lp(ir[:,c],4500) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve((mus+fx*.6)[:,c],ir[:,c])[:n] for c in (0,1)],1);mix=mus*.8+fx+wet*.45
# narration
AT=[.3,3.7,7.7,11.2,16.0,20.9,26.4,31.2,34.2,40.2,44.7];FNM=['n%d'%i for i in range(11)];v=np.zeros(n)
for i,a in enumerate(AT):
    s,q=sf.read(FNM[i]+'.wav');s=s/np.sqrt(np.mean(s[np.abs(s)>.02]**2))*.125;k=int(a*sr);e=min(n,k+len(s));v[k:e]+=s[:e-k];print(a,round(a+len(s)/sr,2))
v=lp(v,80,2,'high');env=np.sqrt(np.maximum(lp(v**2,3,1),0));duck=1-.55*np.clip(env/.06,0,1)
rv=np.stack([fftconvolve(v,ir[:,c])[:n] for c in (0,1)],1)
mix=mix/np.sqrt(np.mean(mix**2))*.085;out=mix*duck[:,None]+v[:,None]*1.0+rv*.05
out*=np.clip(t/.05,0,1)[:,None]*np.clip((DUR-t)/.8,0,1)[:,None];out=np.tanh(out*1.25)/1.25;out*=min(1.6,.93/np.abs(out).max());sf.write('mix.wav',out,sr);print('peak',np.abs(out).max(),'rms',20*np.log10(np.sqrt(np.mean(out**2))))
