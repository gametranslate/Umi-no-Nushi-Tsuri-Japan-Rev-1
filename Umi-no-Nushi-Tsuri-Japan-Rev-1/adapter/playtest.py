#!/usr/bin/env python3
"""Agent playtest: chạy ROM build bằng core snes9x headless, chụp màn thật, quét glyph gốc còn sót.
  python3 adapter/playtest.py all | <kịch bản> ...     (ảnh: playtest/shots/<kịch bản>/)
Các màn khó tới được mở bằng ROM test (vá 1 lệnh gọi trong bộ nhớ tạm, không phát hành) hoặc bằng cách ghi RAM/SRAM."""
import sys,os,shutil,glob,struct
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]
import lz
from emu import *
JP=glob.glob('rom/*.sfc')[0]; EN=glob.glob('build/out/*.sfc')[0]; ST='playtest/states/'
src=open(JP,'rb').read(); out=open(EN,'rb').read(); os.makedirs('tmp',exist_ok=True)
# ---------- fingerprint of the original font ----------
def masks(b,n,bpp):
    o=set()
    for i in range(n):
        t=b[i*8*bpp:i*8*bpp+8*bpp]
        m=bytes(t[y*bpp]|(t[y*bpp+1] if bpp==2 else 0) for y in range(8)) if bpp==1 else bytes(t[2*y]&t[2*y+1] for y in range(8))
        if sum(bin(x).count('1') for x in m)>=7: o.add(m)
    return o
REF=masks(src[0x38000:0x39700],0x1700//8,1)|masks(src[0x40000:0x47740],0x7740//8,1)|masks(lz.dec(src,0x909A71)[0],256,2)|masks(lz.dec(src,0x89BBFF)[0],256,2)
def loader(cpu):
    pat=bytes([0xa9,cpu&255,cpu>>8&255,0x85,0x3e,0xa9,cpu>>16,0,0x85,0x40]); o=src.find(pat); return out[o+6]<<16|out[o+1]|out[o+2]<<8
OK=masks(lz.dec(out,loader(0x909A71))[0],256,2)|masks(lz.dec(out,loader(0x89BBFF))[0],256,2)|masks(out[0x200000:0x210000],0x1000,2)
_k=0x8000+0x17f7; _w=lambda i:out[_k+i]|out[_k+i+1]<<8; _a=((_w(11)&0x7f)<<15)|(_w(6)&0x7fff); OK|=masks(out[_a:_a+_w(16)],_w(16)//16,2)   # name entry letters drawn ahead (FE)
REF-=OK
def scan(e):
    v=e.vram.tobytes(); r=e.state()['regs']; hit=[]
    if r[5]&7!=1: return hit
    mp=(r[9]&0xfc)<<9; ch=(r[12]&15)<<13; vo=0
    for i in range(32*28):
        t=(v[mp+2*i]|v[mp+2*i+1]<<8)&0x3ff; b=v[ch+t*16:ch+t*16+16]
        if len(b)==16 and bytes(b[2*y]&b[2*y+1] for y in range(8)) in REF: hit.append((i%32,i//32,hex(t)))
    return hit
class Run:
    def __init__(s,name): s.d='playtest/shots/'+name; shutil.rmtree(s.d,ignore_errors=True); os.makedirs(s.d); s.n=0; s.im=[]; s.hits=0; s.name=name
    def shot(s,e,tag):
        s.n+=1; e.shot('%s/%02d_%s.png'%(s.d,s.n,tag)); s.im.append(e.img()); h=scan(e)
        if len(h)>=2: s.hits+=1; print('  JP glyph',s.name,s.n,tag,h[:6])
    def end(s):
        k=min(6,len(s.im)); sheet(s.im,k).save(s.d+'/_sheet.png'); print('%s: %d ảnh, %d màn còn glyph gốc'%(s.name,s.n,s.hits)); return s.hits
def w(e,a): return int(e.ram[a])|int(e.ram[a+1])<<8
def p(e,a,v): e.ram[a]=v&255; e.ram[a+1]=v>>8
def force(tgt,st='en_home.st',patch=(),wait=200,poke=()):
    d=bytearray(out); d[0x449]=0x22; d[0x44a:0x44d]=bytes([tgt&255,tgt>>8&255,tgt>>16])
    for a,v in patch: d[a]=v
    open('tmp/force.sfc','wb').write(d); e=Emu('tmp/force.sfc'); e.load(ST+st); e.run(5)
    for a,v in poke: p(e,a,v)
    p(e,0x141a,10); e.run(wait); return e
def tele(m,x,y,st='en_town.st',wait=330):
    e=Emu(EN); e.load(ST+st); e.run(10); e.sram[0x10]=m; e.sram[0x11]=x; e.sram[0x12]=y; p(e,0x23a,0x80); p(e,0x141a,11); e.run(wait); return e
KEY=dict(L='left',R='right',U='up',D='down')
def go(e,R,cmds):
    for c in cmds.split():
        if c[0] in KEY and c[1:].isdigit(): e.run(int(c[1:]),KEY[c[0]]); e.run(4)
        elif c[0]=='.': e.run(int(c[1:]))
        elif c[0]=='!': R.shot(e,c[1:] or 's')
        else: e.press({'s':'start'}.get(c,c),4,56)
def hook(off,cm):
    e=Emu(EN); e.load(ST+'en_town.st'); e.run(30,'down'); go(e,None,'a a .70 a'); e.run(60,'down b'); e.run(60)
    p(e,0x10212,0); p(e,0x10260,off); p(e,0x10c3e+off,cm); p(e,0x10c2,4); e.run(140); return e
def land(e): p(e,0xff6,0); p(e,0xf72,0xffff); e.run(150)
S={}
def sc(f): S[f.__name__]=f; return f
@sc
def title():
    R=Run('title'); j=Emu(JP); j.run(920); a=j.img(); e=Emu(EN)         # one core at a time
    for f,n in ((120,'pack_in_video'),(300,'intro_art'),(500,'title')): e.run(f); R.shot(e,n)
    b=e.img(); e.run(200); R.shot(e,'title_cursor'); c=Image.new('RGB',(a.width*2+8,a.height)); c.paste(a,(0,0)); c.paste(b,(a.width+8,0)); c.resize((c.width*2,c.height*2),0).save(R.d+'/compare_title.png')
    e.run(5400); R.shot(e,'after_demo_1'); e.run(700); R.shot(e,'after_demo_2'); 
    T=np.asarray(b,int)[180:224]
    for k in range(80):
        e.run(300)
        if (abs(np.asarray(e.img(),int)[180:224]-T).sum(-1)>30).mean()<0.02: print('  title lại sau demo, frame',e.frame); break
    else: R.hits+=1; print('  KHÔNG thấy lại title')
    e.run(400); R.shot(e,'title_again'); return R.end()
@sc
def newgame():
    R=Run('newgame'); e=Emu(EN); e.run(1000); go(e,R,'s .60 !file_select R4 !erase_cursor L4 a .40 !who a .60 !keyboard')
    go(e,R,'D4 !cur_A R4 D4 D4 D4 !cur_l b b b b b b b b !empty')
    go(e,R,'D4 D4 L4 L4 L4 L4 L4 L4 !cur')
    for k in range(8): e.press('a',4,20)
    R.shot(e,'8_letters'); go(e,R,'s .10 a .200 !intro1'); 
    for k in range(16): e.press('a',4,150); R.shot(e,'intro')
    return R.end()
@sc
def menu():
    R=Run('menu'); e=Emu(EN); e.load(ST+'en_home.st'); go(e,R,'a .20 !main a .40 !cant_fish b b a D4 a .40 !bait b b D4 a .40 !tackle a .40 !rods b b b a R4 a .30 !food a .40 !full b b b a R4 D4 a .40 !items D4 .20 !item2 D4 .20 !stereo a .60 !mono b b b a R4 D4 D4 a .40 !net b b b')
    return R.end()
@sc
def shop():
    R=Run('shop'); e=tele(8,56,8); p(e,0x144e,410); e.run(20,'left')
    go(e,R,'a .60 !welcome a .40 !rods R4 .30 !rod2 a .90 !price a .60 !bought a .40 b .40 !more D4 a .40 !sinkers a .100 a .50 !bought2 b b .50 D4 R4 a .40 !rig a .100 a .60 !no_money b b b')
    e=tele(8,8,24); go(e,R,'L4 a .60 a .60 !fish_shop a .60 !fish_shop2'); return R.end()
@sc
def battle():
    R=Run('battle')
    for n in (1,14,30):
        e=Emu(EN); e.load(ST+'en_town.st'); e.run(10); p(e,0x1d96,n); p(e,0x141a,7); e.run(160); R.shot(e,'foe%d'%n)
        go(e,R,'a .60 !menu a .90 !fight .60 !hit a .60 a .60 !turn a .60 a .60')
    e=Emu(EN); e.load(ST+'en_town.st'); e.run(10); p(e,0x1d96,14); p(e,0x144a,60); p(e,0x141a,7); e.run(160)
    go(e,R,'a .90 R4 .10 a .60 !feed a .90 !feed2 a .90 !feed3 a .90 !feed4 a .90 a .90 a .90 !again L4 U4 D4 a .60 !eat a .90 !eat2 a .90 !eat3 a .90 a .90 a .90 !again2 R4 D4 .10 !on_flee a .90 !flee a .90 !flee2')
    return R.end()
@sc
def fishing():
    R=Run('fishing'); e=hook(0,45); R.shot(e,'fight'); e.run(60,'b'); R.shot(e,'fight2'); land(e); R.shot(e,'hang'); go(e,R,'a .90 !away_text a .90 a .90')
    e=hook(0,45); land(e); R.shot(e,'hang'); go(e,R,'a .60 !landed a .60 !cm a .60 !best a .60 !best2 a .90 !away a .90 !away2 a .90 b b b b .20 a R4 D4 a .40 a .200 !notes a .120 !map a .120 !page b .100 b .60')
    e=hook(0xbea,200); R.shot(e,'marlin'); go(e,R,'a .100 a .100 .100 !marlin_fight'); land(e)
    for k in range(9): e.press('a',4,110); R.shot(e,'lord')
    return R.end()
@sc
def notebook():
    R=Run('notebook'); e=force(0x81800C,'fishes.jp'); 
    for k in range(113): p(e,0x1944+2*k,(16+(k*37)%200)&0xf8); p(e,0x1a24+2*k,(4+(k*5)%19)*8)
    R.shot(e,'index'); go(e,R,'a .120 !map1 D4 .20 !map1b a .120 !page1'); 
    for k in range(12): e.press('r',4,130); R.shot(e,'page')
    go(e,R,'b .100'); 
    for k in range(6): e.press('b',4,90); 
    return R.end()
@sc
def paper():
    R=Run('paper')
    for i in (0,3,9,17,25,33):
        e=force(0x818018,'house.jp',poke=[(0x1852,i)]); R.shot(e,'news%d'%i)
    ad=out[0x8a60]<<16|out[0x8a5b]|out[0x8a5c]<<8; T=np.frombuffer(bytes(lz.dec(out,ad)[0]),np.uint8)
    for i in range(6):
        d=bytearray(out); tgt=0x818AEF if i<5 else 0x818A95; d[0x449]=0x22; d[0x44a:0x44d]=bytes([tgt&255,tgt>>8&255,tgt>>16]); d[0x8b06]=i
        open('tmp/force.sfc','wb').write(d); e=Emu('tmp/force.sfc'); e.load(ST+'en_home.st'); e.run(5); e.vram[0x4000:0x4000+len(T)]=T; p(e,0x141a,10)
        e.sram[0x1c:0x25]=np.frombuffer(b'Katsuhiro',np.uint8); e.run(250); R.shot(e,'env%d'%i)
        if i<5: e.press('a',4,260); R.shot(e,'letter%d'%i)
    return R.end()
@sc
def boards():
    R=Run('boards')
    for m in range(1,8): e=force(0x818010,'en_town.st',poke=[(0x1442,m)]); R.shot(e,'rank%d'%m)
    e=force(0x818014,'house.jp'); R.shot(e,'board'); go(e,R,'a .60 !keys')
    for k in range(2): e.press('up',4,20)
    go(e,R,'a .40 !caps D4 D4 a R4 a R4 a !typed')
    for k in range(75): e.press('a',4,8)
    R.shot(e,'full'); go(e,R,'s .20 !closed'); return R.end()
@sc
def save():
    R=Run('save'); e=Emu(EN); e.load(ST+'en_home.st'); s=e.sram.copy(); e=Emu(EN); e.sram[:]=s; e.run(1000)
    go(e,R,'s .60 !slots R4 a .30 !whose a .30 !erase b b .30 a .30 !start a .100 .100 !loaded a .30 !menu b b s'); return R.end()
@sc
def ending():
    """4 cảnh về nhà ($1448 = 1 anh/em trai, 2 chị, 3 bố, 4 mẹ) + cảnh kết chung ($1848 = 0F, cửa nhà Hiroki: bảng cửa vá trong ROM test)."""
    R=Run('ending'); d=bytearray(out); d[0x3a0e:0x3a12]=d[0x3a1e:0x3a22]; open('tmp/force.sfc','wb').write(d)
    for who,tag,rom,flag,n in ((1,'brother',EN,1,24),(2,'sister',EN,1,22),(3,'father',EN,1,22),(4,'mother',EN,1,27),(1,'the_end','tmp/force.sfc',15,40)):
        e=Emu(rom); e.load(ST+'en_town.st'); e.run(5); p(e,0x1848,flag); p(e,0x1448,who); e.run(110,'up'); e.run(60)
        for k in range(n): e.press('a',4,86 if flag==15 else 70); R.shot(e,tag)
        del e
    return R.end()
@sc
def world():
    R=Run('world')
    for i,(m,x,y) in enumerate(((1,30,8),(2,30,20),(3,30,20),(5,30,30),(8,24,8),(8,40,8),(8,24,24),(8,40,24),(8,56,24))):
        e=tele(m,x,y); R.shot(e,'map%d_%d_%d'%(m,x,y))
        for k in ('left','right','up','down'):
            e.run(14,k); e.press('a',4,90); R.shot(e,k); e.press('a',4,90); e.press('b',4,30); e.press('b',4,30)
    return R.end()
@sc
def perf():
    """menu speed: frames from key press to the cursor / window change, JP against EN"""
    R=Run('perf'); res={}
    for nm,rom,st in (('jp',JP,'house.jp'),('en',EN,'en_home.st')):
        e=Emu(rom); e.load(ST+st); 
        for k in range(3): e.press('b',4,40)
        T=[]
        for key in ('a','down','down','up','right','a','b'):
            a=np.asarray(e.img(),int); n=0
            while n<60:
                e.run(1,key if n<4 else ''); n+=1
                if (abs(np.asarray(e.img(),int)[0:112,130:236]-a[0:112,130:236]).sum(-1)>60).sum()>8: break
            T.append(n); e.run(50)
        res[nm]=T
        if nm=='en': R.shot(e,'after')
    print('  frame tới lúc đổi:',res); return R.end()
if __name__=='__main__':
    a=sys.argv[1:]; a=list(S) if a==['all'] else a; bad=0
    for n in a: bad+=S[n]()
    print('tổng màn còn glyph gốc:',bad); sys.exit(1 if bad else 0)
