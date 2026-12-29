import sys; sys.path[:0]=['adapter','tmp']; from emu import *; from force import force
for R in ['tmp/jp.sfc','build/out/Umi no Nushi Tsuri (English).sfc']:
    e,i=force(R,0x81800C,[],st='playtest/states/fishes.jp')
    for k in range(113): e.ram[0x1944+2*k]=80;e.ram[0x1a24+2*k]=12
    e.press('a',4,90); 
    v=e.vram.tobytes(); 
    for b in range(0,0x10000,0x800):
        w=[v[b+2*k]|v[b+2*k+1]<<8 for k in range(1024)]
        for y in (12,):
            r=w[y*32:y*32+32]
            if any(0x2800<=x<0x2a00 for x in r): print(hex(b),' '.join('%04x'%x for x in r))
    o=e.state()['oam']; print([tuple(o[4*i:4*i+4]) for i in range(128) if o[4*i+1]<224][:8])
    for b in range(0,0x10000,2):
        x=v[b]|v[b+1]<<8
        if 0x28e0<=x<0x2980 or 0x2c00<=x&0xfff0==0x2910:
            y=[v[b+2*k]|v[b+2*k+1]<<8 for k in range(12)]
            if sum(0x2880<=q<0x2980 for q in y)>=4: print(hex(b),' '.join('%04x'%q for q in y)); break
