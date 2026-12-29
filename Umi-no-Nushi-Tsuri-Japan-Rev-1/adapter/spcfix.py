"""Sửa treo máy khi load savestate trên bsnes (RetroArch). build.py gọi apply(rom) ngay sau asar.
bsnes lưu state khi SPC đang ở GIỮA lệnh "bbc $F4.7,-": lúc load, SPC chạy tiếp từ byte cuối của lệnh, thoát vòng chờ và
nhận một lệnh ma. Số đếm trả lời ($2140) lệch 1 so với $1FE0, CPU chờ mãi ở lệnh âm thanh kế tiếp. ROM Nhật gốc cũng bị.
 1. Mọi vòng chờ của trình điều khiển SPC gọi Wait: "ghi lại số trả lời : mov a,$F4 : bpl -". Chạy tiếp từ giữa lệnh vẫn
    quay lại chờ; lệnh ghi $F4 bị mất lúc lưu state cũng được ghi lại. Vòng nhận khối ($9A) của sound.asm cũng ghi lại số gói.
 2. Hàm chờ (B6:8823) và hàm hỏi "SPC rảnh chưa" mỗi khung hình (B6:8217) phía CPU: nếu SPC đi trước 1..15 số và đứng yên thì nhận số của SPC (cứu savestate tạo từ bản cũ)."""
DRV=0x1B13E6-0x0F35            # địa chỉ RAM âm thanh -> offset file
RECV=0x0F6D; WAIT=0x0F98; WEND=0x0FB0   # phần thừa của lệnh $9A cũ (sound.asm chỉ dùng 0F35-0F91)
SITES=(0xFBC,0xFCD,0x1039,0x1060,0x108A,0x10A4,0x10EC,0x10FE,0x1110)
ECHO=0x2FA700                  # DF:A700, ngân hàng của sound.asm
def put(r,o,old,new):
    assert r[o:o+len(old)]==old,(hex(o),r[o:o+len(old)].hex()); r[o:o+len(new)]=new
def apply(r):
    h=bytes.fromhex
    # Wait: dec $00 : mov a,#0 / - mov $F4,$00 : mov a,$F4 : bpl - : inc $00 : ret      (mov a,#0 xoá cờ N trước lần đọc đầu)
    wait=h('8B00E800FA00F4E4F410F9AB006F')
    # vòng nhận khối, chèn 6 byte: X = số gói trước; chưa có gói mới thì ghi lại X vào $F4 (gói đầu thì chỉ chờ)
    o=DRV+RECV; old=bytes(r[o:DRV+0xF92])
    assert old[:6]==h('7DFD7EF4D0FC') and old[-14:]==h('FCD0E8AB008F37F1FA00F45F7D0E'),old.hex()
    body=old[6:-14]; sm=WAIT+len(wait); x=RECV+7                # x = SpX
    new=h('7DFD1D7EF4D0FC')+bytes((0x7E,0xF4,0xD0,(sm-(x+4))&255,0x3D))+body
    new+=bytes((0xFC,0xD0,(x-(RECV+len(new)+3))&255))+old[-11:]
    assert RECV+len(new)<=WAIT,hex(RECV+len(new))
    new+=bytes(WAIT-RECV-len(new))+wait+bytes((0xD8,0xF4,0x2F,(x-(sm+4))&255))      # SpM: mov $F4,x : bra SpX
    assert RECV+len(new)<=WEND; r[o:o+len(new)]=new
    for a,t in ((0xF57,0xF76),(0xF5A,0xF77),(0xF5F,0xF7B),(0xF62,0xF7C),(0xF67,0xF82),(0xF6A,0xF83)):   # địa chỉ tự sửa: +6
        q=DRV+a; assert r[q] in(0xC5,0xCC) and r[q+1]|r[q+2]<<8==t,hex(a); r[q+1]=t+6&255
    put(r,DRV+0xE7D,h('AB00F3F4FDE4F4'),bytes((0xAB,0,0x3F,WAIT&255,WAIT>>8,0,0)))
    for a in SITES: put(r,DRV+a,h('F3F4FD'),bytes((0x3F,WAIT&255,WAIT>>8)))
    c=h('08C210DA'              # php : rep #$10 : phx
        'ADE01FEEE01FA20040'    # lda $1FE0 : inc $1FE0 : ldx #$4000
        'CD4021F017'            # - cmp $2140 : beq ok
        '48AD402138E301C91068'  # pha : lda $2140 : sec : sbc 1,s : cmp #$10 : pla
        'B0EFCAD0EC'            # bcs - : dex : bne -
        'AD40211A8DE01F3A'      # lda $2140 : inc : sta $1FE0 : dec
        'FA286B')               # ok: plx : plp : rtl
    assert not any(r[ECHO:ECHO+0x40]); r[ECHO:ECHO+len(c)]=c
    jsl=h('2200A7DF60')
    put(r,0x1B0823,h('A510E610CD4021D0FB60'),jsl)
    e=r.find(h('ADE01FEEE01FCD4021D0FB60'),0x2FA000,0x2FA700); assert e>0; r[e:e+5]=jsl
    # hỏi mỗi khung hình (trong NMI): Z=1 khi SPC rảnh; SPC đi trước 1..15 số và đứng yên thì $1FE0 = số của SPC
    c=h('08C210DA'              # php : rep #$10 : phx
        'ADE01FA20001'          # lda $1FE0 : ldx #$0100
        'CD4021F017'            # - cmp $2140 : beq ready
        '48AD402138E301C91068'  # pha : lda $2140 : sec : sbc 1,s : cmp #$10 : pla
        'B010CAD0EC'            # bcs no : dex : bne -
        'AD40218DE01F'          # lda $2140 : sta $1FE0
        'EAEAFA28A9006B'        # ready: plx : plp : lda #0 : rtl
        'FA28A9016B')           # no: plx : plp : lda #1 : rtl
    P=ECHO+0x40; assert not any(r[P:P+0x40]); r[P:P+len(c)]=c
    put(r,0x1B0217,h('A510CD4021F003'),h('2240A7DFEAF003'))
