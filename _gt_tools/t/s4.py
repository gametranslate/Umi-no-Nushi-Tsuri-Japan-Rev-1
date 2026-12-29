from strs import *
import struct
B=0x30000
W=lambda a: struct.unpack_from('<H',r,B+a-0x8000)[0]
def find(first,end,lo,hi):
    ss={s-B+0x8000:dec(r,s,e) for s,e in strs(B+first-0x8000,B+end-0x8000)}
    hits=[(a,W(a)) for a in range(lo,hi) if W(a) in ss]
    import collections
    d=collections.Counter()
    pos={a for a,_ in hits}
    for a,_ in hits:
        for st in range(4,24):
            if a+st in pos: d[st]+=1
    st=d.most_common(1)[0][0]
    c=collections.Counter(a%st for a,_ in hits); ph=c.most_common(1)[0][0]
    good=[(a,v) for a,v in hits if a%st==ph]
    miss=[ (hex(k),v) for k,v in ss.items() if k not in {v for _,v in good}]
    print('%04X-%04X stride %d first %04X count %d/%d strings miss %s'%(lo,hi,st,good[0][0],len(good),len(ss),miss[:6]))
    gaps=[hex(good[i][0]) for i in range(1,len(good)) if good[i][0]-good[i-1][0]!=st]; print('gaps',gaps)
for f,e,l,h in ((0x838a,0x853b,0x8018,0x838a),(0x86ce,0x878a,0x853b,0x86ce),(0x88c2,0x8996,0x878a,0x88c2),(0x8ace,0x8c01,0x8996,0x8ace),(0x8c61,0x8ca3,0x8c01,0x8c61),(0x8d4b,0x8e12,0x8ca3,0x8d4b),(0x8f3e,0x902b,0x8e12,0x8f3e)): find(f,e,l,h)
T=[W(a) for a in range(0x9b25,0xa0b2,2)]
print(sorted(T)[-5:], [hex(x) for x in T[-4:]])
# order dump of T0
st=sorted(set(T))
# show regions between consecutive T
f=open('tmp/t0.txt','w')
for i,t in enumerate(T):
    nx=[x for x in st if x>t]; e=nx[0] if nx else t+200
    f.write('%d %04X %s\n'%(i,t,dec(r,B+t-0x8000,B+e-0x8000)))
f.close()
print(dec(r,B+0x6667,B+0x7690))
