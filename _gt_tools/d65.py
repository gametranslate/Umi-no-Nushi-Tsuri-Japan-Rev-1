import sys
M="""brk i8|ora (d,x)|cop i8|ora d,s|tsb d|ora d|asl d|ora [d]|php|ora #m|asl A|phd|tsb a|ora a|asl a|ora l|bpl r|ora (d),y|ora (d)|ora (d,s),y|trb d|ora d,x|asl d,x|ora [d],y|clc|ora a,y|inc A|tcs|trb a|ora a,x|asl a,x|ora l,x
jsr a|and (d,x)|jsl l|and d,s|bit d|and d|rol d|and [d]|plp|and #m|rol A|pld|bit a|and a|rol a|and l|bmi r|and (d),y|and (d)|and (d,s),y|bit d,x|and d,x|rol d,x|and [d],y|sec|and a,y|dec A|tsc|bit a,x|and a,x|rol a,x|and l,x
rti|eor (d,x)|wdm i8|eor d,s|mvp mm|eor d|lsr d|eor [d]|pha|eor #m|lsr A|phk|jmp a|eor a|lsr a|eor l|bvc r|eor (d),y|eor (d)|eor (d,s),y|mvn mm|eor d,x|lsr d,x|eor [d],y|cli|eor a,y|phy|tcd|jmp l|eor a,x|lsr a,x|eor l,x
rts|adc (d,x)|per rl|adc d,s|stz d|adc d|ror d|adc [d]|pla|adc #m|ror A|rtl|jmp (a)|adc a|ror a|adc l|bvs r|adc (d),y|adc (d)|adc (d,s),y|stz d,x|adc d,x|ror d,x|adc [d],y|sei|adc a,y|ply|tdc|jmp (a,x)|adc a,x|ror a,x|adc l,x
bra r|sta (d,x)|brl rl|sta d,s|sty d|sta d|stx d|sta [d]|dey|bit #m|txa|phb|sty a|sta a|stx a|sta l|bcc r|sta (d),y|sta (d)|sta (d,s),y|sty d,x|sta d,x|stx d,y|sta [d],y|tya|sta a,y|txs|txy|stz a|sta a,x|stz a,x|sta l,x
ldy #x|lda (d,x)|ldx #x|lda d,s|ldy d|lda d|ldx d|lda [d]|tay|lda #m|tax|plb|ldy a|lda a|ldx a|lda l|bcs r|lda (d),y|lda (d)|lda (d,s),y|ldy d,x|lda d,x|ldx d,y|lda [d],y|clv|lda a,y|tsx|tyx|ldy a,x|lda a,x|ldx a,y|lda l,x
cpy #x|cmp (d,x)|rep i8|cmp d,s|cpy d|cmp d|dec d|cmp [d]|iny|cmp #m|dex|wai|cpy a|cmp a|dec a|cmp l|bne r|cmp (d),y|cmp (d)|cmp (d,s),y|pei d|cmp d,x|dec d,x|cmp [d],y|cld|cmp a,y|phx|stp|jml (a)|cmp a,x|dec a,x|cmp l,x
cpx #x|sbc (d,x)|sep i8|sbc d,s|cpx d|sbc d|inc d|sbc [d]|inx|sbc #m|nop|xba|cpx a|sbc a|inc a|sbc l|beq r|sbc (d),y|sbc (d)|sbc (d,s),y|pea a|sbc d,x|inc d,x|sbc [d],y|sed|sbc a,y|plx|xce|jsr (a,x)|sbc a,x|inc a,x|sbc l,x""".replace('\n','|').split('|')
assert len(M)==256
import re
def dis(r,o,pc,end,m=1,x=0):
    while pc<end:
        op=r[o]; t=M[op]; q=o+1; g=lambda n:int.from_bytes(r[q:q+n],'little')
        n,s=0,t
        if '#m' in t: n=1 if m else 2; s=t.replace('#m','#$%0*X'%(2*n,g(n)))
        elif '#x' in t: n=1 if x else 2; s=t.replace('#x','#$%0*X'%(2*n,g(n)))
        elif 'i8' in t: n=1; s=t.replace('i8','#$%02X'%g(1))
        elif 'mm' in t: n=2; s=t[:4]+'$%04X'%g(2)
        elif t.endswith(' rl'): n=2; v=g(2); s=t[:-2]+'$%04X'%((pc+3+v)&0xffff)
        elif t.endswith(' r'): n=1; v=g(1); s=t[:-1]+'$%04X'%((pc+2+(v-256 if v>127 else v))&0xffff)
        else:
            a,_,b=t.partition(' ')
            for k,c in ((3,'l'),(2,'a'),(1,'d')):
                if re.search(r'(?<![a-z])%s(?![a-z])'%c,b): n=k; s=a+' '+re.sub(r'(?<![a-z])%s(?![a-z])'%c,'$%0*X'%(2*k,g(k)),b); break
        if op==0xc2: m,x=m&~(g(1)>>5&1),x&~(g(1)>>4&1)
        if op==0xe2: m,x=m|(g(1)>>5&1),x|(g(1)>>4&1)
        print('%04X %-18s'%(pc,s),end='\n' if op in(0x60,0x6b,0x4c,0x80,0x82,0x40) else ' '); o+=1+n; pc+=1+n
    print()
if __name__=='__main__':
    r=open(sys.argv[1],'rb').read(); a=int(sys.argv[2],16); e=int(sys.argv[3],16); dis(r,((a>>16&0x7f)<<15)|a&0x7fff,a&0xffff,e&0xffff,*(int(c) for c in sys.argv[4:]))
