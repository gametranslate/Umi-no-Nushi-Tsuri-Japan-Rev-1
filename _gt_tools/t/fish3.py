import sys; sys.path[:0]=['adapter','tmp']; from emu import *
R=sys.argv[1] if len(sys.argv)>1 else 'build/out/Umi no Nushi Tsuri (English).sfc'
fish=int(sys.argv[2],0) if len(sys.argv)>2 else 0
e=Emu(R); e.load('playtest/states/en_town.st'); e.run(30,'down')
e.press('a',4,50); e.press('a',4,120); e.press('a',4,60)
im=[]; w=lambda a:int(e.ram[a])|int(e.ram[a+1])<<8
def p(a,v): e.ram[a]=v&255; e.ram[a+1]=v>>8
e.run(60,'down b'); e.run(60)
print('0212',hex(w(0x10212)),[hex(w(0x10260+2*k)) for k in range(12)])
if w(0x10212)>0x7fff: p(0x10212,0)
p(0x10c2,4); 
for i in range(23): e.run(25,'b' if i%3==0 and i>6 else ''); im.append(e.img())
print('st',w(0x10c2),w(0x141a)); e.save('playtest/states/en_fight.st')
sheet(im,6).save('tmp/a.png')
