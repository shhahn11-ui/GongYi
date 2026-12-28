import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
sr=44100;DUR=44.;n=int(sr*DUR);t=np.arange(n)/sr;r=np.random.RandomState(12)
hz=lambda m:440*2**((m-69)/12)
def lp(x,f,o=2,b='low'):return sosfilt(butter(o,f,b,fs=sr,output='sos'),x)
AT=[.3,3.2,5.6,10.6,14.5,21.0,24.3,27.9,34.4,37.7]
mus=np.zeros((n,2))
def add(b,s,at,g=1.,pan=.5):
    k=int(at*sr);a=max(0,-k);k=max(k,0);e=min(n,k+len(s)-a)
    if e>k:s=s[a:a+e-k];b[k:e,0]+=s*g*(1-pan)*2;b[k:e,1]+=s*g*pan*2
CH=[(0,[50,57,62,66,69]),(3.3,[47,54,62,66,71]),(6.6,[43,55,59,62,69]),(8.7,[45,57,61,64,71]),(10.6,[40,52,59,62,67]),(14.2,[43,50,59,62,66]),(17.5,[47,54,59,62,69]),(20.8,[45,52,57,61,64]),(24.2,[43,55,59,62,66]),(27.8,[50,57,62,64,69]),(31.2,[45,57,61,64,69]),(33.9,[43,55,59,62,71]),(37.6,[47,54,62,66,69]),(39.8,[43,55,59,64,66]),(41.9,[50,57,62,66,69])]
for i,(a,c) in enumerate(CH):
    b=(CH[i+1][0] if i+1<len(CH) else DUR)+1.5;k0,k1=int(a*sr),min(n,int(b*sr));tt=np.arange(k1-k0)/sr;L=(k1-k0)/sr;env=np.clip(tt/1.4,0,1)**1.3*np.clip((L-tt)/1.5,0,1)
    if i==0:env=np.clip(tt/.25,0,1)*np.clip((L-tt)/1.5,0,1)
    for m in c:
        for ch in (0,1):
            s=0
            for d in (-.06,.0,.07):
                fq=hz(m+d*(1 if ch else -1));p=r.rand()*6.28
                for h in range(1,7):
                    if fq*h<3300:s=s+np.sin(2*np.pi*fq*h*tt+p*h)/h**1.9
            mus[k0:k1,ch]+=s*env*(1+.12*np.sin(2*np.pi*.16*tt+m))*(.050 if m>48 else .075)
def pluck(m,L=2.4):
    tt=np.arange(int(L*sr))/sr;f=hz(m);return sum(a*np.sin(2*np.pi*f*q*tt)*np.exp(-tt*d) for q,a,d in ((1,1,2.6),(2,.42,4),(3,.16,6),(4,.07,9)))*np.clip(tt/.004,0,1)
def bell(m,L=3.2):
    tt=np.arange(int(L*sr))/sr;f=hz(m);return sum(a*np.sin(2*np.pi*f*q*tt)*np.exp(-tt*d) for q,a,d in ((1,1,1.7),(2.0,.5,2.6),(3.01,.25,4),(5.4,.1,7)))
# harp figure on the chord; stops while time stands still, returns with the bow
bt=.4125;x=0.;i=0
while x<43.2:
    c=[ch for a,ch in CH if a<=x+.02][-1];P=[c[1]+12,c[2]+12,c[3]+12,c[4]+12,c[3]+12,c[2]+24,c[4]+12,c[3]+12]
    g=float(np.interp(x,[0,3,6,9.6,10.6,14,24,28,31.5,34,40,43],[.7,.8,1.,.9,.12,.18,.3,.7,1.05,.85,.8,.5]))
    if r.rand()<.93:add(mus,pluck(P[i%8]),x+r.uniform(-.006,.006),.042*g*(1.15 if i%4==0 else .9),.3+.4*((i%8)/7))
    x+=bt;i+=1
fx=np.zeros((n,2))
def whoosh(L,f0,f1,pk=.6):
    m=int(L*sr);x=r.randn(m);u=np.arange(m)/m;o=np.zeros(m);B=2048;w=np.hanning(B)
    for i in range(0,m-B,B//2):
        q=f0*(f1/f0)**(i/m);X=np.fft.rfft(x[i:i+B]*w);fr=np.fft.rfftfreq(B,1/sr);o[i:i+B]+=np.fft.irfft(X*np.exp(-(np.log(np.maximum(fr,20)/q)/.45)**2))
    o*=np.where(u<pk,(u/pk)**2.2,((1-u)/(1-pk))**1.6);return o/np.abs(o).max()
def boom(f=48,L=2.2):
    tt=np.arange(int(L*sr))/sr;return np.sin(2*np.pi*(f*tt+22*(1-np.exp(-tt*9))/9))*np.exp(-tt*2.2)
# rain and wind; the rain stops dead when time is frozen
rain=np.interp(t,[0,3,6,9.8,10.55,10.75,33.0,34.6,42,44],[1,1,.6,.6,.7,0,0,.8,.9,.9])
for ch in (0,1):fx[:,ch]+=lp(lp(r.randn(n),1200,1,'high'),7000)*.018*rain
for q in np.where(r.rand(n)<26/sr)[0]:
    if rain[q]>.3:
        L_=int(.03*sr);tt=np.arange(L_)/sr;f=r.uniform(1100,3600);add(fx,np.sin(2*np.pi*f*tt*(1+4*tt))*np.exp(-tt*170),q/sr,.022*rain[q]*r.uniform(.2,1),r.rand())
fx+=(lp(r.randn(n),420)*np.interp(t,[0,3,4.8,7,10.5,11,14,33,35,44],[.4,.5,1.5,1.,.8,.25,.2,.2,.5,.4])*.10)[:,None]
for at,L_,a,b,g in ((2.7,3.3,220,1500,.36),(10.3,.9,2600,200,.22),(11.6,2.9,300,2300,.24),(23.7,2.4,300,1500,.20),(26.8,1.8,1500,300,.16),(30.7,3.0,2400,260,.38),(34.0,2.,300,900,.12)):add(fx,whoosh(L_,a,b,.68),at,g)
for at,g in ((.03,.30),(6.4,.34),(10.7,.36),(14.3,.26),(27.0,.34),(33.6,.34),(41.9,.28)):add(fx,boom(),at,g)
# light: enters, hits the back, leaves in colours
tt=np.arange(int(7*sr))/sr;sh=sum(np.sin(2*np.pi*hz(m)*tt+k)*(1+.3*np.sin(2*np.pi*(3+k)*tt)) for k,m in enumerate((86,90,93,98)))*np.clip(tt/.6,0,1)*np.clip((7-tt)/2,0,1);add(fx,sh,15.0,.006)
for at,m in ((15.9,86),(17.2,90),(18.9,93)):add(fx,bell(m),at,.05,.6);add(fx,bell(m+7),at+.02,.025,.4)
SCL=[74,76,78,81,83,86,88,90,93]
for k in range(9):add(fx,bell(SCL[k],2.2),19.0+.085*k,.030,.25+.06*k)
for k,m in enumerate((74,81,86)):add(fx,bell(m),27.05+.05*k,.05,.5)
for k in range(22):add(fx,bell(SCL[r.randint(9)]+12,1.4),28.4+.13*k,.012+.0006*k,r.rand())
for k,m in enumerate((74,78,81,86,90)):add(fx,bell(m,3.5),32.6+.09*k,.040,.3+.1*k)
for k,m in enumerate((86,81,78,74)):add(fx,bell(m,3.),41.6+.16*k,.03,.35+.1*k)
L=int(2.6*sr);ir=r.randn(L,2)*np.exp(-np.arange(L)/sr*2.4)[:,None];ir=np.stack([lp(ir[:,c],4500) for c in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve((mus+fx*.5)[:,c],ir[:,c])[:n] for c in (0,1)],1);mix=mus*.8+fx+wet*.45
v=np.zeros(n)
for i,a in enumerate(AT):
    s,q=sf.read(f'n{i}.wav');s=s/np.sqrt(np.mean(s[np.abs(s)>.02]**2))*.125;k=int(a*sr);e=min(n,k+len(s));v[k:e]+=s[:e-k];print(a,round(a+len(s)/sr,2))
v=lp(v,80,2,'high');env=np.sqrt(np.maximum(lp(v**2,3,1),0));duck=1-.55*np.clip(env/.06,0,1);rv=np.stack([fftconvolve(v,ir[:,c])[:n] for c in (0,1)],1)
for a,b in ((0,3),(3,10),(11,24),(24,33),(34,44)):print(a,b,'mus rms',np.sqrt(np.mean(mix[int(a*sr):int(b*sr)]**2)).round(3))
mix=mix/np.sqrt(np.mean(mix**2))*.085;out=mix*duck[:,None]+v[:,None]+rv*.05
out*=np.clip(t/.03,0,1)[:,None]*np.clip((DUR-t)/.6,0,1)[:,None];out=np.tanh(out*1.25)/1.25;out*=min(1.6,.93/np.abs(out).max());sf.write('mix.wav',out,sr);print('peak',np.abs(out).max(),'rms',20*np.log10(np.sqrt(np.mean(out**2))))
