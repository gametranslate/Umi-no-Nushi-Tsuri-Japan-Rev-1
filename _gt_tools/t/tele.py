import sys; sys.path[:0]=['tmp','adapter']
from emu import *
RE='build/out/Umi no Nushi Tsuri (English).sfc'
def tele(m,x,y,st='playtest/states/en_town.st',R=RE,wait=200):
    e=Emu(R); e.load(st); e.run(10); e.w=lambda a:int(e.ram[a])|int(e.ram[a+1])<<8
    def p(a,v): e.ram[a]=v&255; e.ram[a+1]=v>>8
    e.p=p; e.sram[0x10]=m; e.sram[0x11]=x; e.sram[0x12]=y; p(0x23a,0x80); p(0x141a,11); e.run(wait); return e
if __name__=='__main__':
    im=[]
    e=Emu(RE); e.load('playtest/states/en_town.st'); print([hex(int(e.ram[a])|int(e.ram[a+1])<<8) for a in range(0x1440,0x1450,2)])
    e.load('playtest/states/en_new.st'); print([hex(int(e.ram[a])|int(e.ram[a+1])<<8) for a in range(0x1440,0x1450,2)])
    for m in range(1,8): e=tele(m,30,30,wait=300); im.append(e.img()); print(m,e.w(0x141a),end=' ')
    for x in range(8,250,16):
        for y in (8,24): e=tele(8,x,y,wait=300); im.append(e.img())
    sheet([i.resize((192,168)) for i in im],8).save('tmp/a.png')
