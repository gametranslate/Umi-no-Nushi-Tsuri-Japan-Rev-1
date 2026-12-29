import sys; sys.path[:0]=['adapter','tmp']; from emu import *
import lz
r=open('build/out/Umi no Nushi Tsuri (English).sfc','rb').read(); dd,_=lz.dec(r,0xc784f3)
e=Emu('tmp/force.sfc'); e.load('playtest/states/house.jp'); e.run(5); e.ram[0x141a]=10
e.watch('w',[(0x2115,0x2119),(0x4300,0x4306),(0x420b,0x420b)])
prev=e.vram.copy()
for f in range(34):
    e.run(1); c=np.flatnonzero(e.vram!=prev); prev=e.vram.copy()
    ev=e.events()
    if f>13: print(f,len(c),hex(c.min()) if len(c) else '',hex(c.max()) if len(c) else '', ' '.join('%04X=%02X'%(x[1],x[2]) for x in ev if 0x809000<x[3]<0x80a000)[:400])
