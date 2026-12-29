import sys; sys.path[:0]=['adapter','tmp']; from emu import *
R='build/out/Umi no Nushi Tsuri (English).sfc'
d=bytearray(open(R,'rb').read()); d[0x449]=0x22; d[0x44a:0x44d]=bytes([0x14,0x80,0x81]); open('tmp/force.sfc','wb').write(d)
e=Emu('tmp/force.sfc'); e.load('playtest/states/house.jp'); e.run(5); e.ram[0x141a]=10
e.watch('x',[0x8092c6,0x809451,0x8093ee]); e.run(120)
for x in e.events()[:60]: print('%06X f%d A%04X X%04X Y%04X DB%02X P%02X stk %s'%(x[3],x[4],x[5],x[6],x[7],x[10],x[11],x[12][:6].hex()), end='\n')
import lz
v=e.vram.tobytes(); r=bytes(d); dd,_=lz.dec(r,0xc784f3)
print(v[0x4000:0x4040].hex(' ')); print(dd[:64].hex(' '))
bad=[k//16 for k in range(0,0x1000,16) if dd[k:k+16]!=v[0x4000+k:0x4010+k]]; print(len(bad),[hex(b) for b in bad])
print('find',[hex(v.find(dd[k*16:k*16+16])) for k in (2,3,5,0xa4,0x48)])
e=Emu('tmp/force.sfc'); e.load('playtest/states/house.jp'); e.run(5); e.ram[0x141a]=10
e.watch('x',[0x8093ee]); 
for f in range(60):
    e.run(1)
    if f in (23,24,25,29,30,31): 
        w=e.vram.tobytes(); print(f,w[0x4000:0x4000]==b'', w[0x4020:0x4030].hex(' '), sum(w[0x4000+k:0x4010+k]!=dd[k:k+16] for k in range(0,0x1000,16)))
e.flags.value=16; 
for x in e.events(): pass
