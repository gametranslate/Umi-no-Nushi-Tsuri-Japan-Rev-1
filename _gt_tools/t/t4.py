import sys; sys.path.insert(0,'adapter'); from emu import *
e=Emu('tmp/jp.sfc'); e.load('playtest/states/intro.jp'); im=[]
for i in range(60): e.press('a',4,50)
e.run(120); im.append(e.img()); e.save('playtest/states/house.jp')
for k in ['x','b','y','b','start','b','select','b','l','b','r','b','a','a','b']:
    e.press(k,4,50); im.append(e.img())
sheet(im,5).save('tmp/a.png')
