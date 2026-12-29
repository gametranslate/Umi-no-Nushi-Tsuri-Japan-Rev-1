"""Nhãn tile, tilemap, palette, vị trí chữ các màn menu."""
import struct,json,os
import lz
FJ=json.load(open('fonts/FE5/font.json')); G={chr(int(g['code'],16)):g for g in FJ['glyphs'] if 0x20<=int(g['code'],16)<0x7f}
def adv(s): return sum(G[c]['advance'] for c in s)
YEN=["00000000","00000000","00000000","22000220","22300223","02202233","02222330","00222300","22222222","03223333","22222222","03223333","00230000","00000000","00000000","00000000"]
def raster(s,w):
    """16 rows x w of 0/2/3"""
    a=[[0]*w for _ in range(16)]; x=0
    for c in s:
        if c=='¥': rows=YEN; ad=8
        else: rows=G[c]['rows']; ad=G[c]['advance']
        for y in range(16):
            for k in range(min(16,len(rows[y]))):
                p=rows[y][k]
                if p in '23' and x+k<w:
                    if p=='2' or a[y][x+k]!=2: a[y][x+k]=int(p)
        x+=ad
    return a
def tile(px): # 8x8 values 0..3 -> 2bpp
    b=bytearray()
    for r in px:
        p0=p1=0
        for v in r: p0=p0<<1|(v&1); p1=p1<<1|(v>>1)
        b+=bytes([p0,p1])
    return b
def label(s,nt,center=False,shadow=True,bg=1,dx=0,strict=True):
    """-> (upper tiles, lower tiles) nt tiles wide; colours bg=1, white=3, shadow=2"""
    w=nt*8; n=adv(s) if '¥' not in s else 8
    if strict: assert n-1<=w,(s,n,w)
    a=raster(s,w+16); off=((w-n+1)//2 if center else 0)+dx
    m=[[bg]*w for _ in range(16)]
    for y in range(16):
        for x in range(w):
            sx=x-off
            if 0<=sx<w+16:
                v=a[y][sx]
                if v==2: m[y][x]=3
                elif v==3 and shadow: m[y][x]=2
    T=[tile([m[y0+y][t*8:t*8+8] for y in range(8)]) for y0 in (0,8) for t in range(nt)]
    return T[:nt],T[nt:]
def put(buf,base,s,t,nt,stride=16,border=False,**k):
    """write label at tile t of a 2bpp tileset (16 tiles per row)"""
    u,l=label(s,nt,**k)
    for i in range(nt):
        a=base+(t+i)*16; b=a+stride*16
        old=bytes(buf[a:a+2]); buf[a:a+16]=u[i]; buf[b:b+16]=l[i]
        if border: buf[a:a+2]=old
P=lambda t,px=0:'[0B][%02X][%02X]'%(t+1,px+1)            # set pen: tile t of the text buffer, +px
def C(s,t,nt,): return P(t+(nt*8-adv(s))//2//8,(nt*8-adv(s))//2%8)+s   # centred in nt tiles
KEYS=["ABCDEFGHIJ","KLMNOPQRST","UVWXYZ.,'-","abcdefghij","klmnopqrst","uvwxyz!?& ","0123456789"]
BK=[["abcdefghij","klmnopqrst","uvwxyz.,'!","?\"-:;()&+/","          "],["ABCDEFGHIJ","KLMNOPQRST","UVWXYZ.,'!","?\"-:;()&+/","          "]]
TAGS="""Rabbitfish|Greenling|Sunrise P.|Barracuda|Red Rockfish|H. Mackerel|Conger Eel|Red Tilefish|Y. Tilefish|W. Tilefish|Webfoot Oct.|Grunt|Sp. Knifejaw|Whitemouth|St. Flounder|Knifejaw|Blackmouth|Wreckfish|Croaker|Brassy Chub|Dogtooth|Threadfin|Sardine|H. Filefish|Surfperch|F. Fusilier|Sn. Mackerel|Stinger|W. Trevally|M. Rockfish|Skipjack|B. Trevally||Flounder|Filefish|Skate|B. Wrasse|Amberjack|Yellow Bream|S. Puffer|Foxfish|Yellowfin|Alfonsino|Grass Puffer|Blue Marlin|Black Bream|Bluefin Tuna|Yg. Bluefin|Cuttlefish|Flathead|Gizzard Shad|Sardinella|Mackerel|Halfbeak|S. Mackerel|Mahi-Mahi|Striped Jack|Pomfret|M. Shrimp|Whiting|Pollock|Sea Bass|Flying Squid|S. Rockfish|Butterfish|Cutlassfish|L. Bigeye|C. Bream|R. Runner|Velvetfish|Boxfish|Sailfish|Goby||Ruby Snapper|Porcupine|L. Snapper|Swim. Crab|Kingfish|Halibut|Albacore|Parrotfish|Wakashi|Inada|Warasa|Yellowtail|Wrasse|Gurnard|Ina Mullet|Mullet|M. Flounder|Red Bream|Octopus|Grouper|P. Puffer|Sunfish|Lionfish|Gnomefish|Scad|Eye Bream|Dragonet|Blackfish|Barrelfish|Bigeye Tuna|B. Rockfish|Gt. Grouper|Spear Squid|Bullhead Sh.|Moray Eel|Tonguefish|Monkfish|Spare|Spare""".split('|')
def special():
    S={}
    cell=lambda i,c: P(i*2+(16-adv(c))//2//8,(16-adv(c))//2%8)+c if c!=' ' else ''
    allk=''.join(KEYS)
    S['T010']=C('End',0,4)+''.join(cell(2+i,c) for i,c in enumerate(allk[:46]))
    S['T011']=S['T012']=''.join(cell(i,c) for i,c in enumerate(allk[46:]))
    for n,k in ((75,0),(76,1),(77,0)):
        S['T%03d'%n]=cell(0,'?')+cell(1,'!')+C('Enter',4,4)+''.join(cell(4+i,c) for i,c in enumerate(''.join(BK[k])))
    return S
def bins():
    open('tmp/keys.bin','wb').write(''.join(KEYS).encode()+b'\0')
    open('tmp/board.bin','wb').write((''.join(BK[0])+''.join(BK[1])).encode()+b'\0')
    assert len(TAGS)==113,len(TAGS)
"""positions used by the master strings of the menu screens (kept out of the translation text)"""
FILE_REL=['Brother','Sister','Father','Mother']
def layout(M):
    """display strings of menu screens = translated words + pen positions"""
    t=lambda n:M['T%03d'%n][1]
    L={}
    w=t(3).split(' ',5)                                   # Brother Sister Father Mother Age ...
    L['T003']=''.join(P(4*i)+s for i,s in enumerate(w[:4]))+'[00]'+P(0,2)+'Age'+'[00]'+P(0)+'New Game'
    a,b=t(8).split(' ',1); L['T008']=C(a,3,8)+C(b,18,10)      # centred under the left and the right pair of panels
    L['T074']=C(t(74),0,12); L['T078']=C(t(78),0,4); L['T079']=C(t(79),0,4)
    y,n=t(9).split(' '); L['T009']=P(0)+y+P(4)+n
    c,r,k,d,h=t(13).split('|')
    L['T013']=P(0)+c+P(4)+r+P(8)+k+P(12)+d+P(16)+h
    ttl,cont=t(14).split('|')[:2]
    names=[t(i) for i in range(15,22)]
    L['T014']=C(ttl,0,10)+P(10)+cont+''.join(P(32+8*i)+n for i,n in enumerate(names))
    for i in range(15,22): L['T%03d'%i]=C(t(i),0,8)
    ctr=lambda s,l:P(32*l,16+(224-adv(s))//2)+s
    for i in (66,69): a=t(i).split('[n]'); L['T%03d'%i]='[n]'.join([ctr(a[0],0)]+a[1:])
    a=t(609).split('[n]'); assert len(a)==5,a; L['T609']='[n]'.join([ctr(a[0],0),a[1],a[2],ctr(a[3],3),ctr(a[4],0)])
    a,b,c=t(22).split(' '); L['T022']=P(0)+a+P(4)+b+P(8)+c       # ranking board
    for i in range(23,30): L['T%03d'%i]=C(t(i),0,16)
    return L
A6={0x84e0:'Home',0x8000:'Breakwater',0x8060:'Beach',0x8180:'Shore',0x81e0:'Inshore',0x8300:'Near Isle',0x8360:'Open Sea',0x8480:'Far Isle',0x8600:'Menu',0x8660:'Inn',0x8780:'Tackle',0x87e0:'Fish Shop',0x9680:'Cave',
 0x9800:'Bait',0x9860:'Lures',0x9980:'Flies',0x99e0:'Rods',0x9b00:'Sinkers',0x9b60:'Baskets',0x9c80:'Hooks',0x9ce0:'Floats',0x9e00:'Rigs',0x9e60:'Boat Rods',0x9f80:'Food',0x9fe0:'Items',0xa100:'Holds 10',0xa160:'Holds 20',0xa280:'Holds 40',0x8f00:'Bishi',
 0x8a80:'Float',0x8ae0:'Live Bait',0x8c00:'Lure',0x8c60:'Night',0x8d80:'Cast Out',0x8de0:'By Feel',0x8f60:'Wall',0x9080:'Sabiki',0x90e0:'Basket',0x9200:'Surf',0x9260:'Bishi',0x9380:'Squid',0x93e0:'Octopus',0x9500:'Boat',0x9560:'Trolling'}
A4=['Fish','Bait','Tackle','Eat','Items','Creel','Move','Lure','Rod','Sinker','Hook','Float','Basket','Rig',None,'Fly','Bait','Lure','Fly','Items','Lunch',None,'Net','Cooler','Fight','Eat','Feed','Flee']
def w16(b,o,v): b[o]=v&255; b[o+1]=v>>8
class Space:
    """free data space: banks C7..DF"""
    def __init__(s,rom): s.rom=rom; s.b=0xc7; s.p=0
    def add(s,d):
        if s.p+len(d)>0x8000: s.b+=1; s.p=0
        o=((s.b&0x7f)<<15)+s.p; s.rom[o:o+len(d)]=d; a=s.b<<16|0x8000|s.p; s.p+=len(d); return a
    def big(s,d):                                           # may run over a bank border (the unpacker follows)
        o=((s.b&0x7f)<<15)+s.p; s.rom[o:o+len(d)]=d; a=s.b<<16|0x8000|s.p; q=s.p+len(d); s.b+=q>>15; s.p=q&0x7fff; return a
class Map:
    def __init__(s,d): s.d=bytearray(d)
    def set(s,x,y,t,pg=0,attr=None):
        o=pg*0x800+(y*32+x)*2; v=s.d[o]|s.d[o+1]<<8; a=(v&0xfc00) if attr is None else attr; w16(s.d,o,a|t)
    def run(s,x,y,t0,n,pg=0,attr=None,lower=True):
        """n tiles from text tile t0; tiles advance inside 16-wide sheet rows (+0x20 per 16)"""
        for i in range(n):
            t=t0+i; base=(t0&~15); k=t-base; t=base+(k>>4)*0x20+(k&15)
            s.set(x+i,y,t,pg,attr); 
            if lower: s.set(x+i,y+1,t+16,pg,attr)
    def clr(s,x,y,n,pg=0,t=0):
        for i in range(n): s.set(x+i,y,t,pg); s.set(x+i,y+1,t,pg)
def digits(b,base,shadow):
    for i in range(10): put(b,base,str(i),2+i,1,shadow=shadow,dx=1)
    put(b,base,'¥',0x0c,1,shadow=shadow); put(b,base,'cm',0x0d,2,shadow=shadow,dx=2); put(b,base,'',0x0f,1)
def scales(f):
    """fish-size pictures: the grey body colour is now the letters' black shadow -> body drawn as white/navy scales, eye kept clear"""
    G_=[[0x20,0x21],[0x30,0x31]],[[0x22,0x23],[0x32,0x33]],[[0x24,0x25,0x26],[0x34,0x35,0x36]],[[0x27,0x28,0x29,0x2a,0x2b],[0x37,0x38,0x39,0x3a,0x3b]],[[0x2c,0x2d,0x2e,0x2f,0x40,0x41],[0x3c,0x3d,0x3e,0x3f,0x50,0x51]]
    for g in G_:
        W=len(g[0])*8; a=[[0]*W for _ in range(16)]
        for r in (0,1):
            for c,t in enumerate(g[r]):
                for y in range(8):
                    for x in range(8): a[r*8+y][c*8+x]=(f[t*16+2*y]>>(7-x)&1)|(f[t*16+2*y+1]>>(7-x)&1)<<1
        nb=lambda y,x:[(y+j,x+i) for j in(-1,0,1) for i in(-1,0,1) if (i or j) and 0<=y+j<16 and 0<=x+i<W]
        seen=set(); clear=set()
        for y in range(16):
            for x in range(W):
                if a[y][x]==3 and (y,x) not in seen:
                    q=[(y,x)]; seen.add((y,x))
                    for p in q:
                        for n in nb(*p):
                            if a[n[0]][n[1]]==3 and n not in seen: seen.add(n); q.append(n)
                    rim={n for p in q for n in nb(*p)}-set(q)
                    if len(q)<=4 and all(a[j][i]==2 for j,i in rim): clear|=rim          # the eye
        b=[[ (1 if (y,x) in clear or not (x+y)&1 else 3) if a[y][x]==2 else a[y][x] for x in range(W)] for y in range(16)]
        for r in (0,1):
            for c,t in enumerate(g[r]): f[t*16:t*16+16]=tile([b[r*8+y][c*8:c*8+8] for y in range(8)])
def apply(rom,src,M,en,off):
    o82=lambda a:0x10000+a-0x8000; o89=lambda a:0x48000+a-0x8000; o81=lambda a:0x8000+a-0x8000; o80=lambda a:a-0x8000
    sp=Space(rom)
    # ---------- 1. strips in bank 89 ----------
    for a,t in A6.items(): put(rom,o89(a),t,0,6,stride=12,border=True,center=True)
    put(rom,o89(0x8900),'Give',0,6,stride=12,border=True,center=True)
    for i,t in enumerate(A4):
        if t: put(rom,o89(src[0x4a8+2*i]|src[0x4a9+2*i]<<8),t,0,4)
    put(rom,o89(0xa880),'Hook',0,4)
    for a,t in ((0xb640,'ABC'),(0xb680,'abc'),(0xb6c0,'ABC')): put(rom,o89(a),t,0,4,shadow=False,center=True)
    # ---------- 2. tilesets ----------
    def reloc(cpu,data,sites):
        a=sp.add(lz.enc(bytes(data)))
        for lo,bk in sites:
            assert rom[lo]==0xa9 and rom[bk]==0xa9 and rom[lo+1]|rom[lo+2]<<8==cpu&0xffff and rom[bk+1]==cpu>>16,(hex(cpu),hex(lo),hex(bk))
            w16(rom,lo+1,a&0xffff); 
        for bk in {b for _,b in sites}: rom[bk+1]=a>>16
        return a
    import re
    def sites(cpu):
        """every  lda #lo / sta $3E / lda #bank / sta $40  loading this resource"""
        pat=bytes([0xa9,cpu&255,cpu>>8&255,0x85,0x3e,0xa9,cpu>>16,0,0x85,0x40])
        return [(m.start(),m.start()+5) for m in re.finditer(re.escape(pat),src[:0x30000])]
    d,_=lz.dec(src,0x909A71); f=bytearray(d)
    def common(b,sh):
        put(b,0,'Stamina',0x48,4,shadow=sh,strict=False); put(b,0,'Money',0x4c,4,shadow=sh)
        put(b,0,'Species',0x6c,4,shadow=sh,strict=False)
        for s,t in (('Stamina',0x46),('Species',0x47)): put(b,0,s,t,1,shadow=sh,dx=-32,strict=False)
        put(b,0,'Total',0x8c,4,shadow=sh)
        put(b,0,'Yes',0xca,2,shadow=sh,strict=False); put(b,0,'',0xcc,2); put(b,0,'No',0xce,2,shadow=sh)
    digits(f,0,True); common(f,True)
    scales(f)
    reloc(0x909A71,f,sites(0x909A71))
    d,_=lz.dec(src,0x89BBFF); q=bytearray(d); digits(q,0,False); common(q,False)
    put(q,0,'Name',0xa0,4,shadow=False,border=True,center=True); put(q,0,'Enter a name.',0xa4,8,shadow=False,border=True)
    put(q,0,':',0x20,1,shadow=False,dx=2); put(q,0,'%',0x26,2,shadow=False,dx=1); put(q,0,'-',0x28,2,shadow=False,center=True)
    for c,t in ((',',0x2a),('.',0x3a)): q[t*16:t*16+16]=label(c,1,shadow=False,center=True)[1][0]
    ar=[[(q[(t+c)*16+2*y]>>(7-x)&1)|(q[(t+c)*16+2*y+1]>>(7-x)&1)<<1 for c in (0,1) for x in range(8)] for t in (0x22,0x32) for y in range(8)]
    ar=[r[3:]+[1]*3 for r in ar]                             # name entry: arrow in the centre of its 24 px cell
    for k,t in enumerate((0xac,0xad,0xbc,0xbd)): q[t*16:t*16+16]=tile([ar[(k>>1)*8+y][(k&1)*8:(k&1)*8+8] for y in range(8)])
    for t in (0x21,0x31): q[t*16:t*16+16]=tile([[1]*8]*8)
    reloc(0x89BBFF,q,sites(0x89BBFF))
    # ---------- 3. field windows ----------
    def wset(a,x,y,t):
        o=o82(a)+8+2*(y*rom[o82(a)]+x); v=rom[o]|rom[o+1]<<8; w16(rom,o,(v&0xfc00)|t)
    for y in (0,1): wset(0xb8f9,5,2+y,0x146+16*y); wset(0xb8f9,5,6+y,0x147+16*y)
    for y in (0,1):
        for k,t in enumerate((0x1ca,0x1cb,0x100,0x100,0x100,0x100)): wset(0xc6f1,2+k,1+y,t+16*y if t!=0x100 else t)
        for k,t in enumerate((0x1ce,0x1cf,0x100,0x100,0x100,0x100)): wset(0xc6f1,2+k,3+y,t+16*y if t!=0x100 else t)
    # windows moved / widened by request (Human QA round 2)
    def cells(a,r0,r1):
        W=src[o82(a)]; return [[rom[o82(a)+8+2*(y*W+x)]|rom[o82(a)+9+2*(y*W+x)]<<8 for x in range(W)] for y in range(r0,r1)]
    def win(X,Y,rows):
        W=len(rows[0]); assert all(len(r)==W for r in rows); return sp.add(struct.pack('<4H%dH'%(W*len(rows)),W,len(rows),X,Y,*sum(rows,[])))
    BL=0x3d00; top=lambda n:[0x3d01]+[0x3d11]*(n-2)+[0x7d01]; bot=lambda n:[0xbd01]+[0xbd11]*(n-2)+[0xfd01]; mid=lambda n,b=():[0x3d10]+list(b)+[BL]*(n-2-len(b))+[0x7d10]
    def lea(a,old,new):                                     # lda #lo / sta $0E / lda #bank
        o=o82(a); assert rom[o:o+6]==bytes([0xa9,old&255,old>>8,0x85,0x0e,0xa9]) and rom[o+6]==0x82; w16(rom,o+1,new&0xffff); rom[o+6]=new>>16
    def rec(n,old,new):                                     # record used for closing the window
        o=o82(0xadfb)+10*n; assert rom[o]|rom[o+1]<<8==old and rom[o+2]==0x82; w16(rom,o,new&0xffff); rom[o+2]=new>>16
    # animal encounter menu: as tall as the status box
    R=cells(0xc641,0,7); a=win(17,2,R[:6]+[mid(12),mid(12)]+[R[6]]); lea(0x830e,0xc641,a); rec(0x25,0xc641,a)
    # Give: right edge on the right edge of the list below, same height as the status box, same place as its Yes / No box
    R=cells(0xcec5,0,7); a=win(19,2,[[R[0][0],0x3d11]+R[0][1:7]+[0x3d11,0x7d01],[R[1][0],BL]+R[1][1:7]+[BL,0x7d10]]+[mid(10,r[1:7]) for r in R[2:6]]+[mid(10),mid(10),bot(10)]); lea(0xa78a,0xcec5,a); rec(0x24,0xcec5,a)
    # Yes / No: 0 shops (over the menu box), 1 everywhere else: above the text box, 2 Give, 3 fish shop
    R=cells(0xc6f1,0,6); T=[r[2:4] for r in R[1:5]]; yn=lambda n:[mid(n,[BL]+t) for t in T]
    Y=[win(19,4,[top(9)]+yn(9)+[bot(9)]),win(4,16,[top(9)]+yn(9)+[bot(9)]),win(19,2,[top(10),mid(10)]+yn(10)+[mid(10),mid(10),bot(10)]),win(23,2,[top(6),mid(6)]+yn(6)+[mid(6),mid(6),bot(6)])]   # fish shop: beside the price box, up to the right edge of the text box, as tall as the status box
    o=0x35*0x8000+0x3fe0; rom[o:o+16]=b''.join(struct.pack('<HH',a&0xffff,a>>16) for a in Y)      # table YNWin at B5:BFE0
    # tackle shop, Food and Items: as wide as the menu box above; pictures (sprites, holes 0x144 in the box) below its two columns
    R=cells(0xc55d,0,11); W=lambda r,f:[r[0],f]+r[1:9]+[f,r[9]]; a=win(17,11,[W(R[0],0x3d11),W(R[1],BL)]+[[r[0]]+[0x3d44]*4+[BL]+[0x3d44]*4+[BL,r[9]] for r in R[2:10]]+[bot(12)])
    for q in (0x90ef,0x91ea):
        o=o82(q); assert rom[o:o+3]==bytes([0xa2,0x5d,0xc5]) and rom[o+3:o+6]==bytes([0xa9,0xe3,0]) and rom[o+6:o+9]==bytes([0x54,0,0x82])
        w16(rom,o+1,a&0xffff); w16(rom,o+4,7+2*12*11); rom[o+8]=a>>16
    for n in (0x20,0x22): rec(n,0xc55d,a)
    o=o82(0x92ed)
    for k in range(8):
        assert rom[o+2*k]==(0xa0,0xc0)[k>>2]; rom[o+2*k]=(0x90,0xb8)[k>>2]
    FT=set(range(0x120,0x127))|set(range(0x130,0x137))       # small fish: one tile to the left, away from the numbers
    for o,w in ((0x1420d,20),(0x147d1,20),(0x14d6f,20)):
        n=0
        for q in range(o-2*20,o+2*w*6,2):
            v=rom[q]|rom[q+1]<<8
            if v&0x3ff in FT and rom[q-2]|rom[q-1]<<8==0x3d00:
                k=q
                while (rom[k]|rom[k+1]<<8)&0x3ff in FT: rom[k-2:k]=rom[k:k+2]; k+=2
                w16(rom,k-2,0x3d00); n+=1
        assert n==6,(hex(o),n)
    for o in (0x14e4d,0x14e75):                             # name of today's special in the fish shop: same left edge as the pictures
        assert rom[o+4]|rom[o+5]<<8 in(0x3da0,0x3db0); rom[o+2:o+26]=rom[o+4:o+28]; w16(rom,o+26,0x3d00)
    # ---------- 4. full screen maps ----------
    dec=lambda a:Map(lz.dec(src,a)[0])
    m=dec(0x90AC59)                                       # file select
    for pg in (0,1):
        for X,Y,k in ((0,0,0),(16,0,1),(0,11,2),(16,11,3)):
            nm=(0x140,0x148,0x160,0x168)[k]
            m.clr(X+1,Y+2,14,pg); m.run(X+1,Y+2,nm,8,pg)
            if pg==1:                                     # empty slot: relation + age
                ag=[m.d[0x800+((Y+4+r)*32+X+c)*2]|m.d[0x801+((Y+4+r)*32+X+c)*2]<<8 for r in (0,1) for c in (6,7)]
                m.clr(X+1,Y+4,10,pg); m.run(X+1,Y+4,0x180+4*k,4,pg); m.run(X+5,Y+4,0x1a0,3,pg)
                for i,v in enumerate(ag): m.set(X+8+(i&1),Y+4+(i>>1),v&0x3ff,pg)
                m.clr(X+1,Y+8,14,pg); m.run(X+1,Y+8,0x1c0,6,pg)
            else:
                for i in (0,1): m.set(X+5,Y+4+i,0x46+16*i,pg); m.set(X+5,Y+8+i,0x47+16*i,pg)
        # bottom box: full width; the text line starts below the panel text and may use 30 tiles
        for x in range(32):
            e=0x4000 if x==31 else 0
            for y in range(22,28):
                side=x in(0,31); t=(0x0001 if side else 0x0011) if y in(22,27) else (0x0010 if side else 0)
                m.set(x,y,0,pg,attr=0); w16(m.d,pg*0x800+(y*32+x)*2,t|e|(0x8000 if y==27 else 0))
        m.run(1,23,0xe0,30,pg); 
        for i in range(6): t=0x12a+i; m.set(22+i,25,t,pg); m.set(22+i,26,t+16,pg)          # "No"
    reloc(0x90AC59,m.d,sites(0x90AC59))
    m=dec(0x90B2C2)                                       # name entry
    m.clr(11,0,20); 
    for i in range(20): m.set(11+i,0,0x11)
    m.run(12,0,0xa4,8)
    for x in range(10,31):
        for y in (3,4):
            v=m.d[(y*32+x)*2]|m.d[(y*32+x)*2+1]<<8
            if v&0x3ff in (0x21,0x31): m.set(x,y,0)
    for k,(x,y) in enumerate(((23,3),(24,3),(23,4),(24,4))): m.set(x-1,y,0) if x==23 else 0; m.set(x,y,(0xac,0xad,0xbc,0xbd)[k])
    for y in range(5,27):
        for x in range(1,31): m.set(x,y,0)
    kt=[]; ki={}                                             # letters drawn ahead: 24 x 24 px cells, letter in the middle
    for r,line in enumerate(KEYS):
        for c,ch in enumerate(line):
            if ch==' ': continue
            g=raster(ch,16); xs=[x for y in range(16) for x in range(16) if g[y][x]==2]; o=11-(min(xs)+max(xs))//2
            px=[[3 if 0<=y-4<16 and 0<=x-o<16 and g[y-4][x-o]==2 else 1 for x in range(24)] for y in range(24)]
            for j in range(3):
                for i in range(3):
                    t=bytes(tile([px[j*8+y][i*8:i*8+8] for y in range(8)]))
                    if t==bytes(tile([[1]*8]*8)): continue
                    if t not in ki: ki[t]=0x160+len(kt); kt.append(t)
                    m.set(1+3*c+i,6+3*r+j,ki[t])
    assert len(kt)<=0x1a0,len(kt)
    ka=sp.add(b''.join(kt)); o=o81(0x97f7)                   # second text upload of this screen -> these tiles
    assert rom[o:o+3]==bytes([0xa9,0,0x30]) and rom[o+5:o+8]==bytes([0xa9,0,0xf0]) and rom[o+10:o+13]==bytes([0xa9,0x7f,0]) and rom[o+15:o+18]==bytes([0xa9,0,0x10])
    for k,v in ((1,0x2b00),(6,ka&0xffff),(11,ka>>16),(16,len(kt)*16)): w16(rom,o+k,v)
    reloc(0x90B2C2,m.d,sites(0x90B2C2))
    m=dec(0x90C057)                                       # notebook index
    m.clr(7,6,8)
    for i in range(7): m.clr(7,6+2*i,8); m.run(7,6+2*i,0x180+0x40*(i>>2)+0x20*(i>>1&1)+8*(i&1),8)
    for i in (0,1): m.set(26,4+i,0x47+16*i)
    reloc(0x90C057,m.d,sites(0x90C057))
    for a,s in ((0x90BC78,[(o81(0xbbf0),o81(0xbbf5))]),(0x90B899,[(o81(0xbbe4),o81(0xbbe9))])):   # fish pages
        m=dec(a)
        for i in range(0x400):
            v=m.d[2*i]|m.d[2*i+1]<<8
            if v&0x3ff in(0x20,0x30): w16(m.d,2*i,v&0xfc00)
        reloc(a,m.d,s)
    assert rom[0x37e78:0x37e80].hex()=='407640764076ff7f'; w16(rom,0x37e7c,0x1000)   # shadow colour on the 'fish on the hook' screen
    for a in (0x90C45F,0x90C6B0):                         # ranking board: no 'th' after the place number
        m=dec(a)
        for y in range(11,23): m.set(8,y,0,attr=0); m.set(9,y,0,attr=0)
        i=a&0xffff; n=0; d=lz.enc(bytes(m.d)); q=sp.add(d)
        for k in range(7):
            o=o81(0xd976)+4*k
            if rom[o]|rom[o+1]<<8==i and rom[o+2]==0x90: w16(rom,o,q&0xffff); rom[o+2]=q>>16; n+=1
        assert n,hex(a)
    m=dec(0x90C8FD)                                       # envelope: no 'sama'; the sender's name gets 16 tiles
    m.clr(14,10,2); m.run(21,20,0x1a8,8,attr=(m.d[(20*32+20)*2]|m.d[(20*32+20)*2+1]<<8)&0xfc00)
    reloc(0x90C8FD,m.d,sites(0x90C8FD))
    # ---------- 5. small numbers in the code ----------
    def imm(a,old,new):
        o=o81(a); assert rom[o]in(0xa9,0xc9,0x69,0xa0,0xe9,0xc0) and rom[o+1]|rom[o+2]<<8==old,(hex(a),rom[o:o+3].hex()); w16(rom,o+1,new)
    from build import enc                                   # noqa
    L=layout(M)['T003'].split('[00]'); o1=len(enc(L[0])); o2=o1+len(enc(L[1]))
    for a in (0x8f00,0x8f18): imm(a,0x80,0x100)
    imm(0x8f2a,8,o1); imm(0x8f42,0x2c40,0x2d00); imm(0x8f5a,0x2cc0,0x2d80)
    imm(0x8f7b,0xe,o2); imm(0x8f93,0x2c70,0x2e00); imm(0x8fab,0x2cf0,0x2e80); imm(0x8fc3,0x2d00,0x2e10); imm(0x8fdb,0x2d80,0x2e90)
    # file select: highlight and cursor of the options, 'Yes' stays in its column
    def lng(a,old,new):
        o=o81(a); assert rom[o]in(0xbf,0x9f) and rom[o+1]|rom[o+2]<<8==old and rom[o+3]==0x7f,hex(a); w16(rom,o+1,new)
    for a in (0x883d,0x8844,0x887f,0x8886): lng(a,0xa5cc,0xa5c8); lng(a+11,0xa60c,0xa608)
    for a in (0x885d,0x8864,0x889f,0x88a6): lng(a,0xa5e0,0xa5e6); lng(a+11,0xa620,0xa626)
    for a in (0x876e,0x877c,0x87a9,0x8816,0x8835): imm(a,0x20,0x10)
    imm(0x878f,0x70,0x88)
    imm(0x8cb2,0x2810,0x2828); imm(0x8cca,0x2890,0x28a8)
    for a in (0x8e19,0x8e5b):
        o=o81(a); assert rom[o:o+3]==bytes([0xe0,12,0]); rom[o+1]=8      # 'No' highlight as wide as 'Yes'
    # small 8x8 letters for the map tags
    import small
    a=sp.add(lz.enc(small.font())); o=[m for m in sites(0xB19700)]
    assert o
    for lo,bk in o: w16(rom,lo+1,a&0xffff); rom[bk+1]=a>>16
    for A,ss in ((0x90C351,[(o81(0xb9aa),o81(0xb9af))]),(0x90C243,[(o81(0xb99e),o81(0xb9a3))])):
        m=dec(A); v=[i for i in range(0x400) if (m.d[2*i]|m.d[2*i+1]<<8)&0x3ff]; x0=v[0]%32; y0=v[0]//32; t=(m.d[2*v[0]]|m.d[2*v[0]+1]<<8)
        at=t&0xfc00; t0=t&0x3ff
        m.run(x0-1,y0,t0,8,attr=at); reloc(A,m.d,ss)
    for a in (0xba50,0xba6c): imm(a,0x60,0x80)
    for a in (0xdbea,0xdc02): imm(a,0x80,0x100)
    # packed map tags
    import entext
    full=[entext.FI[i][1] for i in range(113)]
    T2=[f if f and t and small.fit(f) else t for f,t in zip(full,TAGS)]; open('tmp/tags.txt','w').write('\n'.join('%s = %s'%x for x in zip(full,T2)))
    ga=sp.add(small.tags(T2)); o=0x35*0x8000+0x3ffa; rom[o:o+4]=struct.pack('<HH',ga&0xffff,ga>>16)
    import icons; icons.apply(rom,src,__import__('ui'),sp,sites)
    # ---------- 6. title ----------
    import title
    ta,tl,ma=title.apply(rom,src,__import__('ui'),sp)
    o=0x35*0x8000+0x3ff0                                   # table UrlT at B5:BFF0
    rom[o:o+4]=struct.pack('<HH',ta&0xffff,ta>>16); rom[o+4:o+6]=struct.pack('<H',tl); rom[o+6:o+10]=struct.pack('<HH',ma&0xffff,ma>>16)
    assert rom[0x81a8]==0x11 and rom[0x819e]==0x22; rom[0x81a8]=0x13; rom[0x819e]=0x12
    return sp
