import sys; sys.path[:0]=['adapter','tmp']; from emu import *; from force import force
for R in (sys.argv[1:] or ['tmp/jp.sfc','build/out/Umi no Nushi Tsuri (English).sfc']):
    e,i=force(R,0x81800C,[],st='playtest/states/fishes.jp'); im=[]
    e.press('a',4,150); r=e.ram
    for y in range(28):
        w=[int(r[0x1b800+y*64+2*x])|int(r[0x1b801+y*64+2*x])<<8 for x in range(32)]
        if any(w): print(y,' '.join('%04x'%x for x in w))
    print('list',[int(r[0x108d4+2*k])|int(r[0x108d5+2*k])<<8 for k in range(24)])
    for k in range(6): e.press('right',4,100); im.append(e.img())
    for k in range(6): e.press('down',4,40); im.append(e.img())
    sheet(im,4).save('tmp/m_%d.png'%(R!='tmp/jp.sfc'))
