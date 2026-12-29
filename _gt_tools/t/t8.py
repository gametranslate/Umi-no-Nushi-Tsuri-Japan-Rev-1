import sys; sys.path.insert(0,'adapter'); from emu import *
R='build/out/Umi no Nushi Tsuri (English).sfc'
e=Emu(R); e.load('playtest/states/house.jp'); e.run(5); im=[]
e.run(40,'left'); e.run(40,'down'); e.run(20); 
for k in 'a a b b'.split(): e.press(k,4,60); im.append(e.img())
for m in (4,8,10): 
    e.load('playtest/states/house.jp'); e.run(10); e.ram[0x141a]=m; e.run(150); im.append(e.img())
e=Emu(R); e.run(1000); 
for i in range(12): e.press('start' if i==0 else 'a',4,70); im.append(e.img())
sheet(im,6).save('tmp/a.png')
