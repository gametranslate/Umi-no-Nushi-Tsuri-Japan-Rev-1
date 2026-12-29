import time,soundfile as sf; from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin'); t=time.time()
s,r=k.create("This is Umi no Nushi Tsuri, a Super Famicom role-playing game where the battles are fishing, the monsters are seagulls, and the final boss is a fish.",voice='af_heart',speed=0.97,lang='en-us'); print(len(s)/r,time.time()-t,r); sf.write('t.wav',s,r)
print(k.tokenizer.phonemize("Umi no Nushi Tsuri, Kawa no Nushi Tsuri, Ichiro, Katsuhiro, Yoshie, Mari, Hiroki, Jizo, Namino, Funetaro, gametranslate dot us",'en-us'))
