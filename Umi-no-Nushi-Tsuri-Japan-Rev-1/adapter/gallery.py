#!/usr/bin/env python3
"""Chụp toàn bộ UI/HUD (bản Anh + bản Nhật cùng thao tác) → playtest/shots/ui/{en,jp}/, mục lục index.json, trang HTML.
  python3 adapter/gallery.py [en|jp|both] [nhóm ...]"""
import sys,os,json,shutil
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]
_g={'__file__':H+'/playtest.py','__name__':'pt'}; exec(compile(open(H+'/playtest.py',encoding='utf-8').read().split("if __name__")[0],'pt','exec'),_g)
Emu,EN,JP,ST,p,src,out,lz,np,Image=[_g[k] for k in 'Emu EN JP ST p src out lz np Image'.split()]
OUT='playtest/shots/ui/'
KEY={'s':'start','U':'up','D':'down','L':'left','R':'right'}
class G:
    def __init__(s,lang): s.lang=lang; s.en=lang=='en'; s.rom=EN if s.en else JP; s.data=out if s.en else src; s.items=[]; s.grp=''; s.e=None
    # ---- start states
    def boot(s,n=1000,sram=None,rom=None):
        s.e=None; s.e=Emu(rom or s.rom)
        if sram is not None: s.e.sram[:]=sram
        s.e.run(n)
    def load(s,st): s.e=None; s.e=Emu(s.rom); s.e.load(st)
    def tele(s,m,x,y,**k):
        s.load(ST+'en_town.st'); st=s.e.ram[0x73e0:0x7800].copy(); s.load(ST+('en_town.st' if s.en else 'house.jp')); e=s.e
        e.ram[0x73e0:0x7800]=st                       # giá/hàng trong ngày của tiệm (bản Nhật chưa nạp ở savestate này)
        s.inv(**k)
        for k in range(2): e.press('b',4,30)
        e.sram[0x10],e.sram[0x11],e.sram[0x12]=m,x,y; p(e,0x23a,0x80); p(e,0x141a,11); getattr(s,'boat',None) and p(e,0x11a42,s.boat); e.run(330); e.press('b',4,50)
    def fill(s,a,ids,n,cnt=None,c=0):
        for k in range(n):
            p(s.e,a+2*k,ids[k] if k<len(ids) else 0)
            if cnt: p(s.e,cnt+2*k,(c+k)%9+1 if k<len(ids) else 0)
    ITEMS=[1,2,3,4,5,8,11,12,14,15,16,18,19,20,21,22]; ITEMS2=[3,10,12,17,23,24,25]
    def inv(s,money=2000,items=ITEMS,stam=73,cap=10):
        e=s.e; p(e,0x1842,cap); p(e,0x144e,money); p(e,0x1440,100); p(e,0x144a,stam); f=s.fill
        for i,c in enumerate(b'Ichiro\0\0' if s.en else b''): e.ram[0x1452+i]=c
        f(0x15a8,list(range(1,32)),40,0x15f8,3); f(0x164a,list(range(1,15))+list(range(16,22)),24); f(0x1680,[1,2,5,6,8,11,19,20,22,29,31,33,38,43,47,55],24,0x16c4,4)
        f(0x16b0,[16,17,18,19,20,21,22],10); f(0x170a,list(range(1,26)),25); f(0x1740,list(range(1,14)),16); f(0x1760,list(range(14,23)),16)
        f(0x1780,[27,28],8); f(0x1790,[23,24,25,26],8); f(0x17a6,list(range(1,12)),16); f(0x17c6,items,16)
    def fish(s,n=12):
        s.fill(0x17e6,[2,60,46,103,28,18,71,100,59,3,81,52,34,40,62,111][:n],20); 
        for k in range(20): p(s.e,0x145c+2*k,[12,24,18,95,140,33,160,45,22,17,68,30,44,52,75,27][k] if k<n else 0)
    def field(s,pos,poke=(),**k):
        s.tele(*pos,**k); s.inv(**k)
        for a,v in poke: p(s.e,a,v)
        s.e.run(5)
    def force(s,tgt,poke=(),wait=110,patch=()):
        """gọi thẳng một routine màn hình từ cảnh đang chạy (ROM test, không phát hành)"""
        f='tmp/f_%s.st'%s.lang; r='tmp/f_%s.sfc'%s.lang; s.e.save(f); d=bytearray(s.data); d[0x449]=0x22; d[0x44a:0x44d]=bytes([tgt&255,tgt>>8&255,tgt>>16])
        for a,v in patch: d[a]=v
        open(r,'wb').write(d); s.e=None; s.e=Emu(r); s.e.load(f); s.e.run(3)
        for a,v in poke: p(s.e,a,v)
        p(s.e,0x141a,10); s.e.run(wait)
    def svc(s,n,pos,poke=(),fish=0,wait=120,**k):
        s.field(pos,**k)
        if fish: s.fish(fish)
        for a,v in poke: p(s.e,a,v)
        s.force(0x838004,[(0x143a,n)],wait)
    # ---- shots
    def shot(s,cap,idn=None):
        k='%s_%03d'%(s.grp,len([1 for i in s.items if i[0]==s.grp])+1); best=None
        for q in range(9):                                # con trỏ nhấp nháy: lấy frame có nhiều điểm trắng nhất
            im=s.e.img(); a=np.asarray(im,int); n=int(((a[...,0]==246)&(a[...,1]==246)&(a[...,2]==255)).sum()) if s.grp not in('title','fight') else -q
            if best is None or n>best[0]+4: best=(n,im)
            s.e.run(8)
        best[1].save('%s%s/%s.png'%(OUT,s.lang,k)); s.items.append((s.grp,k,cap))
    def do(s,*c,w=110):
        """'a' tap, 'D3' tap n times, '.60' wait, ('a','chú thích') tap + shot, ('','...') shot"""
        for x in c:
            t=None
            if isinstance(x,tuple): x,t=x
            for y in x.split():
                if y[0]=='.': s.e.run(int(y[1:])); continue
                k,n=(y[0],int(y[1:])) if len(y)>1 else (y,1)
                for q in range(n): s.e.press(KEY.get(k,k),4,(w if y==x.split()[-1] and n==1 else 40 if n==1 else 16))
                if n>1: s.e.run(40)
            if t: s.shot(t)
from ui import TAGS
BREAM=TAGS.index('Black Bream')+1
GR=[]
def grp(k,title,note=''):
    def d(f): GR.append((k,title,note,f)); return f
    return d
@grp('title','Màn hình tiêu đề')
def _(g):
    g.boot(120); g.shot('Logo hãng'); g.e.run(300); g.shot('Tranh mở đầu'); g.e.run(700); g.shot('Title: nhãn Start và dòng địa chỉ web')
def savefile(g,n=1,names=(b'Ichiro\0\0',b'Mari\0\0\0\0',b'Katsuhir',b'Yoshie\0\0')):
    return None
@grp('file','Chọn file / Save')
def _(g):
    g.boot(); g.do(('s','File trống: con trỏ ở Start'),('R','Con trỏ ở Erase a record'),('L a','Start: chọn người đi câu (em trai)'),('R','Chọn chị'),('D','Chọn mẹ'),('L','Chọn bố'))
    g.tele(8,8,8); g.inv(); g.force(0x838004,[(0x143a,6)]); g.do('a','a','a','a'); sr=g.e.sram.copy()
    g.boot(sram=sr); g.do(('s','Đã có 1 file lưu'),('R a','Erase a record: chọn file cần xoá'),('a','Hỏi xoá: con trỏ ở No'),('U','Hỏi xoá: con trỏ ở Yes'),('a','Sau khi xoá'))
    g.boot(sram=sr); g.do('s','a','a'); g.e.run(400); g.shot('Vào game từ file lưu')
@grp('name','Đặt tên nhân vật')
def _(g):
    for i,(mv,who) in enumerate((('','em trai'),('R','chị'),('D','bố'),('D R','mẹ'))):
        g.boot(); g.do('s','a'); 
        if mv: g.do(mv)
        g.do(('a','Bàn phím, tên mặc định của '+who))
        if i==0:
            g.do(('D','Con trỏ ở hàng chữ hoa'),('D4','Con trỏ ở hàng chữ thường'),('D3','Con trỏ ở hàng cuối'),('b8','Đã xoá hết tên'))
            g.do('U3','L3'); 
            for k in range(8): g.e.press('a',4,24)
            g.shot('Đủ 8 chữ'); g.do(('s','Nhảy tới End'))
@grp('menu','Khung trạng thái và menu chính (HUD)')
def _(g):
    for pos,n in (((8,8,8),'Trong nhà'),((1,30,8),'Đê chắn sóng'),((2,30,8),'Bãi biển'),((3,40,10),'Bờ đá'),((4,30,30),'Ven bờ, trên thuyền'),((5,30,30),'Đảo gần'),((6,30,30),'Biển khơi'),((7,20,20),'Đảo xa'),((8,8,56),'Hang')):
        g.field(pos); g.do(('.60 a','Tên khu: '+n))
        if pos[0]==1: g.do(('D','Con trỏ ở Bait'),('D','Con trỏ ở Tackle'),('R','Con trỏ ở Net'),('U','Con trỏ ở Items'),('U','Con trỏ ở Eat'))
    g.field((1,30,8),cap=20); g.do(('a','Dùng thùng lạnh: mục cuối là Cooler'))
    g.field((1,30,8)); g.do('a',('a','Chọn Fish: bắt đầu câu'),'.60',('a','Menu khi đang câu: Move thay cho Fish'),('a','Ngừng câu'))
    g.field((8,8,8)); g.do('a',('a','Fish ở chỗ không câu được'))
B=(1,30,8)
@grp('bait','Bait, Lure, Fly')
def _(g):
    g.field(B); g.do('a','D',('a','Mồi, trang 1'),('D R','Đổi con trỏ'),('.10 a .25','Đổi mồi đang dùng'))
    g.field(B); g.do('a','D','a',('R3','Mồi, trang 2'),('R3','Mồi, trang 3'))
    g.field(B); g.do('a','D2','a','L','a','R20','a','b','b','U',('','Cần lure: menu đổi Bait thành Lure'),('a','Mồi giả, trang 1'),('D R','Đổi con trỏ'),('a','Gắn mồi giả'))
    g.field(B); g.do('a','D2','a','L','a','R21','a','b','b','U',('','Cần trolling: menu đổi thành Fly'),('a','Danh sách fly'),('R','Đổi con trỏ'))
@grp('tackle','Tackle: bộ đồ câu và kiểu câu')
def _(g):
    g.field(B); g.do('a','D2',('a','Bộ đồ đang dùng (kiểu Float), con trỏ ở cần'),('a','Danh sách cần, trang 1'),('R','Cần thứ 2'),('R9','Cần, trang 2'),('R9','Cần, trang 3'))
    g.field(B); g.do('a','D2','a',('U','Con trỏ ở phao'),('a','Danh sách phao'),('R','Phao khác'),('a','Đã gắn phao'))
    g.field(B); g.do('a','D2','a','D',('R','Con trỏ ở lưỡi câu'),('a','Danh sách lưỡi câu'),('R','Lưỡi khác'),('a','Đã đổi lưỡi'))
    g.field(B); g.do('a','D2','a','L','a',('a','Đổi cần'),'a',('D','Kiểu By Feel: chọn chì'),('a','Danh sách chì'),('R','Chì khác'),('a','Gắn chì, thành kiểu Surf'))
    for n,t in ((6,'Drop Rod'),(8,'Boat Tip-Action'),(13,'Boat Deep-Sea'),(16,'Boat Squid'),(17,'Casting Rod'),(18,'Lure Rod'),(21,'Trolling')):
        g.field(B); g.do('a','D2','a','a','R%d'%n if n>1 else 'R',('a','Đổi sang '+t),('b','Kiểu câu sau khi đổi cần'))
@grp('eat','Eat: ăn uống')
def _(g):
    g.field(B); g.do('a','R',('a','Danh sách đồ ăn'),('D R','Con trỏ ở cột 2'),('a','Ăn'),('a','Ngon!'),('a','Hồi thể lực'))
    g.field(B,stam=100); g.do('a','R','a',('a','Uống khi thể lực đầy'),('a','…'),('a','Thể lực đã đầy'))
USE=[(1,'Canoe'),(5,'Chum'),(11,'Compass'),(12,'Stereo'),(13,'Mono'),(14,'Key'),(15,'Life Jacket'),(16,'Rock Boots'),(18,'Leather Gloves'),(20,'Headlight'),(22,'Gaff'),(25,"Whale's Whisker"),(8,'Keep Net')]
@grp('items','Items: đồ dùng')
def _(g):
    g.field(B); g.do('a','R','D',('a','Danh sách đồ, 16 món'))
    for k in range(15): g.do((('D' if k%4<3 else 'R U3'),'Tên món thứ %d'%(k+2)))
    g.field(B,items=[17,6,7,9,10,13,23,24,25]); g.do('a','R','D',('a','Danh sách đồ khác'))
    for k in range(8): g.do((('D' if k%4<3 else 'R U3'),'Tên món'))
    for i,n in USE: g.field(B,items=[i]); g.do('a','R','D','a',('a','Dùng '+n))
@grp('net','Net / Cooler: lưới và thùng cá')
def _(g):
    for c,n,t in ((10,0,'Lưới 10, trống'),(10,9,'Lưới 10, có cá'),(20,12,'Thùng 20, có cá'),(40,16,'Thùng 40, có cá')):
        g.field(B,cap=c); g.fish(n); g.do('a','R','D2',('a',t))
        if n: g.do(('D','Cuộn danh sách cá'))
@grp('inn','Nhà trọ')
def _(g):
    q=(8,40,8)
    g.svc(1,q); g.shot('Hỏi giá phòng'); g.do('a','a',('.20','Yes'),('D .14','No'),('a','Chọn No'))
    g.svc(1,q); g.do('a','a',('a','Chọn Yes'))
    g.svc(1,q,money=0); g.do('a','a',('a','Không đủ tiền'))
def shop(g,n,cats):
    q=(8,56,8)
    for i,(mv,t) in enumerate(cats):
        g.svc(n,q,money=9999); g.do('.40'); 
        if mv: g.do(mv)
        g.do(('',t+': con trỏ'),('a',t+': hàng bán'),('R',t+': món kế'),('a',t+': hỏi mua, Yes'),('D .14',t+': No'),('U a',t+': kết quả'))
@grp('shop1','Tiệm đồ câu, quầy dụng cụ')
def _(g):
    shop(g,2,(('','Rod'),('D','Sinker'),('D2','Hook'),('R','Float'),('R D','Basket'),('R D2','Rig')))
    g.svc(2,(8,56,8),money=5); g.do('D2','a','a',('a','Không đủ tiền'))
@grp('shop2','Tiệm đồ câu, quầy mồi và đồ dùng')
def _(g): shop(g,3,(('','Bait'),('D','Lure'),('D2','Fly'),('R','Items'),('R D','Lunch')))
@grp('fishshop','Tiệm cá: bán cá')
def _(g):
    q=(8,8,24); g.svc(5,q); g.shot('Bảng giá, chưa có cá'); 
    g.svc(5,q,fish=9,wait=200); g.shot('Có cá trong lưới'); g.do('a',('a .40','Trả giá: Yes'),('D .14','No'),('a','Chọn No'))
    g.svc(5,q,fish=9,wait=200); g.do('a','a .40',('a','Đã bán'))
    g.svc(5,q,fish=12,cap=20,wait=200); g.shot('Có cá trong thùng')
@grp('give','Give: tặng đồ cho người nhà')
def _(g):
    q=(8,8,8); g.svc(4,q); g.shot('Tặng gì?'); g.do(('a','Chọn cần'),('a','Hỏi: Yes'),('D .14','No'),('U a','Đã tặng'))
    g.svc(4,q); g.do(('D','Con trỏ ở Lure'),('a','Danh sách mồi giả'),('a','Hỏi tặng mồi giả'))
@grp('boat','Lên thuyền')
def _(g):
    q=(1,30,8); g.svc(7,q,wait=200); g.shot('Giá thuyền'); g.do('a',('.20','Yes'),('D .14','No'),('a','Chọn No')); g.svc(7,q,wait=200); g.do('a','.20',('a','Chọn Yes')); g.svc(7,q,money=0,wait=200); g.do('a','.20',('a','Không đủ tiền'))
@grp('jizo','Tượng Jizo: lưu game')
def _(g):
    q=(1,30,8); g.svc(6,q); g.shot('Cúng gì?'); g.do(('a','Chọn đồ ăn'),('a','Đã cúng'),('a','Đã lưu'))
@grp('cup','Giải câu cá')
def _(g):
    g.field((1,30,8)); g.force(0x838056,wait=200); g.shot('Giới thiệu giải'); g.do(('a','Giới thiệu, tiếp'),('a','Giới thiệu, tiếp'))
    for a in (3,2): 
        g.field((1,30,8)); g.fill(0x17e6,[BREAM]*6,20); 
        for k in range(20): p(g.e,0x145c+2*k,40+k if k<6 else 0)
        g.force(0x838056,wait=200)
        g.shot('Có đủ 5 cá'); g.do(*(['a']*(2 if g.en else 5)),('a .60','Hỏi có đo cá không, Yes / No') if g.en else ('a','Hỏi có đo cá không'),*(() if g.en else (('a','Yes / No'),)),('D .14','No'),('U a','Đo cá'),('a','Tổng chiều dài'),('a','Thứ hạng'),('a','Tiếp'),('a','Tiếp')); break
@grp('battle','Battle: gặp thú và quái')
def _(g):
    for n,t in ((1,'Sea Louse'),(5,'Calico Cat'),(14,'Cormorant'),(30,'Sperm Whale')):
        g.field(B); p(g.e,0x1d96,n); p(g.e,0x141a,7); g.e.run(200); g.shot('Xuất hiện: '+t); g.do(('a','Menu trận: '+t),('a','Fight'),('a','Kết quả đòn đánh'),('a','Lượt đối phương'))
    def st(): g.field(B); g.fish(6); p(g.e,0x1d96,14); p(g.e,0x141a,7); g.e.run(200); g.do('a')
    st(); g.do(('D','Con trỏ ở Eat'),('a','Eat: đồ ăn'),('a','Eat: ăn'),('a','Eat: tiếp')); st(); g.do(('R','Con trỏ ở Feed'),('a','Feed: chọn đồ cho ăn'),('a','Feed: đã cho'),('a','Feed: phản ứng')); st(); g.do('R',('D','Con trỏ ở Flee'),('a','Flee'),('a','Flee: kết quả'))
def hook(g,off,cm):
    g.field(B); e=g.e; e.run(30,'down'); g.do('a','a','.70','a'); e.run(60,'down b'); e.run(60); p(e,0x10212,0); p(e,0x10260,off); p(e,0x10c3e+off,cm); p(e,0x10c2,4); e.run(140)
def land(g): p(g.e,0xff6,0); p(g.e,0xf72,0xffff); g.e.run(150)
@grp('fight','HUD khi cá cắn câu')
def _(g):
    hook(g,0,45); g.shot('Kéo cá'); g.e.run(60,'b'); g.shot('Kéo cá, tiếp'); land(g); g.shot('Cá sổng')
    hook(g,0,45); land(g); g.e.run(100); g.shot('Bắt được cá'); g.do(('a','Cỡ cá'),('a','Kỷ lục mới'))
    hook(g,0xbea,200); g.shot('Gặp chúa tể biển'); g.do('a','.100','a','.200',('','Kéo cá cờ xanh')); land(g); g.do(('a','Cá cờ xanh đã lên'),('a','Tiếp'),('a','Tiếp'),('a','Tiếp'))

@grp('notes','Sổ câu (Fishing Notes)')
def _(g):
    g.load(ST+'fishes.jp')
    for k in range(113): p(g.e,0x1944+2*k,(16+(k*37)%200)&0xf8); p(g.e,0x1a24+2*k,(4+(k*5)%19)*8); p(g.e,0x1b04+2*k,1+k*7%12); p(g.e,0x1be4+2*k,12+k%5); p(g.e,0x14ac+2*k,15+k*13%90)
    sv='tmp/n_%s.st'%g.lang; g.e.save(sv)
    for k in range(7):
        g.load(sv); g.force(0x81800C,wait=200)
        if k==0: g.shot('Mục lục'); g.do(('D','Mục lục, con trỏ mục 2'),'U',w=60)
        if k: g.do('D%d'%k if k>1 else 'D')
        g.do(('a .60','Bản đồ khu %d'%(k+1)))
        if k<2: g.do(('D .20','Đổi con trỏ cá'),('a .60','Trang cá'),('r .60','Trang cá kế'),('r .60','Trang cá kế'))
@grp('rank','Bảng xếp hạng')
def _(g):
    for m in range(1,8): g.load(ST+('en_town.st' if g.en else 'house.jp')); g.force(0x818010,[(0x1442,m)],200); g.shot('Bảng %d'%m)
@grp('board','Bảng đen lời nhắn gia đình')
def _(g):
    g.load(ST+'house.jp'); g.force(0x818014,wait=200); g.shot('Bảng trống'); g.do(('a','Bàn phím')); g.do('U2',('a','Đổi bảng chữ hoa/thường'),'D2'); 
    for k in range(5): g.do('a','R')
    g.shot('Đang gõ'); 
    for k in range(60 if g.en else 24): g.e.press('a',4,16)
    g.shot('Gõ sang dòng 2')
    for k in range(90 if g.en else 24): g.e.press('a',4,16)
    g.shot('Gõ đầy bảng')
    g.do(('s','Gõ xong'))
@grp('paper','Báo, bưu thiếp, bản đồ')
def _(g):
    for i in (0,9,17,33): g.load(ST+'house.jp'); g.force(0x818018,[(0x1852,i)],200); g.shot('Báo câu cá')
    d=g.data; ad=d[0x8a60]<<16|d[0x8a5b]|d[0x8a5c]<<8; T=np.frombuffer(bytes(lz.dec(d,ad)[0]),np.uint8)
    for i in range(6):
        g.load(ST+('en_home.st' if g.en else 'house.jp')); g.e.vram[0x4000:0x4000+len(T)]=T; g.force(0x818AEF if i<5 else 0x818A95,wait=250,patch=[(0x8b06,i)]); g.shot('Mặt phong bì %d'%(i+1) if i<5 else 'Bản đồ kho báu')
        if i<5: g.do(('a .150','Nội dung thư %d'%(i+1)))
@grp('talk','Khung thoại và lời dẫn')
def _(g):
    g.boot(); g.do('s','a','a','s','a'); g.e.run(300); g.shot('Lời dẫn mở đầu'); 
    for k in range(9 if g.en else 13): g.e.press('a',4,150)
    g.shot('Thoại mở đầu')
    for k in range(4 if g.en else 6): g.e.press('a',4,150)
    g.shot('Thoại có tranh nhỏ')
if __name__=='__main__':
    a=sys.argv[1:]; L=a.pop(0) if a and a[0] in('en','jp','both') else 'both'; L=('en','jp') if L=='both' else (L,); os.makedirs('tmp',exist_ok=True)
    for l in L:
        g=G(l); os.makedirs(OUT+l,exist_ok=True); old=json.load(open(OUT+l+'.json')) if a and os.path.exists(OUT+l+'.json') else []
        if not a: shutil.rmtree(OUT+l,ignore_errors=True); os.makedirs(OUT+l)
        for k,t,n,f in GR:
            if a and k not in a: g.items+=[tuple(x) for x in old if x[0]==k]; continue
            for x in os.listdir(OUT+l):
                if x.startswith(k+'_'): os.remove(OUT+l+'/'+x)
            g.grp=k; f(g)
        json.dump(g.items,open(OUT+l+'.json','w'),ensure_ascii=False)
        print(l,len(g.items),'ảnh')
