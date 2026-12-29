import sys; sys.path.insert(0,'adapter'); from emu import *
R='build/out/Umi no Nushi Tsuri (English).sfc'
e=Emu(R); e.load('playtest/states/house.jp'); e.run(5)
print(bytes(e.rom[0x15*0:4]).hex(), bytes(e.rom[off] for off in range(0x35*0x8000,0x35*0x8000+16)).hex())
e.run(40,'left'); e.run(40,'down'); e.run(20); e.press('a',4,60)
e.watch('x',[0x82843b,0x828956,0xb58000]); e.flags.value|=32; e.L.gt_trace(b'tmp/tr.bin'); e.press('a',4,20); e.flags.value=0; e.L.gt_trace(None)
S=C.sizeof(Ev); d=open('tmp/tr.bin','rb').read(); n=len(d)//S; print(n)
rec=lambda i:Ev.from_buffer_copy(d[i*S:i*S+S])
last=None;cnt=0
for i in range(n):
    x=rec(i)
    if x.pc>>16==0xb5 or cnt: 
        cnt+=1
        if cnt<int(sys.argv[1]): print('%06X A%04X X%04X Y%04X S%04X D%04X DB%02X P%02X'%(x.pc,x.a,x.x,x.y,x.s,x.d,x.db,x.p))
