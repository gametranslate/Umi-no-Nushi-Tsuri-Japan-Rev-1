from fishlib import *
im=[]
e=hook(off=0,cm=45); e.p(0xff6,0); e.p(0xf72,0xffff); e.run(150)
for i in range(9): e.press('a',4,60); im.append(e.img()); e.run(60); im.append(e.img())
o=sheet(im,6); o.save('tmp/a.png'); im[3].resize((768,672),0).save('tmp/z.png')
