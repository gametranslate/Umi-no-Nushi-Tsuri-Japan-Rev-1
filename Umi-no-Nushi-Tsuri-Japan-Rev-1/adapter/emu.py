"""Headless SNES harness on a libretro snes9x with GT hooks (../_gt_tools/snes9x)."""
import ctypes as C, os, struct, numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__))
CORE=os.environ.get('GT_CORE',os.path.join(HERE,'../../_gt_tools/snes9x/libretro/snes9x_libretro.so'))
B=dict(b=0,y=1,select=2,start=3,up=4,down=5,left=6,right=7,a=8,x=9,l=10,r=11)
class GI(C.Structure): _fields_=[('path',C.c_char_p),('data',C.c_void_p),('size',C.c_size_t),('meta',C.c_char_p)]
class Var(C.Structure): _fields_=[('k',C.c_char_p),('v',C.c_char_p)]
class Ev(C.Structure): _fields_=[('type',C.c_uint32),('addr',C.c_uint32),('val',C.c_uint32),('pc',C.c_uint32),('frame',C.c_uint32),('a',C.c_uint16),('x',C.c_uint16),('y',C.c_uint16),('s',C.c_uint16),('d',C.c_uint16),('db',C.c_uint8),('p',C.c_uint8),('stk',C.c_uint8*24)]
ENV=C.CFUNCTYPE(C.c_bool,C.c_uint,C.c_void_p); VID=C.CFUNCTYPE(None,C.c_void_p,C.c_uint,C.c_uint,C.c_size_t)
AU=C.CFUNCTYPE(None,C.c_int16,C.c_int16); AUB=C.CFUNCTYPE(C.c_size_t,C.c_void_p,C.c_size_t); POLL=C.CFUNCTYPE(None); INP=C.CFUNCTYPE(C.c_int16,C.c_uint,C.c_uint,C.c_uint,C.c_uint)
class Emu:
    def __init__(s,rom,sram=None):
        L=s.L=C.CDLL(CORE); s.keys=set(); s.fb=None; s.frame=0; s.want=True; s.fmt=2
        def env(cmd,d):
            cmd&=0xffff
            if cmd==10: s.fmt=C.cast(d,C.POINTER(C.c_int))[0]; return True
            if cmd in(9,31): C.cast(d,C.POINTER(C.c_char_p))[0]=b'/tmp'; return True
            if cmd==17: C.cast(d,C.POINTER(C.c_bool))[0]=False; return True
            return False
        def vid(p,w,h,pi):
            if s.want and p: s.fb=(np.ctypeslib.as_array(C.cast(p,C.POINTER(C.c_uint8)),(h*pi,)).copy(),w,h,pi)
        s.cbs=[ENV(env),VID(vid),AU(lambda a,b:None),AUB(lambda d,n:n),POLL(lambda:None),INP(lambda port,dev,i,id:1 if port==0 and dev==1 and id in s.keys else 0)]
        L.retro_set_environment(s.cbs[0]); L.retro_set_video_refresh(s.cbs[1]); L.retro_set_audio_sample(s.cbs[2]); L.retro_set_audio_sample_batch(s.cbs[3]); L.retro_set_input_poll(s.cbs[4]); L.retro_set_input_state(s.cbs[5])
        L.retro_init(); s.data=open(rom,'rb').read(); g=GI(rom.encode(),C.cast(C.c_char_p(s.data),C.c_void_p),len(s.data),None)
        L.retro_load_game.restype=C.c_bool; assert L.retro_load_game(C.byref(g))
        L.retro_get_memory_data.restype=C.c_void_p; L.retro_get_memory_size.restype=C.c_size_t; L.retro_serialize_size.restype=C.c_size_t; L.gt_rom.restype=C.c_void_p
        s.flags=C.c_uint32.in_dll(L,'gt_flags'); s.nev=C.c_uint32.in_dll(L,'gt_nev'); s.gfr=C.c_uint32.in_dll(L,'gt_frame'); s.ev=(Ev*(1<<18)).in_dll(L,'gt_ev')
        s.readpc=np.ctypeslib.as_array((C.c_uint32*0x800000).in_dll(L,'gt_readpc')); s.execd=np.ctypeslib.as_array((C.c_uint32*0x800000).in_dll(L,'gt_execd'))
        if sram: s.sram[:]=np.frombuffer(open(sram,'rb').read(),np.uint8)
    def mem(s,i):
        n=s.L.retro_get_memory_size(i); return np.ctypeslib.as_array(C.cast(s.L.retro_get_memory_data(i),C.POINTER(C.c_uint8)),(n,))
    @property
    def ram(s): return s.mem(2)
    @property
    def vram(s): return s.mem(3)
    @property
    def sram(s): return s.mem(0)
    @property
    def rom(s): return np.ctypeslib.as_array(C.cast(s.L.gt_rom(),C.POINTER(C.c_uint8)),(len(s.data),))
    def w16(s,a): return int(s.ram[a])|int(s.ram[a+1])<<8
    def run(s,n=1,keys=''):
        s.keys={B[k] for k in keys.split()}
        for i in range(n):
            s.want=(i==n-1); s.gfr.value=s.frame; s.L.retro_run(); s.frame+=1
        s.keys=set()
    def press(s,k,hold=4,wait=12): s.run(hold,k); s.run(wait)
    def img(s):
        b,w,h,p=s.fb
        if s.fmt==1: a=b.reshape(h,p)[:,:w*4].reshape(h,w,4)[:,:,2::-1]
        else:
            v=np.frombuffer(b.tobytes(),'<u2').reshape(h,p//2)[:,:w].astype(np.uint32); a=np.stack([(v>>11&31)*255//31,(v>>5&63)*255//63,(v&31)*255//31],-1).astype(np.uint8)
        return Image.fromarray(a.astype(np.uint8))
    def shot(s,fn): os.makedirs(os.path.dirname(fn) or '.',exist_ok=True); s.img().save(fn)
    def save(s,fn=None):
        n=s.L.retro_serialize_size(); b=C.create_string_buffer(n); s.L.retro_serialize(b,C.c_size_t(n))
        if fn: open(fn,'wb').write(b.raw)
        return b.raw
    def load(s,x):
        b=open(x,'rb').read() if isinstance(x,str) else x; s.L.retro_unserialize(C.c_char_p(b),C.c_size_t(len(b)))
    def watch(s,kind,rs): # kind 'r','w','x'
        if kind=='x':
            a=(C.c_uint32*16).in_dll(s.L,'gt_xw'); 
            for i,v in enumerate(rs): a[i]=v
            C.c_int.in_dll(s.L,'gt_nxw').value=len(rs); f=64
        else:
            a=((C.c_uint32*2)*16).in_dll(s.L,'gt_'+kind+'w')
            for i,(l,h) in enumerate(rs): a[i][0]=l;a[i][1]=h
            C.c_int.in_dll(s.L,'gt_n'+kind+'w').value=len(rs); f=4 if kind=='r' else 8
        s.flags.value=(s.flags.value&~f)|(f if rs else 0)
    def events(s,clear=True):
        r=[s.ev[i] for i in range(s.nev.value)]
        r=[(e.type,e.addr,e.val,e.pc,e.frame,e.a,e.x,e.y,e.s,e.d,e.db,e.p,bytes(e.stk)) for e in r]
        if clear: s.nev.value=0
        return r
    def state(s):
        o=(C.c_uint8*2048)(); s.L.gt_state(o); b=bytes(o); return dict(cgram=b[:512],oam=b[512:1056],regs=b[1056:1120])
def sheet(imgs,cols=4,scale=1):
    w=max(i.width for i in imgs);h=max(i.height for i in imgs); n=len(imgs); S=Image.new('RGB',(cols*(w+4),((n+cols-1)//cols)*(h+4)),(255,0,255))
    for k,i in enumerate(imgs): S.paste(i,((k%cols)*(w+4),(k//cols)*(h+4)))
    return S.resize((S.width*scale,S.height*scale),0) if scale!=1 else S
