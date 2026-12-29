import sys; sys.path[:0]=['adapter','tmp']; import lz; from PIL import Image
r=open('tmp/jp.sfc','rb').read(); S={}
import re
for o in range(0,0x30000):
    if r[o]==0xa9 and r[o+3]==0x85 and r[o+4]==0x3e:
        for q in range(o+5,o+14):
            if r[q]==0xa9 and r[q+3]==0x85 and r[q+4]==0x40 and r[q+2]==0:
                a=r[q+1]<<16|r[o+1]|r[o+2]<<8
                if 0x80<=r[q+1]<0xc0 and a&0x8000:
                    try: d,n=lz.dec(r,a)
                    except Exception: continue
                    if len(d)>=0x400 and len(d)%16==0: S[a]=(len(d),n)
print(len(S)); 
for a in sorted(S): print(hex(a),hex(S[a][0]),S[a][1],end='; ')
