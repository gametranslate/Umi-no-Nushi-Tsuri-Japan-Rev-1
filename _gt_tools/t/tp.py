import sys; sys.path[:0]=['adapter','tmp']; from emu import *
e=Emu('tmp/jp.sfc'); e.run(1000); v=e.vram.tobytes(); cg=e.state()['cgram']
c=[cg[2*i]|cg[2*i+1]<<8 for i in range(64)]
for p in range(16): print(p,['%04x'%x for x in c[4*p:4*p+4]])
m=[v[2*i]|v[2*i+1]<<8 for i in range(0x800)]
from collections import Counter
print(Counter((x>>10&7) for x in m[:0x400]),Counter((x>>10&7) for x in m[0x400:]),hex(max(x&0x3ff for x in m)))
used=Counter()
for x in m[:0x400]:
    t=x&0x3ff;p=x>>10&7;d=v[0x4000+t*32:0x4000+t*32+32]
    for y in range(8):
        for s in range(8): used[p*16+((d[2*y]>>s&1)|(d[2*y+1]>>s&1)<<1|(d[16+2*y]>>s&1)<<2|(d[17+2*y]>>s&1)<<3)]+=1
print('unused idx',[i for i in range(32) if not used[i]]); print([hex(k) for k in range(0,0x10000,0x100) if not any(v[k:k+0x100])])
