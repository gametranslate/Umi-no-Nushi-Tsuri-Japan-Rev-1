"""Nhãn Nhật vẽ sẵn trong cảnh (chủ dự án yêu cầu dịch 22/12): đầu báo つり新聞, dấu bưu điện 遊, biển 宿/釣/魚 và cờ 氷 ở bến."""
import struct,lz
from icons import get,put
# ---------- chữ khối cho đầu báo: nét 3 px như 新聞, ruột màu D, viền 1 px màu 1, nền giữ màu E của tấm biển ----------
def bars(w,*r):
    g=[[0]*w for _ in range(16)]
    for x0,y0,x1,y1 in r:
        for y in range(y0,y1):
            for x in range(x0,x1): g[y][x]=1
    return g
def cut(g,*p):
    for x,y in p: g[y][x]=0
    return g
def glyph(c):
    if c=='F': return bars(7,(0,0,3,16),(0,0,7,3),(0,6,6,9))
    if c=='I': return bars(3,(0,0,3,16))
    if c=='S': return cut(bars(8,(0,0,8,3),(0,0,3,9),(0,6,8,9),(5,6,8,16),(0,13,8,16)),(0,0),(7,15),(0,8),(7,6))
    if c=='H': return bars(8,(0,0,3,16),(5,0,8,16),(0,6,8,9))
    if c=='N':
        g=bars(9,(0,0,3,16),(6,0,9,16))
        for y in range(16):
            a=1+y*6//16+(1 if y>7 else 0)
            for x in range(a,min(9,a+3)): g[y][x]=1
        return g
    if c=='G': return cut(bars(8,(0,0,3,16),(0,0,8,3),(0,13,8,16),(5,7,8,16),(4,7,8,10)),(0,0),(0,15),(7,15))
    if c=='E': return bars(7,(0,0,3,16),(0,0,7,3),(0,6,6,9),(0,13,7,16))
    if c=='W': return cut(bars(11,(0,0,3,16),(8,0,11,16),(4,4,7,16),(0,13,11,16)),(0,15),(10,15),(5,15),(5,14))
def masthead(rom,d,sites,sp,src):
    """tấm biển 15x4 ô; chữ 18 px gồm viền, nằm trọn trong 13x3 ô = đúng 39 ô chữ Nhật cũ"""
    m=bytearray(lz.dec(src,0xB1F010)[0]); w=lambda i:m[2*i]|m[2*i+1]<<8; s=next(i for i in range(1024) if w(i)==0x0fe0)-1; y0=s>>5; x0=s&31
    cells=[(y,x) for y in range(y0,y0+4) for x in range(x0,x0+15)]; old=sorted({w(y*32+x)&1023 for y,x in cells}-{0x3ff}); assert len(old)==39,(len(old),x0,y0)
    for c in (0xB1EB3F,0xB1EED9,0xB1E9B6,0xB1E8A8,0xB1EDB3,0xB1F210,0xB1F40A,0xB1F5E5,0xB1F7D2,0xB1F961,0xB1FB45,0xB1FC5C):
        q=lz.dec(src,c)[0]; assert not any((q[2*i]|q[2*i+1]<<8)&1023 in old for i in range(1024)),hex(c)
    W=104; I=[[14]*W for _ in range(24)]; T='FISHING NEWS'; gap=1; tw=sum(6 if c==' ' else len(glyph(c)[0])+gap for c in T)-gap; X=(W-tw)//2; ink=set()
    for c in T:
        if c==' ': X+=6; continue
        g=glyph(c)
        for y in range(16):
            for x in range(len(g[0])):
                if g[y][x]: ink.add((X+x,y+1))
        X+=len(g[0])+gap
    for x,y in ink:
        for a in (-1,0,1):
            for b in (-1,0,1): I[y+b][x+a]=1
    for x,y in ink: I[y][x]=13
    for k,(ty,tx) in enumerate((a,b) for a in range(3) for b in range(13)):
        for y in range(8):
            for x in range(8): put(d,old[k]-0x300,x,y,I[ty*8+y][tx*8+x])
    for y,x in cells:
        r,c=y-y0-1,x-x0-1; v=0x0c00|(old[r*13+c] if r>=0 and 0<=c<13 else 0x3ff); m[2*(y*32+x)]=v&255; m[2*(y*32+x)+1]=v>>8
    a=sp.big(lz.enc(bytes(m))); q=sites(0xB1F010); assert q
    for lo,bk in q: rom[lo+1:lo+3]=bytes([a&255,a>>8&255]); rom[bk+1]=a>>16
def postmark(rom):
    """dấu bưu điện: 32x32 điểm 2bpp ở 89:BA00 (chưa nén). Xoá nét 遊, viết YUU; vòng tròn, ngày, YOU giữ nguyên"""
    def at(x,y):
        t=(x>>3)+(4 if y>=16 else 0)+(16 if y&8 else 0); return 0x4ba00+t*16+2*(y&7),0x80>>(x&7)
    def st(x,y,on):
        o,b=at(x,y); assert rom[o]&b; rom[o+1]=rom[o+1]|b if on else rom[o+1]&~b          # 1 = trong suốt, 3 = mực
    for y in range(3,14):
        for x in range(11 if y==3 else 9,23): st(x,y,0)
    L={'Y':['X...X','X...X','.X.X.','.X.X.','..X..','..X..','..X..'],'U':['X..X']*6+['.XX.']}; x=9
    for c in 'YUU':
        for y,r in enumerate(L[c]):
            for i,p in enumerate(r):
                if p=='X': st(x+i,5+y,1)
        x+=len(L[c][0])+1
# ---------- biển hiệu trên bản đồ bến cảng (bộ ô 91:856B, dùng ở 3 bản đồ) ----------
G3={'I':['X']*7,'n':['...','...','XX.','X.X','X.X','X.X','X.X'],'B':['XX.','X.X','X.X','XX.','X.X','X.X','XX.'],'a':['...','...','XX.','..X','XXX','X.X','XXX'],
    'i':['X','.','X','X','X','X','X'],'t':['X.','X.','XX','X.','X.','X.','XX'],'F':['XXX','X..','X..','XX.','X..','X..','X..'],'s':['..','..','XX','X.','XX','.X','XX'],'h':['X..','X..','XX.','X.X','X.X','X.X','X.X']}
def maptiles(rom,src,sp):
    d=bytearray(lz.dec(src,0x91856B)[0]); T=lambda n:n-0x20                       # ô VRAM n -> ô trong khối
    def px(n,x,y,v): put(d,T(n+(x>>3)+(11 if y>=8 else 0)),x,y&7,v)
    for n,s in ((0x115,'Inn'),(0x119,'Bait'),(0x117,'Fish')):
        for y in range(2,15):
            for x in range(2,14): px(n,x,y,1)                                      # mặt biển đen phẳng, khung vàng giữ nguyên
        w=sum(len(G3[c][0])+1 for c in s)-1; x=2+(12-w+1)//2
        for c in s:
            for y,r in enumerate(G3[c]):
                for i,p in enumerate(r):
                    if p=='X': px(n,x+i,5+y,15)
            x+=len(G3[c][0])+1
    def ice(x,y,v): put(d,T(0x11d if y<8 else 0x128),x,y&7,v)
    for y in range(5,11):
        for x in range(8): ice(x,y,15)
    for x,v in enumerate((14,15,14,15,15,15,15,15)): ice(x,11,v)
    x=0
    for c in (['X']*5,['XX','X.','X.','X.','XX'],['XX','X.','XX','X.','XX']):
        for y,r in enumerate(c):
            for i,p in enumerate(r):
                if p=='X': ice(x+i,6+y,13)
        x+=len(c[0])+1
    a=sp.big(lz.enc(bytes(d))); n=0
    for k in range(9):
        o=0x18fa+8*k
        if rom[o:o+3]==b'\x6b\x85\x91': rom[o:o+3]=bytes([a&255,a>>8&255,a>>16]); n+=1
    assert n==3,n
