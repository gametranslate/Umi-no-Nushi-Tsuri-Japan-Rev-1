import sys; sys.path[:0]=['adapter','tmp']; from emu import *
R='build/out/Umi no Nushi Tsuri (English).sfc'; im=[]
e=Emu(R); e.run(1000); im.append(e.img())
for k in ['start','a','a']: e.press(k,4,90); im.append(e.img())
for k in ['down','a','right','a','start']: e.press(k,4,40)
im.append(e.img()); e.press('a',4,200); im.append(e.img())
for i in range(30):
    e.press('a',4,110); im.append(e.img())
e.save('playtest/states/en_new.st')
sheet(im,6).save('tmp/a.png')
