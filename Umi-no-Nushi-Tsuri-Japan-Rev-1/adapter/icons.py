"""Chữ Nhật nằm trong ảnh nhỏ: biểu tượng đĩa ステレオ/モノラル và con dấu 大物 trong sổ câu cá."""
import lz
S3={'S':'.XXX...X..XXX..','T':'XXX.X..X..X..X.','E':'XXXX..XX.X..XXX','R':'XX.X.XXX.X.XX.X','O':'XXXX.XX.XX.XXXX','M':'X.XXXXXXXX.XX.X','N':'XX.X.XX.XX.XX.X'}
S3['S']='XXXX..XXX..XXXX'
def get(d,t,x,y):
    b=t*32+2*(y&7); s=7-(x&7); return (d[b]>>s&1)|(d[b+1]>>s&1)<<1|(d[b+16]>>s&1)<<2|(d[b+17]>>s&1)<<3
def put(d,t,x,y,v):
    b=t*32+2*(y&7); m=0x80>>(x&7)
    for k,o in enumerate((0,1,16,17)): d[b+o]=d[b+o]&~m|(m if v>>k&1 else 0)
def apply(rom,src,ui,sp,sites):
    d=bytearray(lz.dec(src,0x8F8ACD)[0])
    for r,c,s in ((2,3,'STEREO'),(3,0,'MONO')):
        T=lambda x,y:(r*2+(y>>3))*16+c*4+(x>>3)
        g=[[get(d,T(x,y),x,y) for x in range(32)] for y in range(16)]
        cols=[x for y in range(1,8) for x in range(32) if g[y][x] not in(1,15)]; x0,x1=min(cols),max(cols)
        for y in range(9,16):
            for x in range(32): g[y][x]=g[16-y][x]                 # the disc is symmetric: rebuild what the kana covered
        assert not any(15 in l for l in g)
        w=len(s)*4-1; X=(x0+x1+1-w+1)//2
        for k,ch in enumerate(s):
            for y in range(5):
                for x in range(3):
                    if S3[ch][y*3+x]=='X': g[10+y][X+4*k+x]=15
        for y in range(16):
            for x in range(32): put(d,T(x,y),x,y,g[y][x])
    a=sp.big(lz.enc(bytes(d))); n=0; i=-1
    while (i:=src.find(bytes.fromhex('cd8a8f'),i+1))>=0: rom[i:i+3]=bytes([a&255,a>>8&255,a>>16]); n+=1
    for lo,bk in sites(0x8F8ACD): rom[lo+1:lo+3]=bytes([a&255,a>>8&255]); rom[bk+1]=a>>16; n+=1
    assert n==2,n
    d=bytearray(lz.dec(src,0xB1995C)[0]); t=0x1D00//32
    r=ui.raster('BIG',32); w=ui.adv('BIG')-1
    for y in range(1,15):
        for x in range(3,29):
            X=x-(32-w)//2; Y=y
            put(d,t+(y>>3)*16+(x>>3),x,y,12 if 0<=X<32 and r[Y][X]==2 else 9)
    import signs; signs.masthead(rom,d,sites,sp,src); signs.postmark(rom); signs.maptiles(rom,src,sp)
    a=sp.big(lz.enc(bytes(d))); q=sites(0xB1995C); assert q
    for lo,bk in q: rom[lo+1:lo+3]=bytes([a&255,a>>8&255]); rom[bk+1]=a>>16
