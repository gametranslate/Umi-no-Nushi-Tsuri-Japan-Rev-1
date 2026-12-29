import sys,glob
OPS="""brk:i8 ora:(d,x) cop:i8 ora:s tsb:d ora:d asl:d ora:[d] php: ora:#m asl:A phd: tsb:a ora:a asl:a ora:al
bpl:r8 ora:(d),y ora:(d) ora:(s),y trb:d ora:d,x asl:d,x ora:[d],y clc: ora:a,y inc:A tcs: trb:a ora:a,x asl:a,x ora:al,x
jsr:a and:(d,x) jsl:al and:s bit:d and:d rol:d and:[d] plp: and:#m rol:A pld: bit:a and:a rol:a and:al
bmi:r8 and:(d),y and:(d) and:(s),y bit:d,x and:d,x rol:d,x and:[d],y sec: and:a,y dec:A tsc: bit:a,x and:a,x rol:a,x and:al,x
rti: eor:(d,x) wdm:i8 eor:s mvp:mv eor:d lsr:d eor:[d] pha: eor:#m lsr:A phk: jmp:a eor:a lsr:a eor:al
bvc:r8 eor:(d),y eor:(d) eor:(s),y mvn:mv eor:d,x lsr:d,x eor:[d],y cli: eor:a,y phy: tcd: jml:al eor:a,x lsr:a,x eor:al,x
rts: adc:(d,x) per:r16 adc:s stz:d adc:d ror:d adc:[d] pla: adc:#m ror:A rtl: jmp:(a) adc:a ror:a adc:al
bvs:r8 adc:(d),y adc:(d) adc:(s),y stz:d,x adc:d,x ror:d,x adc:[d],y sei: adc:a,y ply: tdc: jmp:(a,x) adc:a,x ror:a,x adc:al,x
bra:r8 sta:(d,x) brl:r16 sta:s sty:d sta:d stx:d sta:[d] dey: bit:#m txa: phb: sty:a sta:a stx:a sta:al
bcc:r8 sta:(d),y sta:(d) sta:(s),y sty:d,x sta:d,x stx:d,y sta:[d],y tya: sta:a,y txs: txy: stz:a sta:a,x stz:a,x sta:al,x
ldy:#x lda:(d,x) ldx:#x lda:s ldy:d lda:d ldx:d lda:[d] tay: lda:#m tax: plb: ldy:a lda:a ldx:a lda:al
bcs:r8 lda:(d),y lda:(d) lda:(s),y ldy:d,x lda:d,x ldx:d,y lda:[d],y clv: lda:a,y tsx: tyx: ldy:a,x lda:a,x ldx:a,y lda:al,x
cpy:#x cmp:(d,x) rep:i8 cmp:s cpy:d cmp:d dec:d cmp:[d] iny: cmp:#m dex: wai: cpy:a cmp:a dec:a cmp:al
bne:r8 cmp:(d),y cmp:(d) cmp:(s),y pei:d cmp:d,x dec:d,x cmp:[d],y cld: cmp:a,y phx: stp: jml:[a] cmp:a,x dec:a,x cmp:al,x
cpx:#x sbc:(d,x) sep:i8 sbc:s cpx:d sbc:d inc:d sbc:[d] inx: sbc:#m nop: xba: cpx:a sbc:a inc:a sbc:al
beq:r8 sbc:(d),y sbc:(d) sbc:(s),y pea:a sbc:d,x inc:d,x sbc:[d],y sed: sbc:a,y plx: xce: jsr:(a,x) sbc:a,x inc:a,x sbc:al,x""".split()
assert len(OPS)==256
L={'':0,'A':0,'i8':1,'r8':1,'r16':2,'mv':2,'s':1,'(s),y':1}
def oplen(m,M,X):
    if m=='#m': return 1 if M else 2
    if m=='#x': return 1 if X else 2
    if m in L: return L[m]
    if m.startswith('al'): return 3
    if 'a' in m: return 2
    return 1
def off(a): return ((a>>16&0x7f)<<15)|(a&0x7fff)
def dis(rom,a,M=1,X=1,n=60,end=None,stop=False):
    out=[]
    for _ in range(n):
        o=off(a); b=rom[o]; mn,m=OPS[b].split(':'); l=oplen(m,M,X); v=int.from_bytes(rom[o+1:o+1+l],'little')
        if m=='r8': t='$%06X'%((a&0xff0000)|((a+2+(v-256 if v>127 else v))&0xffff))
        elif m=='r16': t='$%06X'%((a&0xff0000)|((a+3+v)&0xffff))
        elif m in('','A'): t=m
        elif m[0]=='#' or m=='i8': t='#$%0*X'%(l*2,v)
        else:
            h='$%0*X'%(l*2,v); t=m.replace('al',h) if 'al' in m else m.replace('a',h) if 'a' in m and m!='mv' else m.replace('d',h) if 'd' in m else h if m=='mv' else m.replace('s',h+',s')
        out.append('%06X %-11s %s %s %s'%(a,rom[o:o+1+l].hex(' '),'mM'[1-M]+'xX'[1-X],mn,t))
        if mn=='rep': M,X=(0 if v&32 else M),(0 if v&16 else X)
        if mn=='sep': M,X=(1 if v&32 else M),(1 if v&16 else X)
        a+=1+l
        if end and a>=end: break
        if stop and mn in('rts','rtl','rti','jmp','jml','bra','brl'): break
    return out
if __name__=='__main__':
    rom=open(sys.argv[5] if len(sys.argv)>5 else glob.glob('rom/*.sfc')[0],'rb').read()
    a=int(sys.argv[1],16); fl=sys.argv[2] if len(sys.argv)>2 else '11'; n=int(sys.argv[3]) if len(sys.argv)>3 else 60
    e=int(sys.argv[4],16) if len(sys.argv)>4 and sys.argv[4]!='-' else None
    print('\n'.join(dis(rom,a,int(fl[0]),int(fl[1]),9999 if e else n,e)))
