import numpy as np,ctypes
fl=np.ctypeslib.ndpointer(np.float32,flags='C');SE=ctypes.CDLL('./sea.so');SE.seth.argtypes=[fl,ctypes.c_int];SE.sea.argtypes=[fl]+[ctypes.c_int]*4+[ctypes.c_float,fl]
def mk(N=1024):
    r=np.random.RandomState(3);k=np.fft.fftfreq(N)*N;kx,ky=np.meshgrid(k,k);K=np.hypot(kx,ky);K[0,0]=1;c=(kx*.35+ky*.94)/K
    P=np.exp(-(2.6/K)**2)/K**4.7*(.12+.88*np.abs(c)**2.5)*np.exp(-(K/260)**2);P[0,0]=0;F=np.fft.fft2(r.normal(0,1,(N,N)))*np.sqrt(P);h=np.real(np.fft.ifft2(F));s=h.std();F/=s;h/=s
    h=h+.12*(h*h-1);F=np.fft.fft2(h);dx=np.real(np.fft.ifft2(F*2j*np.pi*kx));dy=np.real(np.fft.ifft2(F*2j*np.pi*ky));return np.ascontiguousarray(np.stack([h*.55,dx*.55,dy*.55],-1),np.float32)
HM=mk();SE.seth(HM,1024)
def sea(c,w=1080,h=1920):
    o=np.zeros((h,w,3),np.float32);SE.sea(o,w,h,0,h,1.55*960*w/1080,np.array(c,np.float32));return o
if __name__=='__main__':
    from tm import *;import time;L=[]
    for z,p in ((3,.9),(8,.25),(30,-.02),(60,-.10)):
        t=time.time();o=sea([0,0,z,0,p,.0,3.,.10,.10,0]);print(time.time()-t,o.mean());L.append(film(o*.8))
    save('p.jpg',cv2.resize(np.hstack(L),None,fx=.5,fy=.5,interpolation=3))
