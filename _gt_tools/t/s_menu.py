import sys; sys.path[:0]=['adapter','tmp']; from emu import *; from force import force
R='build/out/Umi no Nushi Tsuri (English).sfc'; im=[]
e=Emu(R); e.load('playtest/states/house.jp'); e.run(40,'left'); e.run(40,'down'); e.run(20)
for k in ['a','a','b','b','a','right','a','b']: e.press(k,4,60); im.append(e.img())
e=Emu(R); e.run(1000)
for k in ['start','down','up','a','a']: e.press(k,4,90); im.append(e.img())
e,i=force(R,0x81800C,[],st='playtest/states/fishes.jp'); im+=i; 
for k in ['a','a','right','r','r']: e.press(k,4,150); im.append(e.img())
e,i=force(R,0x818018,[]); im+=i
e,i=force(R,0x818020,[]); im+=i
e,i=force(R,0x818014,[]); im+=i
e.press('a',4,120); im.append(e.img())
sheet(im,5).save('tmp/a.png')
