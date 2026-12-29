import sys; sys.path[:0]=['adapter','tmp']; from emu import *
def sheet4(v,base,cg,pal=0,n=512):
    im=Image.new('RGB',(16*8,n//16*8))
    for t in range(n):
        d=v[base+t*32:base+t*32+32]
        for y in range(8):
            for x in range(8):
                s=7-x; c=(d[2*y]>>s&1)|(d[2*y+1]>>s&1)<<1|(d[16+2*y]>>s&1)<<2|(d[17+2*y]>>s&1)<<3
                w=cg[2*(pal*16+c)]|cg[2*(pal*16+c)+1]<<8
                im.putpixel((t%16*8+x,t//16*8+y),(255,0,255) if c==0 else ((w&31)*8,(w>>5&31)*8,(w>>10&31)*8))
    return im
if __name__=='__main__':
    e=Emu('tmp/jp.sfc'); e.run(1000); v=e.vram.tobytes(); cg=e.state()['cgram']
    ims=[sheet4(v,0xc000,cg,8+p).resize((384,768),0) for p in (0,1,2)]
    o=Image.new('RGB',(1170,768)); [o.paste(i,(390*k,0)) for k,i in enumerate(ims)]; o.save('tmp/a.png')
    print([hex(t) for t in range(512) if not any(v[0xc000+t*32:0xc000+t*32+32])]); print([hex(cg[2*(128+i)]|cg[2*(128+i)+1]<<8) for i in range(48)])
