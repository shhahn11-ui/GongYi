import tts,numpy as np,soundfile as sf
L=["이 눈동자 속으로 끝까지 들어가면, 뭐가 보일까요?","가까이서 본 홍채. 실처럼 얽힌 섬유가, 협곡을 이루죠.","가운데 검은 눈동자는, 사실 뻥 뚫린 구멍이에요.","그 뒤엔, 투명한 렌즈, 수정체.","그리고 나타나는, 붉은 방. 망막입니다.","세상은 여기에, 거꾸로 맺혀요. 뇌가 바로 세워 줄 뿐이죠.","더 들어가면, 빛을 느끼는 세포의 숲. 약 일억 개.","색을 보는 세포는, 단 세 종류. 이 셋이, 모든 색을 만듭니다.","어둠을 보는 세포는, 빛 알갱이 단 하나에도 반응하죠.","지금 이 영상도, 당신의 눈 속에, 거꾸로 맺혀 있습니다."]
D=[]
for i,x in enumerate(L):
    s,sr=tts.say(x,0,1.02);a=np.abs(s)>.012;k=np.where(a)[0];s=s[max(0,k[0]-800):k[-1]+2500];sf.write(f'n{i}.wav',s,sr);D.append(round(len(s)/sr,2))
    g=np.abs(s)<.01;r=0;P=[]  # pauses
    for j,b in enumerate(g):
        if b:r+=1
        else:
            if r>sr*.12:P.append(round((j)/sr,2))
            r=0
    print(i,D[-1],P)
print(sr,sum(D))
