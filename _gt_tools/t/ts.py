import sys; sys.path[:0]=['adapter']; import lz
from PIL import Image
def draw(d,fn,s=3):
    n=len(d)//16; W=16; im=Image.new('L',(W*8,(n+15)//16*8))
    for t in range(n):
        for y in range(8):
            a,b=d[t*16+2*y],d[t*16+2*y+1]
            for x in range(8): im.putpixel((t%16*8+x,t//16*8+y),((a>>(7-x)&1)|(b>>(7-x)&1)*2)*80)
    return im.resize((im.width*s,im.height*s),0)
r=open('tmp/jp.sfc','rb').read()
a=draw(lz.dec(r,0x909A71)[0],0,4); b=draw(lz.dec(r,0x89BBFF)[0],0,4)
o=Image.new('L',(a.width+b.width+10,max(a.height,b.height)),255); o.paste(a,(0,0)); o.paste(b,(a.width+10,0)); o.save('tmp/t.png'); print(o.size)
