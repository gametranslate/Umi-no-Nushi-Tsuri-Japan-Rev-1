from fishlib import *; from go import go
e=Emu(RE); e.load('playtest/states/en_town.st'); im=[]; go(e,"a R4 D4 .10",im)
v0=e.vram.copy(); e.watch('x',[0x8088b5,0x809106,0x8092c6,0x8091a5,0x808e00]); 
w=lambda a:int(e.ram[a])|int(e.ram[a+1])<<8
for f in range(60):
    e.run(1,'a' if f<4 else '')
    c=np.flatnonzero(e.vram!=v0); v0=e.vram.copy()
    if len(c): print(f,hex(c.min()),hex(c.max()),len(c))
    for x in e.events(): print(f,'%06X'%x[3],'3E %04X 42 %04X:%04X 46 %04X'%(w(0x3e),w(0x44),w(0x42),w(0x46)),x[12][:8].hex(' '))
