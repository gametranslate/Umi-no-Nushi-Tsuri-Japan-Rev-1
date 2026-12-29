import sys; sys.path[:0]=['adapter','tmp']; from emu import *; from force import force
im=[]
for R in ('tmp/jp.sfc','build/out/Umi no Nushi Tsuri (English).sfc'):
  for m in (1,2,4):
    e,i=force(R,0x818010,[(0x1442,m)],st='playtest/states/en_town.st',frames=(200,)); 
    im+=i
    if m==1: print(e.state()['regs'][:0x20].hex(' '))
sheet(im,3).save('tmp/a.png')
