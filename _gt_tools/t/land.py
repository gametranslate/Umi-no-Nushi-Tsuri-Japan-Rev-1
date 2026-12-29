import sys; sys.path[:0]=['adapter','tmp']; from emu import *
R='build/out/Umi no Nushi Tsuri (English).sfc'
e=Emu(R); e.load('playtest/states/en_fight.st')
im=[]; w=lambda a:int(e.ram[a])|int(e.ram[a+1])<<8
def p(a,v): e.ram[a]=v&255; e.ram[a+1]=v>>8
print({hex(a):hex(w(a)) for a in (0xff6,0xf72,0xf70,0xff4,0xff2,0xf74,0x100a)})
p(0xff6,0); p(0xf72,0xffff)
for i in range(6): e.run(25); im.append(e.img())
for i in range(16): e.press('a',4,70); im.append(e.img())
print('st',w(0x10c2),w(0x141a))
sheet(im,6).save('tmp/a.png')
