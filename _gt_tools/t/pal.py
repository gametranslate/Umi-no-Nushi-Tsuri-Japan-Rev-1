import sys; sys.path[:0]=['tmp','adapter']
from emu import *
def pals(e):
    c=e.state()['cgram']; v=[c[2*i]|c[2*i+1]<<8 for i in range(256)]
    v2=[int.from_bytes(c[2*i:2*i+2],'little') for i in range(256)]
    for p in range(0,8): print(p,' '.join('%04x'%x for x in v[p*4:p*4+4]),end=' | ')
    r=e.state()['regs']; print('\nregs',r[:0x34].hex(' '))
if __name__=='__main__':
    from fishlib import *
    e=hook(off=0,cm=45); e.p(0xff6,0); e.p(0xf72,0xffff); e.run(250); pals(e)
    e=hook(R='tmp/jp.sfc',st='playtest/states/house.jp',off=0,cm=45) if 0 else e
