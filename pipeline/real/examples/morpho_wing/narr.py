import tts,numpy as np,soundfile as sf
L=["이 파란 나비에는, 사실 파란색이 없습니다.","날개에 묻은 가루는, 기와처럼 겹쳐진 비늘이에요.","비늘 한 장의 폭은, 약 영 점 일 밀리미터.","더 들어가면, 나란히 뻗은 산맥이 나타나죠.","옆에서 보면, 나무를 닮은 나노 숲입니다.","빛이 층층이 부딪히면, 파란빛만 서로 힘을 합쳐 튕겨 나오고,","나머지 색은, 어두운 바닥이 삼켜 버려요.","그럼 이 틈을, 알코올로 채우면?","파란 날개가, 초록으로 변합니다. 마르면, 다시 파랗게 돌아오죠.","날개를 접으면, 뒷면은 그냥 갈색.","이 눈부신 파랑은, 색이 아니라, 모양이었습니다."]
D=[]
for i,x in enumerate(L):
    s,sr=tts.say(x,0,1.02);a=np.abs(s)>.012;k=np.where(a)[0];s=s[max(0,k[0]-800):k[-1]+2500];sf.write(f'n{i}.wav',s,sr);D.append(round(len(s)/sr,2))
    g=np.abs(s)<.01;r=0;P=[]
    for j,b in enumerate(g):
        if b:r+=1
        else:
            if r>sr*.12:P.append(round((j)/sr,2))
            r=0
    print(i,D[-1],P)
print(sr,sum(D))
