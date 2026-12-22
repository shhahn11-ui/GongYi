import sherpa_onnx as S,numpy as np,soundfile as sf,sys,json
import os
M=os.path.expanduser("~/real_models/")+"sherpa-onnx-supertonic-3-tts-int8-2026-05-11/"
mc=S.OfflineTtsModelConfig();mc.num_threads=1
mc.supertonic=S.OfflineTtsSupertonicModelConfig(M+"duration_predictor.int8.onnx",M+"text_encoder.int8.onnx",M+"vector_estimator.int8.onnx",M+"vocoder.int8.onnx",M+"tts.json",M+"unicode_indexer.bin",M+"voice.bin")
t=S.OfflineTts(S.OfflineTtsConfig(model=mc))
def say(x,sid,sp=.98):
    g=S.GenerationConfig();g.sid=sid;g.speed=sp;g.num_steps=10;g.extra={"lang":"ko"};a=t.generate(x,g);return np.array(a.samples,np.float32),a.sample_rate
def f0(s,sr):
    r=[]
    for i in range(0,len(s)-2048,2048):
        w=s[i:i+2048];
        if w.std()<.03:continue
        c=np.correlate(w-w.mean(),w-w.mean(),'full')[2047:];l=int(sr/350);h=int(sr/75);k=l+np.argmax(c[l:h])
        if c[k]>.5*c[0]:r.append(sr/k)
    return np.median(r) if r else 0
if __name__=='__main__':
    for sid in range(t.num_speakers):
        s,sr=say("이 숲을 원자가 보일 때까지 확대하면, 무엇이 나올까요?",sid);print(sid,round(len(s)/sr,2),round(f0(s,sr)))
