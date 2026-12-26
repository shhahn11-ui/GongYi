from ndrv import *
import subprocess
loadtex()
def plate(t,q=1):
    n=None;w=None
    if N0<t<M1:
        im,k=nanofinal(t,q);n=film(bloom(im,k,.85).astype(f4))
    if t<N1 or t>M0:
        im,k=wingfinal(t,q);w=film(bloom(im,k).astype(f4))
    if n is None:o=w
    elif w is None:o=n
    else:
        u=float(ss(N0,N1,t)) if t<20 else 1-float(ss(M0,M1,t));o=(w*(1-u)+n*u).astype(np.uint8)
    return grade(o)
if __name__=='__main__':
    if sys.argv[1]=='still':
        q=int(sys.argv[4]);L=[]
        for x in sys.argv[2].split(','):
            t0=time.time();im=plate(float(x),q)[...,::-1];print(x,round(time.time()-t0,1),flush=True)
            if q==1:cv2.imwrite(f's_{x}.jpg',im,[1,93])
            L.append(im)
        sheet(L,int(sys.argv[3]))
    else:
        a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset veryfast -crf 11 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 tmp_{out}'.split(),stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(np.ascontiguousarray(plate(i/FPS)).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename('tmp_'+out,out)
