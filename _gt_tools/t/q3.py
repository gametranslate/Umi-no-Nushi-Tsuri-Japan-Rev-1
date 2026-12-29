import sys; sys.path[:0]=['adapter','tmp']; from emu import *; from force import force
R=sys.argv[1]
e,i=force(R,0x81800C,[],st='playtest/states/fishes.jp')
e.watch('x',[0x81BBA2,0x81BB94]); e.press('a',4,30)
for x in e.events()[:14]: print('%06X A%04X X%04X'%(x[3],x[5],x[6]))
r=e.ram; w=lambda a:int(r[a])|int(r[a+1])<<8
print([hex(w(0x1944+2*k)) for k in range(16)],[hex(w(0x1a24+2*k)) for k in range(16)])
