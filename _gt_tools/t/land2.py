import sys; sys.path[:0]=['adapter','tmp']; from emu import *
R='build/out/Umi no Nushi Tsuri (English).sfc'
def catch(fish,cm,n=14,st='en_fight.st',R=R,keys='a'):
    """fish = index 0.., returns pictures"""
    e=Emu(R); e.load('playtest/states/'+st); im=[]
    w=lambda a:int(e.ram[a])|int(e.ram[a+1])<<8
    def p(a,v): e.ram[a]=v&255; e.ram[a+1]=v>>8
    i=w(0x10212); p(0x10260+i,fish*2); p(0x10c3e+fish*2,cm); p(0x1cda,fish+1)
    p(0xff6,0); p(0xf72,0xffff); e.run(150)
    for i in range(n): e.press(keys,4,80); im.append(e.img())
    return e,im
if __name__=='__main__':
    im=[]
    e,i=catch(3,55,17); im+=i
    e.save('playtest/states/en_caught.st'); w=lambda a:int(e.ram[a])|int(e.ram[a+1])<<8
    print(w(0x10c2),w(0x141a))
    e,i=catch(0,20,7); im+=i
    sheet(im,6).save('tmp/a.png')
