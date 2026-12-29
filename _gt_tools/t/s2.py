from strs import *
import struct
B=0x30000
w=lambda a: struct.unpack_from('<H',r,B+a-0x8000)[0]
T=[w(a) for a in range(0x9b25,0xa0b2,2)]
print(len(T),'%04X %04X'%(min(T),max(T)), sum(T[i]>T[i+1] for i in range(len(T)-1)))
S=strs(B+0x20b2,B+0x7690)
st={s-B+0x8000:i for i,(s,e) in enumerate(S)}
bad=[(i,'%04X'%t) for i,t in enumerate(T) if t not in st]; print('ptr not at start',len(bad),bad[:20])
unref=[a for a in st if a not in T]; print('unref',len(unref))
for a in unref[:60]: 
    s,e=S[st[a]]; print('%04X'%a,dec(r,s,e)[:80])
print('%04X'%(S[-1][0]-B+0x8000))
