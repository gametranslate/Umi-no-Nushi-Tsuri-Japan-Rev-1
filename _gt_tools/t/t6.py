import sys; sys.path.insert(0,'adapter'); from emu import *
import struct,glob
r=open('tmp/jp.sfc','rb').read(); t=[struct.unpack_from('<H',r,0x37+2*i)[0] for i in range(17)]; print([hex(x) for x in t])
im=[]
e=Emu('tmp/jp.sfc')
for m in range(1,16):
    e.load('playtest/states/house.jp'); e.run(10)
    e.ram[0x141a]=m; e.run(200); im.append(e.img()); e.press('a',4,120); im.append(e.img())
sheet(im,6).save('tmp/a.png')
