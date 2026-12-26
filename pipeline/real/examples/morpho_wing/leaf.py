# blurred jungle backdrop (sky-lit big leaf + dark foliage bokeh), 0.2 mm/px, linear
import numpy as np,cv2
f4=np.float32;W,H=1600,2200;r=np.random.RandomState(5);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
y,x=np.mgrid[0:H,0:W].astype(f4);x=(x-W/2)*.2;y=(y-H/2)*.2
def fbm(sc,o=4,seed=0):
    q=np.random.RandomState(seed);z=0
    for k in range(o):z=z+cv2.resize(q.normal(0,1,(int(H*.2/sc*2**k)+4,int(W*.2/sc*2**k)+4)).astype(f4),(W,H),interpolation=cv2.INTER_CUBIC)*.55**k
    return z/z.std()
bg=np.zeros((H,W,3),f4)+np.array([.010,.026,.010],f4);bg*=(1+.5*fbm(60,3,1))[...,None].clip(.2,3)
for _ in range(260): # soft foliage blobs
    c=(r.randint(W),r.randint(H));a=np.zeros((H//4,W//4),f4);cv2.ellipse(a,(c[0]//4,c[1]//4),(r.randint(12,70),r.randint(5,20)),r.randint(180),0,360,1.,-1,cv2.LINE_AA);a=cv2.resize(cv2.GaussianBlur(a,(0,0),3),(W,H))[...,None];g=r.rand()**2;bg=bg*(1-.7*a)+a*.7*np.array([.02+.10*g,.05+.22*g,.012+.03*g],f4)
for _ in range(150):
    c=(r.randint(W),r.randint(H));R=r.randint(12,46);a=np.zeros((H,W),f4);cv2.circle(a,c,R,.75,-1,cv2.LINE_AA);cv2.circle(a,c,R,1.,3,cv2.LINE_AA);g=r.uniform(.05,.55);a=cv2.GaussianBlur(a[max(0,c[1]-R-9):c[1]+R+9,max(0,c[0]-R-9):c[0]+R+9],(0,0),2)[...,None];bg[max(0,c[1]-R-9):c[1]+R+9,max(0,c[0]-R-9):c[0]+R+9]+=a*g*np.array([.55,1.,.28],f4)
def leaf(im,cx,cy,an,L,Wd,seed,br):
    c,s=np.cos(an),np.sin(an);u=(x-cx)*c+(y-cy)*s;v=-(x-cx)*s+(y-cy)*c;t=(u/L+1)/2;w=Wd*np.sin(np.pi*np.clip(t,0,1)**.82)**.75;m=ss(1.2,-1.2,np.abs(v)-w)*(t>0)*(t<1)
    n=fbm(9,5,seed);ph=(u-np.abs(v)*.75)/13.;f=ph-np.floor(ph);sv=np.exp(-((f-.5)/.045)**2)*ss(0,3,np.abs(v));mid=np.exp(-(v/1.6)**2);lob=np.sin(np.pi*np.clip((f-.5)%1.,0,1))
    fine=np.abs(fbm(2.2,3,seed+1));col=np.array([.050,.175,.022],f4)*(1+.18*n[...,None])*(.62+.55*lob[...,None])*(1-.12*fine[...,None]);col=col+np.array([.11,.20,.05],f4)*(.55*sv+.95*mid)[...,None]
    sh=.75+.5*ss(-Wd,Wd,-v)+.35*np.exp(-((v+.35*Wd)/(.22*Wd))**2);col=col*sh[...,None]*br+np.array([.22,.30,.32],f4)*(np.exp(-((v+.30*Wd)/(.16*Wd))**2)*lob**2*.38*br)[...,None]
    sd=cv2.GaussianBlur(np.roll(m,(26,18),(0,1)).astype(f4),(0,0),22)[...,None];im=im*(1-.75*sd);return im*(1-m[...,None])+col*m[...,None]
im=leaf(bg,115,-95,2.3,150,42,8,.55);im=leaf(im,-120,70,.35,140,46,12,.6);im=leaf(im,10,10,1.12,215,78,3,1.)
dr=np.zeros((H,W),f4)
for _ in range(70):
    a,b=int(r.normal(W/2,260)),int(r.normal(H/2,450));R=int(r.uniform(4,15));
    if not(20<a<W-20 and 20<b<H-20):continue
    yy,xx=np.mgrid[-R:R+1,-R:R+1]/R;q=np.sqrt(xx**2+yy**2);m=(q<1)[...,None];p=im[b-R:b+R+1,a-R:a+R+1];k=(.55+.9*np.clip(xx*.6+yy*.8,-1,1)*q)[...,None];hl=np.exp(-(((xx+.35)**2+(yy+.4)**2)/.03))[...,None]*3.2;p[:]=np.where(m,p*k*1.3+hl,p)
im=cv2.GaussianBlur(np.clip(im,0,4),(0,0),1.5);im.astype(f4).tofile('tx/leaf.bin');cv2.imwrite('p.jpg',np.clip(im[::3,::3,::-1]*1.6,0,1)**.4545*255)
