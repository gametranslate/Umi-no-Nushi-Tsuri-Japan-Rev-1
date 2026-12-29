import sys; sys.path[:0]=['adapter','tmp']; from emu import *
R='build/out/Umi no Nushi Tsuri (English).sfc'
e=Emu(R); e.run(1000)
for k in ['start','a','a']: e.press(k,4,90)
st=e.state(); v=e.vram.tobytes(); print(st['regs'].hex(' '))
o=st['oam']
for i in range(128):
    x,y,t,a=o[i*4:i*4+4]
    if y<225: print(i,x,y,hex(t),hex(a))
for base in range(0,0x10000,0x800):
    w=[v[base+2*i]|v[base+2*i+1]<<8 for i in range(64)]
    if any((x&0x3ff)==0xa4 for x in w): print(hex(base),' '.join('%04x'%x for x in w[8:26]))
