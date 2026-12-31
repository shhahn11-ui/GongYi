import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
sr=44100;DUR=43.2;n=int(sr*DUR);t=np.arange(n)/sr;r=np.random.RandomState(11)
hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2,b='low'):return sosfilt(butter(o,f,b,fs=sr,output='sos'),x)
AT=[.3,5.1,8.4,10.5,13.8,16.8,20.9,26.0,29.1,32.9,36.45,40.3]
def pl(m,L,k):
    tt=np.arange(int(L*sr))/sr;f=hz(m);return sum(a*np.sin(2*np.pi*f*q*tt+.3*q)*np.exp(-tt*d) for q,a,d in k)*np.clip(tt/.004,0,1)
EP=((1,1,1.6),(2,.35,2.6),(3,.10,4),(4,.12,7),(7,.05,16));BA=((1,1,1.3),(2,.3,2.2),(3,.08,4))
def put(b,s,at,g,pan=.5):
    k=int(at*sr);e=min(len(b),k+len(s))
    if e>k>=0:b[k:e,0]+=s[:e-k]*g*(1-pan)*2;b[k:e,1]+=s[:e-k]*g*pan*2
pad=np.zeros((n,2));CH=[(0,[48,55,60,64,71]),(4.4,[41,53,57,60,67]),(7.4,[45,57,60,64,71]),(10.4,[43,55,59,62,69]),(13.7,[38,50,57,60,65]),(16.6,[45,52,57,60,64]),(20.8,[41,53,57,64,67]),(23.2,[43,55,59,62,69]),(25.9,[45,57,60,64,71]),(29.0,[41,53,57,60,67]),(31.35,[48,55,60,64,72]),(34.0,[43,55,62,67,71]),(36.4,[45,57,64,69,72]),(38.2,[41,53,60,65,69]),(40.2,[48,55,60,64,67,72])];EN=DUR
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
    if not 30.4<x<31.4:put(pad,pl([76,79,81,84,86,88,91][r.randint(7)],3.2,BE),x,(.042 if x>31.4 else .027)*r.uniform(.5,1),r.uniform(.25,.75))
    x+=r.choice([.36,.72,.72] if x>31.4 else [.72,1.44,1.44,2.16])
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
for at,L,a_,b_,g in ((3.9,2.0,250,2200,.36),(8.0,2.4,500,250,.16),(9.6,1.7,300,1500,.20),(13.6,1.9,1200,180,.32),(21.0,2.6,400,1700,.16),(25.0,1.6,300,2400,.30),(31.4,2.4,2600,500,.30),(33.0,2.6,300,1300,.26),(35.9,2.0,1600,300,.32)):put(fx,whoosh(L,a_,b_),at,g)
# sea wash at both ends
def sea(sd):
    q=np.random.RandomState(sd);z=lp(q.randn(n),900)*1.6+lp(q.randn(n),3500)*.25;return z*(.55+.45*np.sin(2*np.pi*t/5.6+sd))**1.3
g_=np.interp(t,[0,.2,4.0,5.1,36.6,38.2,DUR],[.8,1,1,0,0,1,1]);fx[:,0]+=sea(1)*g_*.055;fx[:,1]+=sea(2)*g_*.055
def gull(L=.42,f=1500):
    m=int(L*sr);u=np.arange(m)/m;fr=f*(1+.35*np.sin(np.pi*u**.6))*(1-.18*u);p=2*np.pi*np.cumsum(fr)/sr;return (np.sin(p)+.45*np.sin(2*p)+.2*np.sin(3*p))*np.sin(np.pi*u)**.7
for at,f,g,pn in ((.55,1450,.020,.25),(1.0,1380,.015,.25),(3.0,1600,.012,.75),(38.6,1450,.018,.3),(39.05,1390,.014,.3),(42.2,1550,.011,.7)):put(fx,gull(.4,f),at,g,pn)
# the sun: deep boil
bo=lp(r.randn(n),130)*(1+.8*lp(r.randn(n),3)*12)*np.interp(t,[5.5,8.5,13.5,15.5,16.6,31.2,33.2,35.6],[0,.6,1.1,1.2,.45,.35,.9,0]);fx+=(bo*.16)[:,None];put(fx,crackle(4.6,60),10.2,.06,.4)
put(fx,boom(44),14.3,.30);put(fx,boom(40),25.9,.24)
# photon bounces
import drv
ti=np.arange(15.6,21.4,.002);hi=np.array([drv.HDk(x) for x in ti]);SC=[69,72,76,79,81,84,76,88,81,79,84,72]
for k,i in enumerate(np.where(np.diff(np.floor(hi))>0)[0]):
    at=ti[i];q_=int(.12*sr);tk=np.arange(q_)/sr;put(fx,pl(SC[k%12]+12,1.4,BE),at,.050,.3+.4*(k%2));put(fx,lp(r.randn(q_),4000,1,'high')*np.exp(-tk*70),at,.05)
q=int(2.6*sr);u=np.arange(q)/q
for k in range(70):put(fx,pl(SC[r.randint(12)]+12,.7,BE),21.2+2.6*(k/70)**.8,.012,r.rand())
put(fx,pl(88,1.6,BE),23.45,.05,.3)
# core: two small hits, then fusion
for at,g in ((29.75,.20),(30.05,.22)):put(fx,boom(70,1.1),at,g);put(fx,pl(84,2.,BE),at,.07)
z=bang(1.3)[::-1];put(fx,z*np.linspace(0,1,len(z))**2,30.08,.30)
put(fx,bang(3.6,48),31.35,.80)
for k,m_ in enumerate((72,76,79,84,88)):put(fx,pl(m_,3.5,BE),31.4+k*.09,.085,.3+.1*k)
for k,m_ in enumerate((72,79,84,88,91)):put(fx,pl(m_,3.,BE),40.25+k*.14,.075,.3+.1*k)
L=int(2.4*sr);ir=r.randn(L,2)*np.exp(-np.arange(L)/sr*2.6)[:,None];ir=np.stack([lp(ir[:,c],4500) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
mus=pad*.8;wet=np.stack([fftconvolve((pad+0+fx*.6)[:,c],ir[:,c])[:n] for c in (0,1)],1);mix=mus*.8+fx+wet*.45
v=np.zeros(n)
for i,a in enumerate(AT):
    s,q=sf.read(f'n{i}.wav');s=s/np.sqrt(np.mean(s[np.abs(s)>.02]**2))*.125;k=int(a*sr);e=min(n,k+len(s));v[k:e]+=s[:e-k];print(a,round(a+len(s)/sr,2))
v=lp(v,80,2,'high');env=np.sqrt(np.maximum(lp(v**2,3,1),0));duck=1-.55*np.clip(env/.06,0,1);rv=np.stack([fftconvolve(v,ir[:,c])[:n] for c in (0,1)],1)
for a,b in ((0,5),(8,30),(31.4,35),(37,43)):print(a,b,'mus rms',np.sqrt(np.mean(mix[int(a*sr):int(b*sr)]**2)).round(3))
mix=mix/np.sqrt(np.mean(mix**2))*.085;out=mix*duck[:,None]+v[:,None]+rv*.05
out*=np.clip(t/.03,0,1)[:,None]*np.clip((DUR-t)/.6,0,1)[:,None];out=np.tanh(out*1.25)/1.25;out*=min(1.6,.93/np.abs(out).max());sf.write('mix.wav',out,sr);print('peak',np.abs(out).max(),'rms',20*np.log10(np.sqrt(np.mean(out**2))))
