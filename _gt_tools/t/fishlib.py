import sys; sys.path[:0]=['adapter','tmp']; from emu import *
import struct
RE='build/out/Umi no Nushi Tsuri (English).sfc'
src=open('tmp/jp.sfc','rb').read(); T=0x39800-0x0   # 87:9800 -> 0x38000+0x1800
T=0x38000+0x1800
SP=struct.unpack('<2048H',src[T:T+4096])
def hook(R=RE,st='playtest/states/en_town.st',off=0,cm=30):
    e=Emu(R); e.load(st); e.run(30,'down'); e.press('a',4,50); e.press('a',4,120); e.press('a',4,60)
    e.run(60,'down b'); e.run(60); e.w=lambda a:int(e.ram[a])|int(e.ram[a+1])<<8
    def p(a,v): e.ram[a]=v&255; e.ram[a+1]=v>>8
    e.p=p; p(0x10212,0); p(0x10260,off); p(0x10c3e+off,cm); p(0x10c2,4); e.run(120); return e
def land(e,n=14,k='a',w=80):
    im=[]; e.p(0xff6,0); e.p(0xf72,0xffff); e.run(150)
    for i in range(n): e.press(k,4,w); im.append(e.img())
    return im
if __name__=='__main__':
    print(SP[:40]); ids={}
    for i,v in enumerate(SP): ids.setdefault(v,2*i)
    im=[]
    e=hook(off=0,cm=45); im+=land(e,16); e.save('playtest/states/en_caught.st'); print(SP[0])
    e=hook(off=0xbea,cm=400); im+=land(e,20); print(SP[0xbea//2])
    sheet(im,6).save('tmp/a.png')
