import sys; sys.path.insert(0,'adapter'); from emu import *
import glob
# find WRAM never written since boot across run
e=Emu('tmp/jp.sfc'); e.ram[:]=0xA5; e.watch('w',[(0x7e1e00,0x7e1fff)]); e.run(1000)
for i in range(120): e.press('start' if i==0 else 'a',4,40)
ev=e.events(); print(len(ev), sorted({hex(x[1]) for x in ev})[:200:8])
for a,b in ((0x1e00,0x2000),(0x7000,0x8000),(0x2000,0x7000)):
    m=(e.ram[a:b]==0xA5); 
    # runs
    r=[];s=None
    for i,x in enumerate(m):
        if x and s is None: s=i
        if not x and s is not None:
            if i-s>64: r.append((hex(a+s),hex(a+i)))
            s=None
    if s is not None and len(m)-s>64: r.append((hex(a+s),hex(b)))
    print(r[:20])
