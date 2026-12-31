import tts,numpy as np,soundfile as sf
L=["새해 첫 햇빛이, 사실은 십칠만 년 전에 태어났다면 믿으시겠어요?","이 빛이 태양을 떠난 건, 겨우 팔 분 전이에요.","그런데 그 전이 문제였습니다.","펄펄 끓는 이 알갱이 하나가, 한반도만 해요.","이 아래로 들어가면, 빛은 길을 잃습니다.","일 밀리미터도 못 가서 부딪히고, 또 방향이 바뀌거든요.","똑바로 나오면 이 초 남짓인데, 헤매느라 약 십칠만 년이 걸려요.","그 길의 시작은, 천오백만 도의 한가운데.","수소가 부딪혀 헬륨이 되는 순간, 빛이 태어납니다.","긴 빙하기를 다 지나고, 마침내 태양을 벗어나,","팔 분을 더 날아서, 오늘 아침 당신에게 닿았어요.","새해 복, 많이 받으세요."]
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
