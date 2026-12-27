import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
sr=44100;DUR=44.2;n=int(sr*DUR);t=np.arange(n)/sr;r=np.random.RandomState(5)
hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2,b='low'):return sosfilt(butter(o,f,b,fs=sr,output='sos'),x)
AT=[.3,3.55,5.4,8.5,11.8,14.8,19.5,23.6,29.7,35.0,38.7]
def pl(m,L,k):
    tt=np.arange(int(L*sr))/sr;f=hz(m);return sum(a*np.sin(2*np.pi*f*q*tt+.3*q)*np.exp(-tt*d) for q,a,d in k)*np.clip(tt/.004,0,1)
EP=((1,1,1.6),(2,.35,2.6),(3,.10,4),(4,.12,7),(7,.05,16));BA=((1,1,1.3),(2,.3,2.2),(3,.08,4))
def put(b,s,at,g,pan=.5):
    k=int(at*sr);e=min(len(b),k+len(s))
    if e>k>=0:b[k:e,0]+=s[:e-k]*g*(1-pan)*2;b[k:e,1]+=s[:e-k]*g*pan*2
# ---- the song on the record: slow, warm electric piano (original, chord loop)
def song(L):
    N=int(L*sr);b=np.zeros((N,2));bt=.66;C=[(41,[57,60,64,67]),(43,[59,62,65,69]),(40,[55,59,62,67]),(45,[57,60,64,71])];M=[76,79,81,79,76,74,72,74,76,72,69,72,74,76,79,83]
    i=0;x=0.
    while x<L:
        ba,ch=C[i%4];put(b,pl(ba,2.6,BA),x,.20)
        for q in (0,1.5,2.5):
            for j,m in enumerate(ch):put(b,pl(m,2.2,EP),x+q*bt+.012*j,.045,.3+.13*j)
        for q in range(4):
            if r.rand()<.8:put(b,pl(M[(i*4+q)%16],2.,EP),x+q*bt+(.0 if q%2==0 else .04),.060,.6)
            put(b,lp(r.randn(int(.06*sr)),5000,2,'high')*np.exp(-np.arange(int(.06*sr))/sr*70),x+(q+.5)*bt,.018,.4)
            if q in (0,2):
                tt=np.arange(int(.25*sr))/sr;put(b,np.sin(2*np.pi*(52*tt+3*(1-np.exp(-tt*30))))*np.exp(-tt*14),x+q*bt,.14)
        x+=4*bt;i+=1
    return b
sg=song(20)
def play(rate):
    pos=np.cumsum(rate)/sr;i=pos*sr;k=np.clip(i.astype(int),0,len(sg)-2);f=(i-k)[:,None];return sg[k]*(1-f)+sg[k+1]*f
u=np.clip((t-4.3)/3.6,0,1);rate1=np.where(t<4.3,1.,(1-u)**1.7);s1=play(rate1)*np.interp(t,[0,.05,6.5,7.9],[.0,1,.75,0])[:,None]
u2=np.clip((t-34.7)/2.7,0,1);rate2=np.where(t<34.7,0,u2**1.7);s2=play(rate2)*np.interp(t,[34.8,36.2,37.6,44.2],[0,.6,1,1])[:,None]
rec=s1+s2
crk=np.zeros(n)
for q in np.where(r.rand(n)<9/sr)[0]:
    L=r.randint(20,120);e=min(n,q+L);crk[q:e]+=(r.randn(L)*np.exp(-np.arange(L)/(L*.25)))[:e-q]*r.uniform(.2,1.)**2
rec+=(lp(crk,900,1,'high')*.055*np.interp(t,[0,5,7.5,35.5,37.5,44.2],[1,1,0,0,1,1]))[:,None]
# ---- slow-time pad
pad=np.zeros((n,2));CH=[(6.6,[41,53,57,60,64]),(11.6,[38,50,57,60,65]),(14.6,[45,52,57,60,67]),(19.3,[41,48,57,64,67]),(23.4,[43,50,55,59,64]),(26.2,[40,52,55,59,66]),(29.5,[41,53,57,60,64]),(32.6,[43,50,59,62,67]),(35.4,[43,55,59,62,67])];EN=37.0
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
BE=((1,1,1.7),(2,.5,2.6),(3.01,.25,4),(5.4,.1,7));x=8.
while x<35:put(pad,pl([76,79,81,84,86,88,91][r.randint(7)],3.2,BE),x,.027*r.uniform(.5,1),r.uniform(.25,.75));x+=r.choice([.72,1.44,1.44,2.16])
fx=np.zeros((n,2))
def whoosh(L,f0,f1,pk=.7):
    m=int(L*sr);x=r.randn(m);u=np.arange(m)/m;o=np.zeros(m);B=2048;w=np.hanning(B)
    for i in range(0,m-B,B//2):
        q=f0*(f1/f0)**(i/m);X=np.fft.rfft(x[i:i+B]*w);fr=np.fft.rfftfreq(B,1/sr);o[i:i+B]+=np.fft.irfft(X*np.exp(-(np.log(np.maximum(fr,20)/q)/.45)**2))
    o*=np.where(u<pk,(u/pk)**2.2,((1-u)/(1-pk))**1.6);return o/np.abs(o).max()
def boom(f=46,L=2.2):
    tt=np.arange(int(L*sr))/sr;return np.sin(2*np.pi*(f*tt+22*(1-np.exp(-tt*9))/9))*np.exp(-tt*2.2)
for at,L,a,b,g in ((3.4,3.4,250,1700,.30),(6.2,2.6,1800,260,.20),(12.6,2.6,300,2000,.24),(18.4,1.8,300,1300,.13),(22.2,1.6,1300,300,.16),(29.0,1.6,300,1200,.13),(34.0,3.6,260,2600,.40)):put(fx,whoosh(L,a,b),at,g)
for at,g in ((.05,.25),(7.9,.40),(15.2,.42),(23.7,.28),(26.2,.28),(29.8,.30),(37.4,.35)):put(fx,boom(),at,g)
# grit of the needle in the groove, low and slow
gr=lp(r.randn(n),240)*(1+.8*np.sin(2*np.pi*.9*t+2*np.sin(t*.7)))*np.interp(t,[7,9,15,30,31,34,35.4],[0,.3,.8,.8,1.2,1.2,0]);fx+=(gr*.10)[:,None]
# low tone / high tone when they are named; left ear, right ear
tt=np.arange(int(1.5*sr))/sr;put(fx,np.sin(2*np.pi*82*tt)*np.sin(np.pi*tt/1.5)**.8*(1+.2*np.sin(2*np.pi*3*tt)),19.7,.16)
for k,m in enumerate((93,96,100,96,100,103)):put(fx,pl(m,.7,BE),21.7+.11*k,.035,.35+.06*k)
for k,m in enumerate((72,76,79)):put(fx,pl(m,2.2,EP),24.0+.16*k,.075,.04)
for k,m in enumerate((74,79,83)):put(fx,pl(m,2.2,EP),26.5+.16*k,.075,.96)
L=int(2.4*sr);ir=r.randn(L,2)*np.exp(-np.arange(L)/sr*2.6)[:,None];ir=np.stack([lp(ir[:,c],4500) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
mus=rec*1.7+pad*.62;wet=np.stack([fftconvolve((pad+rec*.25+fx*.6)[:,c],ir[:,c])[:n] for c in (0,1)],1);mix=mus*.8+fx+wet*.45
v=np.zeros(n)
for i,a in enumerate(AT):
    s,q=sf.read(f'n{i}.wav');s=s/np.sqrt(np.mean(s[np.abs(s)>.02]**2))*.125;k=int(a*sr);e=min(n,k+len(s));v[k:e]+=s[:e-k];print(a,round(a+len(s)/sr,2))
v=lp(v,80,2,'high');env=np.sqrt(np.maximum(lp(v**2,3,1),0));duck=1-.55*np.clip(env/.06,0,1);rv=np.stack([fftconvolve(v,ir[:,c])[:n] for c in (0,1)],1)
for a,b in ((0,7),(8,34),(37,44)):print(a,b,'mus rms',np.sqrt(np.mean(mix[int(a*sr):int(b*sr)]**2)).round(3))
mix=mix/np.sqrt(np.mean(mix**2))*.085;out=mix*duck[:,None]+v[:,None]+rv*.05
out*=np.clip(t/.03,0,1)[:,None]*np.clip((DUR-t)/.6,0,1)[:,None];out=np.tanh(out*1.25)/1.25;out*=min(1.6,.93/np.abs(out).max());sf.write('mix.wav',out,sr);print('peak',np.abs(out).max(),'rms',20*np.log10(np.sqrt(np.mean(out**2))))
