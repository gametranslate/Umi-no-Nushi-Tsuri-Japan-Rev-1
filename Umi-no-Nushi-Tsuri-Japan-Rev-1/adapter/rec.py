"""Quay hình + tiếng từ emulator ra clip 256×224 30 fps không nén mất. from rec import *;  R.start('ten'); g.do(...); R.stop()"""
import sys,os,subprocess,wave; from gx import *; from gx import w
import gx, emu, ctypes as C
CL='/home/claude/video/clips/'; os.makedirs(CL,exist_ok=True)
class Rec:
    on=False
    def start(s,name):
        s.name=name; s.n=0; s.a=bytearray(); s.on=True; s.err=None
        s.p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','256x224','-r','30','-i','-','-c:v','libx264rgb','-qp','0','-preset','ultrafast',CL+name+'.mkv'],stdin=subprocess.PIPE)
    def frame(s,e):
        if s.n%2==0:
            b,W,H,P=e.fb; v=np.frombuffer(b.tobytes(),'<u2').reshape(H,P//2)[:224,:256] if e.fmt!=1 else None
            if v is None: a=b.reshape(H,P)[:224,:1024].reshape(224,256,4)[:,:,2::-1]
            else: a=np.stack([LUT5[v>>11],LUT6[v>>5&63],LUT5[v&31]],-1)
            s.p.stdin.write(a.tobytes())
        s.n+=1
    def stop(s):
        s.on=False; s.p.stdin.close(); s.p.wait(); d=s.n/60; n=len(s.a)//4
        f=wave.open(CL+s.name+'.wav','wb'); f.setnchannels(2); f.setsampwidth(2); f.setframerate(round(n/d)); f.writeframes(bytes(s.a)); f.close()
        print('clip',s.name,'%.1fs'%d,'rate',round(n/d),flush=True); return d
LUT5=np.array([i*255//31 for i in range(32)],np.uint8); LUT6=np.array([i*255//63 for i in range(64)],np.uint8)
R=Rec()
class REmu(emu.Emu):
    def __init__(s,*a):
        super().__init__(*a)
        def aud(d,n):
            if R.on: R.a.extend(C.string_at(d,n*4))
            return n
        s.acb=emu.AUB(aud); s.L.retro_set_audio_sample_batch(s.acb)
    def run(s,n=1,keys=''):
        if not R.on: return super().run(n,keys)
        s.keys={emu.B[k] for k in keys.split()}
        for i in range(n): s.want=True; s.gfr.value=s.frame; s.L.retro_run(); s.frame+=1; R.frame(s)
        s.keys=set()
G.boot.__globals__['Emu']=REmu
