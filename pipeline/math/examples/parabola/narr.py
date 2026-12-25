import tts,numpy as np,soundfile as sf,json
L=["뾰족한 곡선과, 납작한 곡선. 사실 이 둘은, 완전히 똑같은 모양입니다.","못 믿겠죠? 뾰족한 쪽을, 그대로 확대해 볼게요.","점점 벌어지더니,","딱, 겹칩니다.","식으로 봐도 그래요. 양변에 에이를 곱하면,","전부 같은 식이 되거든요.","그래서 모든 이차함수 그래프는, 크기만 다른 닮은꼴입니다.","분수의 물줄기도, 던진 공이 그리는 길도, 같은 곡선의 한 조각이죠.","세상에 포물선은, 딱 한 가지 모양뿐입니다."]
D=[]
for i,x in enumerate(L):
    s,sr=tts.say(x,0,1.02);a=np.abs(s)>.012;k=np.where(a)[0];s=s[max(0,k[0]-800):k[-1]+2500];sf.write(f'n{i}.wav',s,sr);D.append(round(len(s)/sr,2))
    w=int(.02*sr);e=np.array([np.abs(s[k:k+w]).max() for k in range(0,len(s)-w,w)]);q=e<.02;st=None;o=[]
    for k,b in enumerate(q):
        if b and st is None:st=k
        if not b and st is not None:
            if k-st>=6:o.append((round(st*.02,2),round(k*.02,2)))
            st=None
    print(i,D[-1],o)
print(sum(D))
