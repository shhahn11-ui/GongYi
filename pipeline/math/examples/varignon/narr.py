import tts,numpy as np,soundfile as sf
L=["아무렇게나 그린 사각형 속에도, 반듯한 평행사변형이 숨어 있어요.", "네 변의 한가운데에 점을 찍고, 차례로 이으면? 짠.", "마구 비틀어도, 움푹 파여도, 마주 보는 변은 늘 나란하고, 길이도 같죠.", "왜 그럴까요?", "대각선으로 나누면, 삼각형 두 개.", "여기서 두 변의 가운데 점을, 꼭짓점에서 두 배로 밀면, 대각선과 딱 겹쳐요.", "그러니 이 변은, 대각선과 나란하고, 길이는 절반.", "아래쪽도 똑같이, 나란하고 절반.", "나란하고 길이까지 같은 두 변. 그래서 평행사변형. 증명 끝.", "심지어, 한쪽을 들어 올려, 입체로 비틀어도 그대로예요.", "삐뚤빼뚤하게 친 캠핑 타프도, 변의 가운데를 이으면, 평행사변형.", "제멋대로인 모양 속에도, 질서는 숨어 있었습니다."]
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
