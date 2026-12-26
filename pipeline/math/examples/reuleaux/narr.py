import tts,numpy as np,soundfile as sf
L=["이 세모난 굴림대는, 굴려도, 위에 놓인 판이 전혀 흔들리지 않아요.","네모였다면? 이렇게 덜컹거리죠.","그런데 이 통통한 세모는, 원처럼, 어디로 재도 폭이 똑같습니다.","만드는 법은 간단해요. 정삼각형의 꼭짓점마다, 한 변의 길이로, 호를 그리면 끝.","왜 안 흔들릴까요?","한쪽엔 늘 꼭짓점이, 맞은편엔, 그 꼭짓점에서 그린 호가 닿아요.","그 사이는, 언제나 반지름. 그러니 높이도 항상 같죠. 증명 끝.","단, 중심은 오르내려서, 축을 꽂는 바퀴로는 어울리지 않아요.","영국의 칠각형 동전도, 이 성질 덕분에, 어느 방향으로 재도 폭이 같습니다.","전부 섞어 놓아도, 판은 평평하죠.","잘 구르는 데, 꼭 둥글 필요는 없었습니다."]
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
