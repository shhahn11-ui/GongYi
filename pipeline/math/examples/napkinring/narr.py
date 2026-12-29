import tts,numpy as np,soundfile as sf
L=["지구만 한 공을 뚫어서, 높이 육 센티미터만 남기면, 남은 양이, 귤 한 개와 똑같아요.",
"공 한가운데를 뚫고, 구멍을 점점 넓혀서, 높이 육 센티미터만 남겨요.",
"같은 재료로 만들어, 저울에 올리면? 딱, 수평!",
"왜 그럴까요? 같은 높이에서 잘라 볼게요. 공은 동그라미, 고리는 도넛 모양.",
"피타고라스로 넓이를 구하면, 공의 크기는, 싹 지워져요.",
"어느 높이에서 잘라도 넓이가 같으니, 부피도 같죠. 증명 끝!",
"그래서 지구만큼 커져도, 고리는 원자보다 얇아질 뿐, 양은 그대로.",
"식탁 위 냅킨 고리를 닮아, 냅킨 고리 문제라고 불러요. 커 보인다고, 더 많은 건 아니었네요."]
T=0
for i,x in enumerate(L):
    s,sr=tts.say(x,0,1.04);a=np.abs(s)>.012;k=np.where(a)[0];s=s[max(0,k[0]-800):k[-1]+2500];sf.write(f'n{i}.wav',s,sr);T+=len(s)/sr
    w=int(.02*sr);e=np.array([np.abs(s[k:k+w]).max() for k in range(0,len(s)-w,w)]);q=e<.02;st=None;o=[]
    for k,b in enumerate(q):
        if b and st is None:st=k
        if not b and st is not None:
            if k-st>=6:o.append((round(st*.02,2),round(k*.02,2)))
            st=None
    print(i,round(len(s)/sr,2),o)
print(T)
