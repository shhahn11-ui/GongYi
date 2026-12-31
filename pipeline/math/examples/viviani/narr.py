import tts,numpy as np,soundfile as sf
L=["이 섬에서는 집을 어디에 지어도, 세 해변까지 거리의 합이 똑같습니다.",
"가운데에 지어도, 구석으로 옮겨도. 막대 하나하나는 달라지는데, 이어 붙인 길이는 그대로죠.",
"왜 그럴까요?",
"집에서 세 꼭짓점으로 선을 그으면, 삼각형 세 개. 밑변은 모두 섬의 한 변이라 똑같고, 높이는 바로 세 막대예요.",
"그래서 세 넓이를 더하면, 밑변 곱하기 막대의 합, 나누기 이. 그런데 이건 섬 전체의 넓이. 집을 옮겨도 그대로죠.",
"그러니 막대의 합도 그대로. 정확히 섬의 높이와 같습니다. 증명 끝.",
"단, 세 변의 길이가 같아야 해요. 찌그러진 섬에서는, 합이 달라집니다.",
"이 성질 덕분에, 흙 속 모래와 미사와 점토의 비율을, 삼각형 속 점 하나로 나타내요.",
"어디에 서 있어도, 변하지 않는 것이 있습니다."]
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
