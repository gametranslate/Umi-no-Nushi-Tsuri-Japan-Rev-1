import sys; sys.path[:0]=['adapter','tmp']; from emu import *; from go import go
R='build/out/Umi no Nushi Tsuri (English).sfc'
e=Emu(R); e.load('playtest/states/en_new.st'); print(bytes(e.sram[:0x40]).hex(' '))
im=[]; go(e,"b b R40 D20 R20 a a a a a a a a a a",im)
sheet(im,6).save('tmp/a.png'); print(bytes(e.sram[:0x40]).hex(' '))
