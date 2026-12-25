import tts,numpy as np,soundfile as sf
L=["그럼, 증명해 볼까요?","곡선 위에, 아무 점이나 하나 고르고,","원점에서, 에이 배만큼 멀리 보냅니다.","새 점의 세로는, 에이 곱하기 에이 엑스 제곱. 묶으면, 에이엑스의 제곱이죠.","그런데 새 점의 가로가, 바로 에이엑스.","그러니 세로는, 언제나 가로의 제곱입니다.","어느 점을 골라도 똑같으니까, 증명 끝.","위치가 다르거나 뒤집힌 것도, 옮기고 돌리면 겹쳐집니다."]
for i,x in enumerate(L):
    s,sr=tts.say(x,0,1.02);a=np.abs(s)>.012;k=np.where(a)[0];s=s[max(0,k[0]-800):k[-1]+2500];sf.write(f'p{i}.wav',s,sr)
    w=int(.02*sr);e=np.array([np.abs(s[k:k+w]).max() for k in range(0,len(s)-w,w)]);q=e<.02;st=None;o=[]
    for k,b in enumerate(q):
        if b and st is None:st=k
        if not b and st is not None:
            if k-st>=6:o.append((round(st*.02,2),round(k*.02,2)))
            st=None
    print(i,round(len(s)/sr,2),o)
