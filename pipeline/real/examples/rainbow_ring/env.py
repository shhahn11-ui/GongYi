from lib import *
from multiprocessing import Process,shared_memory
w,h=4096,2048;m=np.lib.format.open_memmap('env_t.npy','w+',f4,(h,w,3))
g=np.array([10.7,.5,0,0,0,0,0,16,0,12,0,0,0,1,600,0,0,0,1],f4)
def f(k):
    M=np.load('env_t.npy',mmap_mode='r+');E.setp(g);E.bakeenv(M,w,h,np.array([0,64,1064],f4),k,h,2);M.flush()
P=[Process(target=f,args=(k,)) for k in (0,1)];[p.start() for p in P];[p.join() for p in P]
a=np.array(np.load('env_t.npy'));print(np.isnan(a).sum(),a.max(),a.mean());a=np.minimum(np.nan_to_num(a),12);np.save('env_t2.npy',a);os.rename('env_t2.npy','env.npy')
import cv2;cv2.imwrite('p.jpg',(np.clip(a/(a+.4),0,1)*255).astype(np.uint8)[::4,::4,::-1])
