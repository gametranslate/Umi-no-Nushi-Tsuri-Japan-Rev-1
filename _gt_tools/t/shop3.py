from tele import *; from go import go
im=[]
def tp(e,m,x,y): e.sram[0x10]=m; e.sram[0x11]=x; e.sram[0x12]=y; e.p(0x23a,0x80); e.p(0x141a,11); e.run(320)
e=tele(8,56,8,wait=300); e.p(0x144e,9999);e.p(0x144c,9999); e.p(0x144a,87); e.run(20,'left')
go(e,"a a R4 a .30 a a a b",im)
go(e,"D4 a .20 a .20 a a a b b",im)   # sinker
go(e,"b a R4 U4 a a .30 a .30 a b b b b",im)
sheet(im,6).save('tmp/a.png')
