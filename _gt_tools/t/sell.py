from fishlib import *; import tele; from go import go
im=[]
e=hook(off=28*2,cm=14); im+=land(e,5); e.run(100); im.append(e.img())
def tp(e,m,x,y): e.sram[0x10]=m; e.sram[0x11]=x; e.sram[0x12]=y; e.p(0x23a,0x80); e.p(0x141a,11); e.run(320)
go(e,"a R3 D8 D8 D8 a .60 b b b a .40 b",im)
e.save('playtest/states/en_net.st')
tp(e,8,8,24); go(e,"L8 a a a a a a a",im)
sheet(im,6).save('tmp/a.png')
