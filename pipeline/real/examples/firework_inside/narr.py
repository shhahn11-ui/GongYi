import tts,numpy as np,soundfile as sf
L=["이 불꽃을 멈추고, 속으로 들어가면 무엇이 있을까요?","납작한 꽃 같지만, 사실은 지름 약 삼백 미터짜리 공이에요.","빛줄기 하나를, 끝까지 따라가 보면,","그 끝에는, 불타는 작은 구슬이 있습니다.","구슬은 여러 겹이라, 타들어 갈수록 색이 바뀌어요.","빨강은 스트론튬, 초록은 바륨, 파랑은 구리. 금속이 내는 빛이죠.","이제, 시간을 되감아 볼까요?","온 하늘의 구슬이, 제자리로 돌아오면,","수박만 한 공 하나. 겨우 삼십 센티미터예요.","구슬을 둥글게 담았기 때문에, 하늘에서도 둥글게 피어나죠.","밤하늘의 저 꽃은, 누군가 손으로 하나하나, 심어 둔 꽃이었습니다."]
if __name__=='__main__':
  for i,x in enumerate(L):
    s,sr=tts.say(x,0,1.02);a=np.abs(s)>.012;k=np.where(a)[0];s=s[max(0,k[0]-800):k[-1]+2500];sf.write(f'n{i}.wav',s,sr)
    g=np.abs(s)<.01;r=0;P=[]
    for j,b in enumerate(g):
        if b:r+=1
        else:
            if r>sr*.12:P.append(round((j)/sr,2))
            r=0
    print(i,round(len(s)/sr,2),P)
