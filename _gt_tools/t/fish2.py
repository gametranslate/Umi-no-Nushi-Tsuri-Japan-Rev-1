import sys; sys.path[:0]=['adapter','tmp']; from emu import *
R=sys.argv[1] if len(sys.argv)>1 else 'build/out/Umi no Nushi Tsuri (English).sfc'
e=Emu(R); e.load('playtest/states/en_town.st'); e.run(30,'down')
e.press('a',4,50); e.press('a',4,120); e.press('a',4,60)
im=[e.img()]; w=lambda a:int(e.ram[a])|int(e.ram[a+1])<<8
e.run(60,'down b'); im.append(e.img()); e.run(60); im.append(e.img())
last=0;n=0
for i in range(3000):
    st=w(0x10c2)
    if st!=last: print(i,'st',st,'mode',w(0x141a)); im.append(e.img()); last=st
    if st==1: e.press('b',30,10,) if 0 else e.run(40,'down b')
    if st==3:
        e.run(6)
        if i%40==0: e.press('b',2,2)
    else: e.run(4)
    if st==4:
        n+=1
        if n==1: e.save('playtest/states/en_hook.st')
        if n%25==1: im.append(e.img())
        if n>300: break
im.append(e.img()); sheet(im,6).save('tmp/a.png')
