from fishlib import *; from go import go; import lz
e=Emu(RE); e.load('playtest/states/en_town.st'); im=[]; go(e,"a R4 D4 .10 a .60",im); v=e.vram.tobytes()
T=[0x158,0x159,0x15a,0x15b]; ks=[v[0xc000+t*32:0xc000+t*32+32] for t in T]; print([k.hex()[:40] for k in ks]); k=next(x for x in ks if any(x))
import re
for bank in range(0x80,0xb8): pass
hits=[]
for o in range(0,0x1f0000):
    # candidate header: size multiple of 32, <=0x4000
    n=src[o]|src[o+1]<<8
    if n and n%32==0 and n<=0x4000:
        a=((o>>15)|0x80)<<16|0x8000|(o&0x7fff)
        try: d,c=lz.dec(src,a)
        except Exception: continue
        if k in bytes(d): hits.append((hex(a),hex(n),hex(bytes(d).find(k)))); print(hits[-1],flush=True)
