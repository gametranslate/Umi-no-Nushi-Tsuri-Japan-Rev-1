import sys; sys.path[:0]=['adapter','tmp']; from emu import *; from force import force
e,i=force('build/out/Umi no Nushi Tsuri (English).sfc',0x81800C,[],st='playtest/states/fishes.jp')
e.watch('x',[0x81bb63,0x81B9BE,0x808594,0x808598,0x809142]); e.watch('w',[(0x2100,0x2100)]); e.press('a',4,120)
last=None
for x in e.events():
    k=(x[3],x[2] if x[0]==3 else 0)
    if k!=last: print('f%d %06X val %02X'%(x[4],x[3],x[2]),end=' | ')
    last=k
v=e.vram.tobytes(); st=e.state(); print(st['regs'][:0x20].hex(' '))
m=[v[0x2000+2*i]|v[0x2001+2*i]<<8 for i in range(0x400)]; 
print(sorted({hex(x&0x3ff) for x in m}))
print('zero tiles', [hex(t) for t in range(0x400) if not any(v[0x4000+t*16:0x4010+t*16])][:300])
