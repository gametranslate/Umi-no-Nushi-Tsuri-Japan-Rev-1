"""Màn tiêu đề: nhãn はじめる -> "Start" (cùng kiểu nét trắng bo tròn) + dòng URL trên lớp BG2 riêng."""
from PIL import Image,ImageDraw
import lz
URL='https://gametranslate.us'
S=8
def strokes(w=64,h=16,width=2.5):
    im=Image.new('L',(w*S,h*S),0); d=ImageDraw.Draw(im)
    def line(p,wd=width):
        q=[(x*S,y*S) for x,y in p]; r=wd*S/2
        d.line(q,fill=255,width=int(wd*S),joint='curve')
        for x,y in q: d.ellipse((x-r,y-r,x+r,y+r),fill=255)
    def arc(cx,cy,rx,ry,a0,a1):
        import math
        n=24; line([(cx+rx*math.cos(math.radians(a0+(a1-a0)*k/n)),cy+ry*math.sin(math.radians(a0+(a1-a0)*k/n))) for k in range(n+1)])
    x=4.5                                                   # S
    arc(x+4,5,3.7,2.9,-35,-270); arc(x+4,10.9,3.9,3.0,-90,145)
    x=16.5; line([(x+3,3.6),(x+3,11.4)]); arc(x+5.6,11.2,2.6,2.7,180,75); line([(x+.4,6.6),(x+6.4,6.6)])   # t
    x=25.5; arc(x+4,10.1,3.3,3.7,0,360); line([(x+7.4,6.5),(x+7.4,13.8)])                                    # a
    x=37; line([(x+1.6,6.5),(x+1.6,13.8)]); arc(x+5.2,10.2,3.6,3.7,180,285)                                 # r
    x=45.5; line([(x+3,3.6),(x+3,11.4)]); arc(x+5.6,11.2,2.6,2.7,180,75); line([(x+.4,6.6),(x+6.4,6.6)])   # t
    im=im.resize((w,h),Image.BOX); bb=im.point(lambda v:255 if v>=128 else 0).getbbox()
    o=Image.new('L',(w,h),0); o.paste(im,((w-(bb[2]-bb[0]))//2-bb[0],0)); return o.point(lambda v:1 if v>=128 else 0)
def t4(px):
    b=bytearray(32)
    for y in range(8):
        for x in range(8):
            for k in range(4):
                if px(x,y)>>k&1: b[(0 if k<2 else 16)+2*y+(k&1)]|=0x80>>x
    return bytes(b)
def apply(rom,src,ui,sp):
    d=bytearray(lz.dec(src,0x8F964F)[0]); im=strokes()
    for n,t in enumerate((0xa0,0xc0,0xe0,0xe2)):
        for q in range(4):
            ox,oy=n*16+(q&1)*8,(q>>1)*8; a=0x8000+(t+(q&1)+(q>>1)*16)*32
            d[a:a+32]=t4(lambda x,y:im.getpixel((ox+x,oy+y)))
    a=sp.big(lz.enc(bytes(d))); assert rom[0x8102:0x8107]==b'\xa9\x4f\x96\x85\x3e' and rom[0x8107]==0xa9
    rom[0x8103:0x8105]=bytes([a&255,a>>8&255]); rom[0x8108]=a>>16
    # URL: tiles + map row for BG2
    w=ui.adv(URL); nt=(w+8)//8+1; x0=(256-(w-1))//2; c0=x0//8; r=ui.raster(URL,nt*8+16)
    def px(X,Y):
        X-=x0%8
        if not 0<=X<nt*8+16: return 0
        v=r[Y][X]; return 1 if v==2 else 2 if v==3 else 0
    T=b'\0'*32+b''.join(t4(lambda x,y:px(k*8+x,row*8+y)) for row in (0,1) for k in range(nt+1))
    M=bytearray(0x800)
    for row in (0,1):
        for k in range(nt+1):
            o=((23+row)*32+c0+k)*2; v=0x2000|3<<10|(1+row*(nt+1)+k); M[o]=v&255; M[o+1]=v>>8
    ta=sp.add(T); ma=sp.add(bytes(M))
    p=0x30000+0xe9b8-0x8000+48*2; assert rom[p:p+6].hex()=='00004c0f4c0f',rom[p:p+6].hex()
    rom[p+2:p+6]=b'\xff\x7f\0\0'
    return ta,len(T),ma
