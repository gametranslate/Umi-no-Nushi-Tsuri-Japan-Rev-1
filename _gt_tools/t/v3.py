import sys; sys.path[:0]=['adapter','tmp']; from emu import *
import lz
r=open('tmp/force.sfc','rb').read(); dd,_=lz.dec(r,0xc784f3)
e=Emu('tmp/force.sfc'); e.load('playtest/states/house.jp'); e.run(5); e.ram[0x141a]=10
for f in range(34):
    e.run(1); R=e.ram
    b=bytes(R[0x1f000:0x20000]); w=e.vram.tobytes()
    print(f,'src %02X:%04X dst %04X left %04X'%(R[0x40],R[0x3e]|R[0x3f]<<8,R[0x42]|R[0x43]<<8,R[0x46]|R[0x47]<<8),'buf0 diff',sum(a!=c for a,c in zip(b,dd[:4096])),'buf1',sum(a!=c for a,c in zip(b,dd[4096:])),'vram',sum(a!=c for a,c in zip(w[0x4000:0x6000],dd)))
