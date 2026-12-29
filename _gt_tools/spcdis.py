import sys
T="""NOP|TCALL 0|SET1 d.0|BBS d.0,r|OR A,d|OR A,!a|OR A,(X)|OR A,[d+X]|OR A,#i|OR dd,ds|OR1 C,m|ASL d|ASL !a|PUSH PSW|TSET1 !a|BRK
BPL r|TCALL 1|CLR1 d.0|BBC d.0,r|OR A,d+X|OR A,!a+X|OR A,!a+Y|OR A,[d]+Y|OR d,#i|OR (X),(Y)|DECW d|ASL d+X|ASL A|DEC X|CMP X,!a|JMP [!a+X]
CLRP|TCALL 2|SET1 d.1|BBS d.1,r|AND A,d|AND A,!a|AND A,(X)|AND A,[d+X]|AND A,#i|AND dd,ds|OR1 C,/m|ROL d|ROL !a|PUSH A|CBNE d,r|BRA r
BMI r|TCALL 3|CLR1 d.1|BBC d.1,r|AND A,d+X|AND A,!a+X|AND A,!a+Y|AND A,[d]+Y|AND d,#i|AND (X),(Y)|INCW d|ROL d+X|ROL A|INC X|CMP X,d|CALL !a
SETP|TCALL 4|SET1 d.2|BBS d.2,r|EOR A,d|EOR A,!a|EOR A,(X)|EOR A,[d+X]|EOR A,#i|EOR dd,ds|AND1 C,m|LSR d|LSR !a|PUSH X|TCLR1 !a|PCALL u
BVC r|TCALL 5|CLR1 d.2|BBC d.2,r|EOR A,d+X|EOR A,!a+X|EOR A,!a+Y|EOR A,[d]+Y|EOR d,#i|EOR (X),(Y)|CMPW YA,d|LSR d+X|LSR A|MOV X,A|CMP Y,!a|JMP !a
CLRC|TCALL 6|SET1 d.3|BBS d.3,r|CMP A,d|CMP A,!a|CMP A,(X)|CMP A,[d+X]|CMP A,#i|CMP dd,ds|AND1 C,/m|ROR d|ROR !a|PUSH Y|DBNZ d,r|RET
BVS r|TCALL 7|CLR1 d.3|BBC d.3,r|CMP A,d+X|CMP A,!a+X|CMP A,!a+Y|CMP A,[d]+Y|CMP d,#i|CMP (X),(Y)|ADDW YA,d|ROR d+X|ROR A|MOV A,X|CMP Y,d|RETI
SETC|TCALL 8|SET1 d.4|BBS d.4,r|ADC A,d|ADC A,!a|ADC A,(X)|ADC A,[d+X]|ADC A,#i|ADC dd,ds|EOR1 C,m|DEC d|DEC !a|MOV Y,#i|POP PSW|MOV d,#i
BCC r|TCALL 9|CLR1 d.4|BBC d.4,r|ADC A,d+X|ADC A,!a+X|ADC A,!a+Y|ADC A,[d]+Y|ADC d,#i|ADC (X),(Y)|SUBW YA,d|DEC d+X|DEC A|MOV X,SP|DIV YA,X|XCN A
EI|TCALL 10|SET1 d.5|BBS d.5,r|SBC A,d|SBC A,!a|SBC A,(X)|SBC A,[d+X]|SBC A,#i|SBC dd,ds|MOV1 C,m|INC d|INC !a|CMP Y,#i|POP A|MOV (X)+,A
BCS r|TCALL 11|CLR1 d.5|BBC d.5,r|SBC A,d+X|SBC A,!a+X|SBC A,!a+Y|SBC A,[d]+Y|SBC d,#i|SBC (X),(Y)|MOVW YA,d|INC d+X|INC A|MOV SP,X|DAS A|MOV A,(X)+
DI|TCALL 12|SET1 d.6|BBS d.6,r|MOV d,A|MOV !a,A|MOV (X),A|MOV [d+X],A|CMP X,#i|MOV !a,X|MOV1 m,C|MOV d,Y|MOV !a,Y|MOV X,#i|POP X|MUL YA
BNE r|TCALL 13|CLR1 d.6|BBC d.6,r|MOV d+X,A|MOV !a+X,A|MOV !a+Y,A|MOV [d]+Y,A|MOV d,X|MOV d+Y,X|MOVW d,YA|MOV d+X,Y|DEC Y|MOV A,Y|CBNE d+X,r|DAA A
CLRV|TCALL 14|SET1 d.7|BBS d.7,r|MOV A,d|MOV A,!a|MOV A,(X)|MOV A,[d+X]|MOV A,#i|MOV X,!a|NOT1 m|MOV Y,d|MOV Y,!a|NOTC|POP Y|SLEEP
BEQ r|TCALL 15|CLR1 d.7|BBC d.7,r|MOV A,d+X|MOV A,!a+X|MOV A,!a+Y|MOV A,[d]+Y|MOV X,d|MOV X,d+Y|MOV dd,ds|MOV Y,d+X|INC Y|MOV Y,A|DBNZ Y,r|STOP""".replace('\n','|').split('|')
assert len(T)==256
import re
def one(m,p):
    t=T[m[p]]; q=p+1
    if 'dd,ds' in t: return t.replace('dd','$%02X'%m[q+1]).replace('ds','$%02X'%m[q]),q+2
    if re.search(r'(?<![A-Z])d.*#i',t) : return t.replace('#i','#$%02X'%m[q]).replace(' d',' $%02X'%m[q+1]),q+2
    if '!a' in t: t=t.replace('!a','$%04X'%(m[q]|m[q+1]<<8)); q+=2
    elif re.search(r'(?<![A-Za-z])m$|/m| m,',t): t=t.replace('m','$%04X.%d'%((m[q]|m[q+1]<<8)&0x1fff,m[q+1]>>5)); q+=2
    elif re.search(r'(?<![A-Za-z])d(?![A-Za-z])',t): t=re.sub(r'(?<![A-Za-z])d(?![A-Za-z])','$%02X'%m[q],t); q+=1
    elif '#i' in t: t=t.replace('#i','#$%02X'%m[q]); q+=1
    elif t.endswith(' u'): t=t[:-1]+'$FF%02X'%m[q]; q+=1
    if t.endswith('r'): o=m[q]; q+=1; t=t[:-1]+'$%04X'%((q+(o-256 if o>127 else o))&0xffff)
    return t,q
def load(rom):
    o=(0x36<<15)+0x82d; m=bytearray(65536); B=[]; 
    while 1:
        n=rom[o]|rom[o+1]<<8; a=rom[o+2]|rom[o+3]<<8; o+=4; B.append((n,a))
        if n==0: break
        m[a:a+n]=rom[o:o+n]; o+=n
    return m,B
if __name__=='__main__':
    m,B=load(open(sys.argv[1],'rb').read()); print([(hex(a),hex(n)) for n,a in B])
    p=int(sys.argv[2],16); e=int(sys.argv[3],16)
    while p<e: t,q=one(m,p); print('%04X %-24s'%(p,t),end='\n' if t.startswith(('RET','JMP','BRA')) or p%4==0 else '  '); p=q
