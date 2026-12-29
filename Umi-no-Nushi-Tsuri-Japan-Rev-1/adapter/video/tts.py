import re,json,os,numpy as np,soundfile as sf,sys
from kokoro_onnx import Kokoro; from script import S
k=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin')
FIX=[('nˈʌʃi','nˈuːʃi'),('nˈʌʃɪ','nˈuːʃi'),('jˈɑːʃi','jˈoʊʃieɪ'),('ɪkˈiəɹoʊ','ˈiːtʃiɹoʊ'),('kˌætsuːhˈiəɹoʊ','kˌɑːtsuːhˈiːɹoʊ'),('mˈæɹi','mˈɑːɹi'),('fˌʌnɪtˈæɹoʊ','fˌuːneɪtˈɑːɹoʊ'),('næmˈiːnoʊ','nɑːmˈiːnoʊ')]
def ph(t):
    p=k.tokenizer.phonemize(t,'en-us')
    for a,b in FIX: p=p.replace(a,b)
    return p
def synth(id,txt):
    subs=[]; out=[]; t=0.0
    P=[x for x in re.split(r'(?<=[.!?:])\s+',txt)]; Q=[]
    for x in P:                                  # gộp câu rất ngắn cho giọng liền mạch
        if Q and len(Q[-1])<28: Q[-1]+=' '+x
        else: Q.append(x)
    for x in Q:
        a,r=k.create(ph(x),voice='af_heart',speed=0.95,is_phonemes=True); 
        z=np.flatnonzero(np.abs(a)>0.006); a=a[max(0,z[0]-600):z[-1]+1800]
        subs.append((round(t,3),round(t+len(a)/r,3),x)); out+= [a,np.zeros(int(r*0.32),np.float32)]; t+=len(a)/r+0.32
    y=np.concatenate(out[:-1]); sf.write('voice/%s.wav'%id,y,r); return len(y)/r,subs
if __name__=='__main__':
    D=json.load(open('voice.json')) if os.path.exists('voice.json') else {}
    for s in S:
        if D.get(s[0],[0,0,''])[2]==s[5]: continue
        d,sub=synth(s[0],s[5]); D[s[0]]=[d,sub,s[5]]; json.dump(D,open('voice.json','w'),ensure_ascii=False); print(s[0],round(d,1),flush=True)
    print('tổng lời',sum(D[s[0]][0] for s in S)/60,'phút; có thở',sum(D[s[0]][0]+s[6] for s in S)/60)
