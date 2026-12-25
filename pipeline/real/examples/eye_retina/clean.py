# clean plates (no text). python3 clean.py a b out.mp4 | still t,t,.. cols q
from cdrv import *
import subprocess
loadtex()
TA,TB=27.25,27.75;TR=37.9;TE=39.7
splat_=lambda im,x,y,r,c:None
def dots(im,zb,c_basis,P,R,A,col,f):
    h,w=zb.shape;fw,a,b,o=c_basis;q=P-o;z=q@fw;m=z>.05;q,z,R,A=q[m],z[m],R[m],A[m];x=w/2+q@a/z*f;y=h/2+q@b/z*f;r=np.clip(R/z*f,.7,16*w/1080)
    for X,Y,Z,r_,a_ in zip(x,y,z,r,A):
        k=int(r_*2.6)+1;i,j=int(X),int(Y)
        if i<k or j<k or i>=w-k or j>=h-k or zb[j,i]<Z:continue
        yy,xx=np.mgrid[j-k:j+k+1,i-k:i+k+1];g=np.exp(-((xx+.5-X)**2+(yy+.5-Y)**2)/(r_*r_))*a_;im[j-k:j+k+1,i-k:i+k+1]+=(g[...,None]*col).astype(f4)
rm=np.random.RandomState(4);MO=np.stack([rm.normal(0,3.2,260),rm.normal(0,4.2,260),rm.uniform(7.5,21,260)],1);MR=rm.uniform(.004,.013,260);MA=rm.uniform(.1,.5,260)
MC=np.stack([rm.uniform(-13,3,420),rm.uniform(-26,2,420),rm.uniform(1,16.5,420)],1);MCR=rm.uniform(.008,.022,420);MCA=rm.uniform(.15,.7,420)
def eyeB(c):return (*basis(c),np.array(c[:3]))
def cellB(c):
    A,Y,R=c[3:];s,k=np.sin,np.cos;fw=np.array([s(Y)*s(A),-k(Y)*s(A),k(A)]);rt=np.array([k(Y),s(Y),0]);dn=np.array([-s(Y)*k(A),k(Y)*k(A),s(A)]);return fw,rt*k(R)+dn*s(R),-rt*s(R)+dn*k(R),np.array(c[:3])
def blink(t):
    return ss(42.72,42.88,t)*(1-ss(42.95,43.32,t))
ZE=PI_([39.0,39.7,40.6,41.8,43.0,43.8],[-6.5,-11.0,-12.6,-14.6,-20.6,-21.5])
def endcam(t):return 0.,.2,float(ZE(t)),0.,0.,float(np.interp(t,[39.7,42,43.8],[0,.03,-.05]))
def phone():
    p='tx/phone.npy'
    if not os.path.exists(p):
        im,_,_=eyeframe(0.,2);N=2048;o=np.zeros((N,N,3),f4)+np.array([.012,.010,.012],f4);h=820;w=int(h*9/16);s=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)*2.6;y0,x0=1034-h//2,1024-w//2;g=np.zeros((N,N),np.uint8);cv2.rectangle(g,(x0+26,y0+26),(x0+w-26,y0+h-26),255,-1);g=cv2.dilate(g,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(53,53)));g=cv2.GaussianBlur(g,(0,0),1.2).astype(f4)[...,None]/255;t=o.copy();t[y0:y0+h,x0:x0+w]=s;halo=cv2.GaussianBlur(g[...,0],(0,0),70)[...,None]*np.array([.20,.14,.10],f4);o=(o+halo)*(1-g)+t*g;M=cv2.getRotationMatrix2D((1024,1034),7,1.);o=cv2.warpAffine(o.astype(f4),M,(N,N),borderMode=cv2.BORDER_REPLICATE);np.save(p,o)
    o=np.ascontiguousarray(np.load(p));MM.append(o);E.settex(7,o.ctypes.data,2048,2048,3,0)
phone()
def eye_final(t,q):
    if t<TE-.01:
        im,z,c=eyeframe(t,q);of=float(np.interp(t,[4.4,5.5],[.2,2.42]));fo=max(.12,of-c[2])*np.sqrt(1+c[3]**2+c[4]**2);
        if 4.<t<6.7:
            v=z[::8,::8];v=v[v<19.9];mf=float(np.median(v)) if len(v)>50 else fo;w_=float(ss(4.,4.2,t)*(1-ss(5.9,6.7,t)));fo=fo*(1-w_)+mf*w_
        k=float(np.interp(t,[0,4.2,5.0,5.7,7,9.8,11.5,12],[10,10,4,5,14,14,6,0]))
        if k>0:im=dof(im,np.where(z>=19.9,fo*1.3,z).astype(f4),fo,k,16)
        if 13.5<t<26:dots(im,z,eyeB(c),MO+.12*np.sin(t*.5+MO[:,::-1]*3),MR,MA*(ss(14.8,16,t)*(1-ss(25,26,t))),np.array([1.,.72,.45]),F0/q)
        return im,.30
    c=endcam(t);b=blink(t);ph=1. if t<42.9 else 0.
    im,z,c=eyeframe(t,q,c,{1:float(np.interp(t,[39.7,40.4,42.9,43.8],[1.9,1.75,1.9,2.45])),2:b,15:ph,3:0.,6:0.});fo=.2-c[2];return dof(im,np.where(z>=19.9,fo,z).astype(f4),fo,9,16),.30
def cell_final(t,q):
    im,z,c=cellframe(t,q);B=cellB(c)
    if t>28.6:dots(im,z,B,MC+.10*np.sin(t*.7+MC[:,::-1]*3),MCR,MCA*ss(28.6,29.6,t)*(1-.6*ss(34.5,35.4,t)),np.array([.9,.6,.75]),F0/q)
    im=dof(im,z,foc(t),kd(t))
    if 35.35<t<36.12:
        u=(t-35.35)/.65;P=[];
        for k in range(110):
            v=u-k*.0022
            if 0<v<=1.0:P.append((HX,HY+.30,HZ-3.0*(1-v**1.0),k))
        if P:
            P=np.array(P);dots(im,z*0+99,B,P[:,:3],np.maximum(.028*np.exp(-P[:,3]*.012),.008),.55*np.exp(-P[:,3]*.035),np.array([1.,.72,.30]),F0/q);dots(im,z*0+99,B,P[:1,:3],np.array([.055]),np.array([5.]),np.array([1.,.55,.18]),F0/q)
    if t>=HT:
        u=t-HT;a=1.5*np.exp(-u*5)
        if a>.02:dots(im,z*0+99,B,np.array([[HX,HY+.3,HZ]]),np.array([.05+.5*min(u,.4)]),np.array([a]),np.array([1.,.6,.2]),F0/q)
    l=(im@np.array([.3,.6,.1],f4))[...,None];im=im*np.clip((l/.30+.02)**.30,.45,1.25)
    return im.astype(f4),.5
def plate(t,q=1):
    if t<TA or t>=TE:im,k=eye_final(t,q)
    elif t<TB:
        a,k=eye_final(t,q);b,_=cell_final(t,q);u=float(ss(TA,TB,t));im=a*(1-u)+b*u
    else:im,k=cell_final(t,q)
    im=np.minimum(np.maximum(im,0),60).astype(f4);return film(bloom(im,k,.85).astype(f4),1.05)
if __name__=='__main__':
    if sys.argv[1]=='still':
        q=int(sys.argv[4]);L=[]
        for x in sys.argv[2].split(','):
            t0=time.time();im=plate(float(x),q)[...,::-1];print(x,round(time.time()-t0,1),flush=True)
            if q==1:cv2.imwrite(f's_{x}.jpg',im,[1,93])
            L.append(cv2.resize(im,(540,960),interpolation=cv2.INTER_AREA))
        m=int(sys.argv[3])
        while len(L)%m:L.append(L[0]*0)
        cv2.imwrite('p.jpg',np.vstack([np.hstack(L[i:i+m]) for i in range(0,len(L),m)]))
    else:
        a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset veryfast -crf 11 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 tmp_{out}'.split(),stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(plate(i/FPS).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename('tmp_'+out,out)
