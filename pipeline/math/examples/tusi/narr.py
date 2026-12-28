import tts,numpy as np,soundfile as sf
L=["이 구슬들, 사실 전부 직선으로만 움직이고 있어요.",
"하나만 보면, 그냥 왔다 갔다. 둘, 넷, 여덟. 그런데 어느새, 원이 굴러가죠.",
"반대로, 절반 크기의 원을, 큰 원 안에서 굴려 볼게요.",
"테두리의 빨간 점은, 무엇을 그릴까요? 자로 그은 듯한, 직선!",
"크기가 절반이 아니면, 이렇게 휘어 버려요.",
"왜 그럴까요?",
"두 원이 굴러간 길이는 똑같아요. 그런데 작은 원은 반지름이 절반. 그러니 각도는 두 배.",
"이번엔 큰 원의 중심에서 볼게요. 여기는 늘 작은 원 위라서, 각도가 절반으로 보여요.",
"두 배의 절반이니, 처음 각도 그대로. 그래서 점은, 늘 같은 직선 위. 증명 끝.",
"이 원리로 톱니바퀴는, 빙글빙글 도는 힘을, 곧은 움직임으로 바꿔요.",
"둥근 것 속에도, 곧은 길이 숨어 있었습니다."]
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
