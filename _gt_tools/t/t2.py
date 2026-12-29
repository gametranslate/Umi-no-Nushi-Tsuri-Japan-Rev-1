import sys; sys.path.insert(0,'adapter'); from emu import *
e=Emu('tmp/jp.sfc'); e.run(1000); im=[]
e.save('playtest/states/title.jp')
for i in range(30):
    e.press('start' if i==0 else 'a',4,70); im.append(e.img())
sheet(im,6).save('tmp/a.png')
