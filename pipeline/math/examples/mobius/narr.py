import tts,numpy as np,soundfile as sf
L=['이 종이 고리를 가운데로 자르면, 두 개가 될까요?', '긴 종이를 반 바퀴만 비틀어서 붙인, 뫼비우스의 띠예요.', '가운데 선을 따라, 끝까지 잘라 볼게요.', '그런데, 하나! 길이만 두 배로 늘어난, 큰 고리가 됐어요.', '왜 그럴까요? 왼쪽은 빨강, 오른쪽은 파랑으로 칠해 볼게요.', '반 바퀴 비틀어 붙이면, 빨강 끝은 파랑에, 파랑 끝은 빨강에 이어져요.', '빨간 길을 따라가면 파란 길, 파란 길을 따라가면 다시 빨간 길.', '처음부터 한 줄이었던 거죠. 증명 끝.', '그럼, 세 줄로 자르면? 이번엔 큰 고리와 작은 고리가, 서로 걸려서 나와요.', '공장의 벨트도 이렇게 비틀어 걸면, 앞뒤가 골고루 닳아요.', '반 바퀴의 차이가, 둘을 하나로 만들었습니다.']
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
