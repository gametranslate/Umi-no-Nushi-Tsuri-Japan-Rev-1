#!/usr/bin/env python3
"""So bộ nạp mới với bộ nạp gốc trên mọi khối: WRAM / VRAM / con trỏ trả về phải y hệt; đo tổng thời gian.  python3 adapter/lztest.py"""
import sys,os,struct,subprocess
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]; os.makedirs('tmp',exist_ok=True)
import numpy as np, lz, lzscan
_g={'__file__':H+'/playtest.py','__name__':'pt'}; exec(compile(open(H+'/playtest.py',encoding='utf-8').read().split("if __name__")[0],'pt','exec'),_g); Emu,EN=_g['Emu'],_g['EN']
STUB='''lorom
org $808449 : jsl $B4F000
org $B4F000
Stub:
  rep #$30 : sei : sep #$20 : lda #$00 : sta.l $804200 : sta.l $80420C : lda #$80 : sta.l $802100 : sta.l $00023A : rep #$20
  pea $8080 : plb : plb
.w lda $1FE0 : beq .w
  ldx #$0006
- lda $1FE2,x : sta $3E,x : dex : dex : bpl -
  lda $1FE0 : cmp #$0002 : beq .v
  jsl $8085CC : bra .e
.v jsl $8085D0
.e rep #$30 : ldx #$0008
- lda $3E,x : sta $1FF0,x : dex : dex : bpl -
  stz $1FE0 : bra .w
'''
def rom(name,new):
    d=bytearray(open(EN,'rb').read())
    if not new:
        s=open('../_gt_tools/jp.sfc','rb').read(); d[0x11a5:0x11aa]=s[0x11a5:0x11aa]; d[0x12c6:0x12cb]=s[0x12c6:0x12cb]
        # đoạn DMA gốc ghi thanh ghi qua DB: khối ở bank C7+ cần bản đặt DB=80
        d[0x1451:0x1456]=bytes([0x22,0x00,0xf2,0xb4,0x60])
    f='tmp/lt_%s.sfc'%name; open(f,'wb').write(d); t=STUB+'''org $B4F200
    phb : pea $8080 : plb : plb
    sep #$20
    lda #$80 : sta.w $2115 : lda $42 : sta.w $2116 : lda $43 : sta.w $2117
    lda #$01 : sta.w $4300 : lda #$18 : sta.w $4301 : lda #$00 : sta.w $4302 : lda #$F0 : sta.w $4303 : lda #$7F : sta.w $4304
    lda $44 : sta.w $4305 : lda $45 : sta.w $4306 : lda #$01 : sta.w $420B
    rep #$20
    clc : lda $42 : adc #$0800 : sta $42
    ldx #$0000
    plb
    rtl
'''
    open('tmp/lt.asm','w').write(t); q=subprocess.run(['../_gt_tools/asar/build/asar/bin/asar','--no-title-check','--fix-checksum=off','tmp/lt.asm',f],capture_output=True,text=True); assert not q.returncode,q.stdout+q.stderr
    return f
def vram(e):
    e.save('tmp/lt.st'); d=open('tmp/lt.st','rb').read(); i=d.find(b'VRA:'); return d[i+11:i+11+65536]
def job(f,blocks):
    e=Emu(f); e.load(_g['ST']+'en_home.st'); e.run(5); R=[]; T=[]
    e.ram[0x141a]=10; e.ram[0x141b]=0; e.ram[0x1fe0:0x1fe2]=0; e.run(30)
    for m,c,dst in blocks:
        e.ram[0x2000:0x20000]=np.resize(np.arange(251,dtype=np.uint8),0x1e000)
        for k,v in enumerate((c&0xffff,c>>16,dst&0xffff,dst>>16)): e.ram[0x1fe2+2*k]=v&255; e.ram[0x1fe3+2*k]=v>>8
        e.ram[0x1fe0]=m; n=0
        while e.ram[0x1fe0]: 
            e.run(1); n+=1; assert n<200,('treo',hex(c),m)
        T.append(n); z=bytes(e.ram[0x1ff0:0x1ffa])
        R.append((bytes(e.ram[0x2000:0x20000]),vram(e) if m==2 else b'',z))
    return R,T
if __name__=='__main__':
    r=open(EN,'rb').read(); S=lzscan.scan(r); L=sorted(S); a,b=rom('old',0),rom('new',1); bad=0; tot=[0,0]
    J=[]
    for c in L:
        n=len(lz.dec(r,c)[0])
        for d in (0x7e2800,0x7fa000,0x7f53aa) if n<20000 else (0x7e53aa,0x7e2800): J.append((1,c,d))
        if n%2==0 and lz.enc: J.append((2,c,0x7f2000&0xffff|0x7f0000))
    for k in range(0,len(J),64):
        P=J[k:k+64]; A,ta=job(a,P); B,tb=job(b,P); tot[0]+=sum(ta); tot[1]+=sum(tb)
        for q,x,y in zip(P,A,B):
            # so: WRAM, VRAM, $3E $40 $46 (con trỏ, độ dài); $44 bank đích
            if x[0]!=y[0] or x[1]!=y[1] or x[2]!=y[2]:
                i=next((i for i in range(len(x[0])) if x[0][i]!=y[0][i]),None); bad+=1
                if bad<12: print('KHÁC',q[0],hex(q[1]),hex(q[2]),'wram',i and hex(i+0x2000),'vram',x[1]!=y[1],x[2].hex(),y[2].hex())
    print(len(J),'lượt nạp,',bad,'khác; frame gốc/mới:',tot)
