from tele import *; from go import go
im=[]
e=tele(8,56,8,wait=300); e.p(0x1440,9999); e.run(20,'left')
go(e,"a a R4 a R4 a .30 a a a b b b",im)
go(e,"D4 a .20 a .20 R4 U4 a a b b",im)
sheet(im,6).save('tmp/a.png')
