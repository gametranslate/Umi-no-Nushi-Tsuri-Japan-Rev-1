from tele import *
e=Emu(RE); e.load('playtest/states/en_new.st')
for k in range(4): e.press('b',4,40)
e.run(30); e.save('playtest/states/en_home.st'); e.shot('tmp/z.png'); 
