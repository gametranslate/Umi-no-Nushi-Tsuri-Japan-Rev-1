"""Xuất cặp ảnh gốc/bản dịch (giải mã từ hai ROM, hoặc cắt từ màn chạy thật) cho graphics-check."""
import os,sys,glob,re,shutil,struct
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]
import lz
from emu import *
JP=glob.glob('rom/*.sfc')[0]; EN=glob.glob('build/out/*.sfc')[0]
r={'src':open(JP,'rb').read(),'out':open(EN,'rb').read()}
for k in r: shutil.rmtree('build/gfx/'+k,ignore_errors=True); os.makedirs('build/gfx/'+k)
def ptr(d,cpu):
    """follow the (possibly moved) loader of a resource"""
    s=r['src']; pat=bytes([0xa9,cpu&255,cpu>>8&255,0x85,0x3e,0xa9,cpu>>16,0,0x85,0x40]); o=s.find(pat); assert o>=0
    return d[o+6]<<16|d[o+1]|d[o+2]<<8
def px4(d,t,x,y):
    b=t*32+2*y; s=7-x; return (d[b]>>s&1)|(d[b+1]>>s&1)<<1|(d[b+16]>>s&1)<<2|(d[b+17]>>s&1)<<3
def sheet4(d,tiles,w,pal):
    im=Image.new('RGB',(w*8,(len(tiles)+w-1)//w*8))
    for k,t in enumerate(tiles):
        for y in range(8):
            for x in range(8): im.putpixel((k%w*8+x,k//w*8+y),pal[px4(d,t,x,y)])
    return im
G=[(i*17,i*17,i*17) for i in range(16)]
def pal(s,off): # 16 colours from ROM bytes
    return [((v&31)*255//31,(v>>5&31)*255//31,(v>>10&31)*255//31) for v in struct.unpack_from('<16H',s,off)]
LAB={a+q for a in (0xa0,0xc0,0xe0,0xe2) for q in (0,1,16,17)}
_m=lz.dec(r['src'],0xB1F010)[0]; HEAD={((_m[2*(y*32+x)]|_m[2*(y*32+x)+1]<<8)&1023)-0x300 for y in range(2,6) for x in range(1,16)}-{0xff}; assert len(HEAD)==39
def px2(d,o,x,y): return (d[o+2*y]>>(7-x)&1)|(d[o+2*y+1]>>(7-x)&1)<<1
M=[]
def add(i,scene,kind,label,pol,en,note): M.append([i,scene,kind,label,'build/gfx/src/%s.png'%i,'build/gfx/out/%s.png'%i,'',pol,en,note])
for k,d in r.items():
    t=lz.dec(d,ptr(d,0x8F964F))[0]
    sheet4(t,[0x400+i for i in range(512) if i not in LAB],16,G).save('build/gfx/%s/title_logo_obj.png'%k)
    sheet4(t,range(0x400),32,G).save('build/gfx/%s/title_bg.png'%k)
    sheet4(lz.dec(d,ptr(d,0x908E47))[0],range(128),16,G).save('build/gfx/%s/pack_in_video.png'%k)
    ic=lz.dec(d,(ptr(d,0x8F8ACD)))[0]
    for n,b in (('icon_stereo',2*2*16+12),('icon_mono',3*2*16)):
        sheet4(ic,[b+(q>>2)*16+(q&3) for q in range(8)],4,G).save('build/gfx/%s/%s.png'%(k,n))
    b1=lz.dec(d,ptr(d,0xB1995C))[0]; b=0x1D00//32
    sheet4(b1,[b+(q>>2)*16+(q&3) for q in range(8)],4,G).save('build/gfx/%s/stamp_big.png'%k)
    sheet4(b1,[i for i in range(256) if i not in {b+q for q in (0,1,2,3,16,17,18,19)}|HEAD],16,G).save('build/gfx/%s/notebook_art.png'%k)
for k,d in r.items():
    a=d[0x18fa+8]|d[0x18fb+8]<<8|d[0x18fc+8]<<16; tb=lz.dec(d,a)[0]; T=lambda n:n-0x20
    for n,q in (('sign_inn',0x115),('sign_tackle',0x119),('sign_fish',0x117)): sheet4(tb,[T(q),T(q+1),T(q+11),T(q+12)],2,G).save('build/gfx/%s/%s.png'%(k,n))
    sheet4(tb,[T(0x11d),T(0x128)],1,G).save('build/gfx/%s/sign_ice.png'%k)
    im=Image.new('RGB',(32,32))
    for y in range(32):
        for x in range(32): im.putpixel((x,y),G[5*px2(d,0x4ba00+16*((x>>3)+(4 if y>=16 else 0)+(16 if y&8 else 0)),x&7,y&7)])
    im.save('build/gfx/%s/postmark.png'%k)
def force(rom,tgt):
    d=bytearray(rom); d[0x449]=0x22; d[0x44a:0x44d]=bytes([tgt&255,tgt>>8&255,tgt>>16]); os.makedirs('tmp',exist_ok=True); open('tmp/force.sfc','wb').write(d)
    e=Emu('tmp/force.sfc'); e.load('playtest/states/house.jp'); e.run(5); e.ram[0x141a]=10; e.run(200); return e.img()
for k,d in r.items():
    n=force(d,0x818018); n.crop((4,8,133,52)).save('build/gfx/%s/news_logo.png'%k); n.crop((0,104,256,224)).save('build/gfx/%s/news_art.png'%k)
    e=Emu(JP if k=='src' else EN); e.run(1000); s=e.img(); s.crop((112,104,176,120)).save('build/gfx/%s/title_start.png'%k)
    s.crop((56,8,248,96)).save('build/gfx/%s/title_logo_screen.png'%k)
add('title_logo_obj','title','logo','海のぬし釣り (tile OBJ)','preserve','','mọi tile sprite của title trừ 16 tile nhãn はじめる')
add('title_logo_screen','title','logo','海のぬし釣り (màn thật)','preserve','','cắt từ màn title chạy thật')
add('title_bg','title','title_art','nền title + dòng copyright','preserve','','tile BG1; URL nằm ở BG2 riêng')
add('pack_in_video','boot','logo','PACK-IN-VIDEO','preserve','','logo hãng')
add('news_art','newspaper','illustration','ảnh minh hoạ trang báo','preserve','','')
add('notebook_art','notebook','illustration','khung sổ câu','preserve','','trừ con dấu 大物 và ô chữ đầu báo')
add('title_start','title','label','はじめる','translate_texture','Start','nét trắng bo tròn như chữ gốc')
add('icon_stereo','items','label','ステレオ','translate_texture','STEREO','dựng lại phần đĩa bị chữ kana che')
add('icon_mono','items','label','モノラル','translate_texture','MONO','')
add('stamp_big','notebook','label','大物','translate_texture','BIG','con dấu đỏ')
add('news_logo','newspaper','label','つり新聞','translate_texture','FISHING NEWS','chủ dự án yêu cầu dịch 22/12; chữ khối 3 px như 新聞, tấm biển giữ nguyên')
add('postmark','letters','label','遊','translate_texture','YUU','dấu bưu điện trên phong bì; vòng tròn, ngày, YOU giữ nguyên')
add('sign_inn','breakwater','label','宿','translate_texture','Inn','biển nhà trọ')
add('sign_tackle','breakwater','label','釣','translate_texture','Bait','biển tiệm đồ câu; mặt biển 12 px')
add('sign_fish','breakwater','label','魚','translate_texture','Fish','biển tiệm cá')
add('sign_ice','breakwater','label','氷','translate_texture','ICE','cờ bán đá')
open('data/graphics_manifest.tsv','w',encoding='utf-8',newline='\n').write('\t'.join(['asset_id','scene','asset_kind','source_label','source_asset','build_asset','approved_asset','policy','legacy_en','note'])+'\n'+''.join('\t'.join(x)+'\n' for x in M))
print(len(M),'asset')
