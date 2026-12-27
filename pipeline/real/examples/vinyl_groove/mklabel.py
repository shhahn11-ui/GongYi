# record label -> label.png (1024 px)
from PIL import Image,ImageDraw,ImageFont
import numpy as np
N=2048;C=N/2;R=(214,74,58);cr=(246,232,205);im=Image.new('RGB',(N,N),R);d=ImageDraw.Draw(im)
def ring(r,col,w):d.ellipse((C-r*C,C-r*C,C+r*C,C+r*C),outline=col,width=w)
ring(.34,(190,60,48),6);ring(.31,(190,60,48),4);d.pieslice((C-.9*C,C-.9*C,C+.9*C,C+.9*C),180,360,fill=cr)
for k in range(5):y=C-.12*C-k*.12*C;h=(5-k)*9;d.rectangle((0,y-h/2,N,y+h/2),fill=R)
a=np.array(im);yy,xx=np.mgrid[0:N,0:N];r=np.hypot(xx-C,yy-C)/C;a[(r>.905)&(r<.955)]=R;im=Image.fromarray(a);d=ImageDraw.Draw(im);ring(.97,cr,14)
f=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc',s,index=1)
d.text((C,C+.40*C),"밤에 듣는 노래",font=f(150),fill=cr,anchor='mm');d.text((C,C+.60*C),"SIDE A · 33⅓ RPM · STEREO",font=f(62),fill=cr,anchor='mm');d.text((C,C+.73*C),"1  2  3  4  5",font=f(56),fill=cr,anchor='mm')
d.ellipse((C-75,C-75,C+75,C+75),fill=(60,24,30));im.resize((1024,1024),3).save('label.png')
