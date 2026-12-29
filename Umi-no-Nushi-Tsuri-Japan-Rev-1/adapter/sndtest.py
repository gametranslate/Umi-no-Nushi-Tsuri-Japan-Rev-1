#!/usr/bin/env python3
"""Âm thanh: RAM của chip SPC sau khi nạp nhạc/tiếng phải giống bản nạp gốc (cùng bản build, chỉ tắt đường nạp nhanh).  python3 adapter/sndtest.py"""
import sys,os
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]
_g={'__file__':H+'/playtest.py','__name__':'pt'}; exec(compile(open(H+'/playtest.py',encoding='utf-8').read().split("if __name__")[0],'pt','exec'),_g); Emu,EN,ST=_g['Emu'],_g['EN'],_g['ST']
def aram(e):
    e.save('tmp/a.st'); d=open('tmp/a.st','rb').read(); i=d.find(b'SND:'); return d[i+11:i+11+65536]
# bản đối chứng: giữ trình điều khiển + mã nạp gốc
d=bytearray(open(EN,'rb').read()); o=open('../_gt_tools/jp.sfc','rb').read(); B=0x36<<15
d[B:B+0x8000]=o[B:B+0x8000]; open('tmp/snd_old.sfc','wb').write(d)
bad=0; n=0; T=[0,0]
def run(f,song,late=0):
    """màn title nạp bài số `song` (vá hằng số trong bộ nhớ tạm); trả RAM âm thanh + số frame CPU đứng chờ nạp"""
    d=bytearray(open(f,'rb').read()); assert d[0x14c4:0x14cc]==b'\x0a'*8; d[0x14c4:0x14cc]=bytes([0xa9,0,song])+b'\xea'*5
    open('tmp/snd.sfc','wb').write(d); e=Emu('tmp/snd.sfc'); k=0; e.run(240-late)
    for i in range(700):
        e.run(1)
    return aram(e)
for song in range(26):
    a,b=run('tmp/snd_old.sfc',song),run(EN,song); n+=1
    # 0000-1669 = trình điều khiển + biến; E000-FFFF = bộ đệm vang (tiếng đang phát)
    D=[i for i in range(0x1700,0xe000) if a[i]!=b[i]]
    if D: bad+=1; print('bài',song,'khác',len(D),[hex(x) for x in D[:4]],hex(D[-1]))
# lệch pha: bấm Start ở nhiều thời điểm, mỗi lần nạp nhạc màn chọn file rơi vào vị trí khác so với NMI
hang=0
for t in range(0,160,1):
    e=Emu(EN); e.run(520+t*3); e.press('start',4,200); c=int(e.ram[0x1fe0]); e.run(12); hang+=int(e.ram[0x1fe0])==c
print(n,'bài,',bad,'khác; 160 lần nạp lệch pha,',hang,'treo'); sys.exit(bool(bad or hang))
