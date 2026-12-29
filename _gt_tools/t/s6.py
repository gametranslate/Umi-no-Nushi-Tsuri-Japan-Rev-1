from strs import *
import struct
B=0x38000
W=lambda a: struct.unpack_from('<H',r,B+a-0x8000)[0]
ss={s-B+0x8000:(s,e) for s,e in strs(B+0x5108,B+0x76e8)}
hits=[a for a in range(0x8000,0xd108) if W(a) in ss and W(a+2) in ss and W(a+4) in ss and W(a+6) in ss]
print(len(ss),len(hits),['%04X'%a for a in hits[:5]],{hits[i+1]-hits[i] for i in range(len(hits)-1)},'%04X'%hits[-1])
ref={W(a+k) for a in hits for k in (0,2,4,6)}
print([dec(r,*v) for k,v in ss.items() if k not in ref][:10])
ln=[]
for a in hits: print('%04X'%a,r[B+a-0x8000-12:B+a-0x8000].hex(' ') if a==hits[0] else '',dec(r,*ss[W(a)]),'~',dec(r,*ss[W(a+2)]),'~',dec(r,*ss[W(a+6)]),end=' ; ')
print()
print([hex(W(0x8000+2*i)) for i in range(12)])
# tilemap/char usage outside: look for the fish name strings used elsewhere: count bank refs
