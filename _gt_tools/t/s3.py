from strs import *
import struct
B=0x30000
w=lambda a: struct.unpack_from('<H',r,B+a-0x8000)[0]
def tab(base,stride,ptr,first,end):
    n=(first-base)//stride; rem=(first-base)%stride
    print('T%04X n=%d rem=%d'%(base,n,rem),end=': ')
    ss={s-B+0x8000:(s,e) for s,e in strs(B+first-0x8000,B+end-0x8000)}
    seen=set()
    for i in range(n):
        p=w(base+i*stride+ptr); 
        if p in ss: print('%X=%s'%(i,dec(r,*ss[p])),end=' '); seen.add(p)
        else: print('%X=?%04X'%(i,p),end=' ')
    print('\n   unref:',[('%04X'%k,dec(r,*v)) for k,v in ss.items() if k not in seen])
tab(0x8018+2,14,9,0x838a,0x853b)
tab(0x853b,15,8,0x86ce,0x878a)
tab(0x878a,13,11-1,0x88c2,0x8996)
tab(0x8996,13+1,10,0x8ace,0x8c01)
tab(0x8c01,8,5,0x8c61,0x8ca3)
tab(0x8ca3,7,3,0x8d4b,0x8e12)
tab(0x8e12,10,6,0x8f3e,0x902b)
print(r[B+0x8a0:B+0x8c6].hex(' '),'|',r[B+0x996:B+0x9d0].hex(' '),'|', r[B+0x9b25-0x8000-40:B+0x9b25-0x8000].hex(' '))
print(dec(r,B+0x8f3e-0x8000,B+0x902b-0x8000))
