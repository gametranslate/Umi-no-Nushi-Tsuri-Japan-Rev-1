import sys; sys.path[:0]=['adapter','tmp']; from emu import *
def go(R):
    d=bytearray(open(R,'rb').read()); d[0x449]=0x22; d[0x44a:0x44d]=bytes([0x14,0x80,0x81]); open('tmp/force.sfc','wb').write(d)
    e=Emu('tmp/force.sfc'); e.load('playtest/states/house.jp'); e.run(5); e.ram[0x141a]=10
    e.watch('x',[0x809451,0x809498,0x80946e]); e.watch('w',[(0x2100,0x2100),(0x420b,0x420b)]) 
    for f in range(40):
        e.run(1)
        for x in e.events(): print(f,'%06X A%04X'%(x[3],x[5]),x[:3],end=' | ')
    print()
go('tmp/jp.sfc'); go('build/out/Umi no Nushi Tsuri (English).sfc')
