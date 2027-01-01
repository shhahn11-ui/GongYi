import tts,numpy as np,soundfile as sf
L=['네모난 바퀴 자전거인데, 안장 위 달걀이 꿈쩍도 안 해요.', '평평한 길이었다면, 이렇게 덜컹거렸겠죠.', '그런데 길을 올록볼록하게 바꾸면, 바퀴 축이 똑바로 움직여요.', '바퀴가 기울어 길어진 만큼, 길이 딱 그만큼 내려가거든요.', '이 언덕의 정체는? 늘어뜨린 목걸이를, 뒤집은 모양이에요.', '왜 그럴까요? 바퀴가 굴러간 길이만큼, 길은 가팔라져요.', '목걸이도 아래에 매달린 길이만큼 무거워져서, 똑같이 가팔라지죠. 증명 끝.', '오각형도, 육각형도, 언덕만 맞추면 매끄럽게 굴러가요.', '단, 삼각형은 다음 언덕에 모서리가 걸려요.', '둥글지 않아도 괜찮아요. 길을 맞추면 되니까요.']
T=0
for i,x in enumerate(L):
    s,sr=tts.say(x,0,1.02);a=np.abs(s)>.012;k=np.where(a)[0];s=s[max(0,k[0]-800):k[-1]+2500];sf.write(f'n{i}.wav',s,sr);T+=len(s)/sr
    w=int(.02*sr);e=np.array([np.abs(s[k:k+w]).max() for k in range(0,len(s)-w,w)]);q=e<.02;st=None;o=[]
    for k,b in enumerate(q):
        if b and st is None:st=k
        if not b and st is not None:
            if k-st>=6:o.append((round(st*.02,2),round(k*.02,2)))
            st=None
    print(i,round(len(s)/sr,2),o)
print(T)
