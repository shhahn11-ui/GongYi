import tts,numpy as np,soundfile as sf
L=["무지개의 나머지 반쪽은, 어디에 있을까요?","하늘로, 천 미터쯤 올라가 보면,","땅에 가려졌던 아래쪽이 이어지고, 무지개는 동그란 고리가 됩니다.","이제 시간을 멈추고, 빗방울 하나로 다가가 볼게요.","햇빛은 방울로 들어가며 꺾이고, 뒷면에서 한 번 튕긴 뒤, 색깔별로 갈라져 나와요.","빨강은 약 사십이 도, 보라는 약 사십 도로요.","그래서 방울 하나가, 내 눈에 보내는 색은 단 하나.","위쪽 방울은 빨강, 아래쪽 방울은 보라. 수많은 방울이 모여, 무지개가 되죠.","옆 사람은, 다른 방울이 보낸 빛을 봐요.","그러니 지금 보이는 저 무지개는, 세상에서 나만 보는 무지개입니다."]
for i,x in enumerate(L):
    s,sr=tts.say(x,0,1.02);a=np.abs(s)>.012;k=np.where(a)[0];s=s[max(0,k[0]-800):k[-1]+2500];sf.write(f'n{i}.wav',s,sr)
    g=np.abs(s)<.01;r=0;P=[]
    for j,b in enumerate(g):
        if b:r+=1
        else:
            if r>sr*.12:P.append(round((j)/sr,2))
            r=0
    print(i,round(len(s)/sr,2),P)
