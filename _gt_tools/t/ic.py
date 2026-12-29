from fishlib import *; from go import go; from obj import sheet4
import lz
r=open('tmp/jp.sfc','rb').read()
d=bytes(lz.dec(r,0xB1995C)[0]); print(len(d))
def show(d,ts,w):
    rows=[]
    for k in range(0,len(ts),w):
        for y in range(8):
            s=''
            for t in ts[k:k+w]:
                b=d[t*32:t*32+32]
                for x in range(8):
                    q=7-x; s+='.123456789abcdef'[(b[2*y]>>q&1)|(b[2*y+1]>>q&1)<<1|(b[16+2*y]>>q&1)<<2|(b[17+2*y]>>q&1)<<3]
            rows.append(s)
    print('\n'.join(rows))
b=0x1D00//32; show(d,[b,b+1,b+2,b+3,b+16,b+17,b+18,b+19],4)
e=Emu(RE); e.load('playtest/states/en_town.st'); im=[]; go(e,"a R4 D4 .10 a .60",im)
v=e.vram.tobytes(); st=e.state()
print(st['regs'][5:16].hex(' '))
o=st['oam']; print([(o[4*i],o[4*i+1],hex(o[4*i+2]),hex(o[4*i+3])) for i in range(128) if o[4*i+1]<224])
for b in (0,0x800,0x1000,0x1800,0x2000):
    print(hex(b)); 
    for y in range(11,20): print(y,' '.join('%04x'%(v[b+(y*32+x)*2]|v[b+(y*32+x)*2+1]<<8) for x in range(3,14)))
im[-1].crop((20,80,150,170)).resize((780,540),0).save('tmp/z.png')
def find(t):
    k=v[0xc000+t*32:0xc000+t*32+32]; return r.find(k)
print('icon',[hex(find(t)) for t in (0x148,0x149,0x14a,0x14b,0x158,0x159,0x15a,0x15b,0x48,0x49,0x4a,0x58,0x59)])
import re
o=find(0x148)
if o>0:
    for base in (o-0x400,o,o+0x200,o+0x400,o+0x600):
        print(hex(base)); show(r[base:base+0x400],[0,1,2,3,16,17,18,19],4)
