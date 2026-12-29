import sys; sys.path[:0]=['adapter','tmp']; from emu import *; from force import force; import lz
R='build/out/Umi no Nushi Tsuri (English).sfc'
e,i=force(R,0x818014,[]); v=e.vram.tobytes()[0x4000:0x5000]
r=open(R,'rb').read()
import struct
o=[m for m in range(0x8000,0x10000) if r[m]==0xa9 and r[m+3:m+5]==b'\x85\x3e' and r[m+5]==0xa9 and r[m+8:m+10]==b'\x85\x40' and r[m+6]>=0xc7]
for m in o: print(hex(m),hex(r[m+1]|r[m+2]<<8),hex(r[m+6]))
m=[x for x in o if x][0]
for m in o:
    a=r[m+6]<<16|r[m+1]|r[m+2]<<8
    d,n=lz.dec(r,a); 
    if len(d)==0x2000:
        bad=[k for k in range(0,0x1000,16) if d[k:k+16]!=v[k:k+16]]; print(hex(a),len(d),n,len(bad),[hex(b//16) for b in bad[:20]]); break
print(v[:64].hex(' ')); print(d[:64].hex(' '))
k=v.find(d[0x20:0x30]); print(hex(k))
e2,i=force('tmp/jp.sfc',0x818014,[]); v2=e2.vram.tobytes()[0x4000:0x5000]; d2,_=lz.dec(open('tmp/jp.sfc','rb').read(),0x89BBFF); print(v2[:64].hex(' ')); print(d2[:64].hex(' '))
