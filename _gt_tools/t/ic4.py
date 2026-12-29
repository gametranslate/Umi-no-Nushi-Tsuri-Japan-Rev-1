import sys; sys.path[:0]=['adapter','tmp']
from fishlib import *; from go import go; from obj import sheet4; import lz

d=bytes(lz.dec(src,0x8F8ACD)[0]); ims=[sheet4(d,0,cg,p,n=len(d)//32).resize((512,len(d)//512*4*8),0) for p in (8+6,8+4,8+5)]
o=Image.new('RGB',(1560,max(i.height for i in ims))); [o.paste(i,(520*k,0)) for k,i in enumerate(ims)]; o.save('tmp/z.png'); print(o.size)
def show(d,ts,w):
    for k in range(0,len(ts),w):
        for y in range(8):
            s=''
            for t in ts[k:k+w]:
                b=d[t*32:t*32+32]
                for x in range(8):
                    q=7-x; s+='.123456789abcdef'[(b[2*y]>>q&1)|(b[2*y+1]>>q&1)<<1|(b[16+2*y]>>q&1)<<2|(b[17+2*y]>>q&1)<<3]
            print(s)
t=0xb80//32; b=t&~3
show(d,[t-16+k for k in range(8)]+[t+k for k in range(8)],8)
