ls -la final.mp4; ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate,duration -of csv final.mp4; ffmpeg -y -v error -i final.mp4 -vf "scale=270:480" -f rawvideo -pix_fmt rgb24 lo.raw; python3 -c "
import numpy as np
a=np.memmap('lo.raw',np.uint8).reshape(-1,480,270,3);print(len(a))
d=np.array([np.abs(a[i].astype(int)-a[i-1]).mean() for i in range(1,len(a))])
for i in range(3,len(d)-3):
    m=d[i-3:i].max();n=d[i+1:i+4].max()
    if d[i]>1.8*max(m,n) and d[i]>2.5:print((i+1)/30,round(d[i],1),round(m,1),round(n,1))
print('black',[i/30 for i in range(len(a)) if a[i].mean()<4][:9])"
