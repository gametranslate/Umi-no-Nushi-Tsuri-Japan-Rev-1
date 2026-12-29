import sys; sys.path[:0]=['adapter','tmp']; import lz; from PIL import Image,ImageDraw
r=open('tmp/jp.sfc','rb').read()
def s4(d,bpp=4):
    z=bpp*8; n=len(d)//z; im=Image.new('L',(128,(n+15)//16*8))
    for t in range(n):
        b=d[t*z:t*z+z]
        for y in range(8):
            for x in range(8):
                q=7-x; c=(b[2*y]>>q&1)|(b[2*y+1]>>q&1)<<1
                if bpp==4: c|=(b[16+2*y]>>q&1)<<2|(b[17+2*y]>>q&1)<<3
                im.putpixel((t%16*8+x,t//16*8+y),c*(16 if bpp==4 else 80))
    return im
L=[0x8f80a9,0x8f853f,0x908e47,0x909ee3,0x90e225,0x90f270,0x938ced,0x9582a7,0x97a0da,0x97a70a,0xb08ebb,0xb1fdcd,0xb28693,0xb28e40,0xb29681,0xb2a333,0xb08092,0xb4982e,0xb49aa6]
o=Image.new('RGB',(1560,1300),(90,0,90)); x=y=0; mh=0; dr=ImageDraw.Draw(o)
for a in L:
    im=s4(lz.dec(r,a)[0]); im=im.resize((256,im.height*2),0)
    if y+im.height+12>1300: x+=260; y=0
    dr.text((x,y),hex(a),fill=(255,255,0)); o.paste(im,(x,y+12)); y+=im.height+16
o.save('tmp/z.png')
