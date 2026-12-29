import sys; sys.path[:0]=['adapter','tmp']; from emu import *; from force import force
import random; random.seed(3)
im=[]
for R in ['tmp/jp.sfc','build/out/Umi no Nushi Tsuri (English).sfc']:
    random.seed(3)
    e,i=force(R,0x81800C,[],st='playtest/states/fishes.jp')
    for k in range(113): 
        e.ram[0x1944+2*k]=random.randrange(16,230)&0xf8; e.ram[0x1a24+2*k]=random.randrange(3,24)*8
    e.press('a',4,90); im.append(e.img()); e.press('down',4,40); im.append(e.img())
    e.press('a',4,150); im.append(e.img())
    e.press('b',4,90); 
    for k in range(6): e.press('b',4,60); e.press('down',4,20)
    im.append(e.img())
s=sheet(im,4); s.save('tmp/z.png')
