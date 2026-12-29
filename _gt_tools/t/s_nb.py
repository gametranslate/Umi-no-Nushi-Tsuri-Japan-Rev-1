from fishlib import *; from go import go
im=[]
e=hook(off=0,cm=45); land(e,8); e.run(200)
for k in range(4): e.press('b',4,40)
go(e,"a R4 D4 .10 a .60 a .100 a .100 a .100 r .100 b .40 b .40 b b",im)
sheet(im,6).save('tmp/a.png')
