import ctypes,numpy as np,cv2
L=ctypes.CDLL('./leaf.so');f=np.ctypeslib.ndpointer(np.float32)
L.leaf.argtypes=[ctypes.c_float,ctypes.c_int,f,f]
for nm,W,N in [('w0',130,4096),('w1',11,4096),('w2',1.1,4096),('w3',.13,4096)]:
    c=np.zeros((N,N,3),np.float32);h=np.zeros((N,N),np.float32);L.leaf(W,N,c,h)
    c8=(np.clip(c,0,1)**(1/2.2)*255).astype(np.uint8)
    cv2.imwrite(f'{nm}_c.png',c8[::-1,:,::-1]);np.save(f'{nm}_h.npy',h)
    # tangent slope map (dh/dx, dh/dy) in real units (um/um)
    s=W*1000/N; gy,gx=np.gradient(h,s)
    n=np.dstack([-gx,-gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
    cv2.imwrite(f'{nm}_n.png',((n*.5+.5)*65535).astype(np.uint16)[::-1,:,::-1])
    lit=np.clip(c8.astype(float)*(.55+.45*np.clip((n@np.array([-.6,.5,.62])),0,1)[...,None]*1.6),0,255).astype(np.uint8)
    cv2.imwrite(f'{nm}_p.jpg',cv2.resize(lit[::-1,:,::-1],(900,900),interpolation=cv2.INTER_AREA))
    print(nm,h.min(),h.max())

MA=.42;MO=11.;N=4096;W=130
g=((np.arange(N)+.5)/N-.5)*W;X,Y=np.meshgrid(g.astype(np.float32),g.astype(np.float32));ca,sa=np.cos(MA),np.sin(MA)
t=ca*X+sa*Y+MO;s=-sa*X+ca*Y;u=np.clip((s+52)/120,0,1);hw=33*np.power(np.sin(np.pi*u**.78),.85)*(1-.25*u)
q=((s-np.abs(t)*.3)/4.2)%1;ser=np.minimum(q/.8,(1-q)/.2)*1.3
d=hw-1.3+ser-np.abs(t);a=np.clip(d/(W/N)+.5,0,1)*(s>-52)*(s<68)
cv2.imwrite('mask.png',(a*255).astype(np.uint8)[::-1])
