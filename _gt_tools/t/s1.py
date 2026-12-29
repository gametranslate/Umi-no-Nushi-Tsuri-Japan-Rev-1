from strs import *
for (a,b) in ((0x3a080>>0,0),):pass
print(dec(r,0x32000,0x32290)[-300:]); print(r[0x32000:0x32040].hex(' ')); print(dec(r,0x37640,0x376c0)); print(r[0x30000:0x30080].hex(' '))
# tables of words in bank06: values within 8000-FFFF increasing
import struct
for bank in (6,7):
    b=r[bank<<15:(bank+1)<<15]; i=0
    while i<0x7ffe:
        n=0;p=None
        while i+n*2<0x7ffe:
            v=struct.unpack_from('<H',b,i+n*2)[0]
            if v<0x8000 or (p is not None and not(0<=v-p<0x300)): break
            p=v;n+=1
        if n>=6: print('%02X:%04X n=%d %04X..%04X'%(bank,0x8000+i,n,struct.unpack_from('<H',b,i)[0],p)); i+=n*2
        else: i+=1
