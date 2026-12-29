import glob,sys
from dis65 import OPS,oplen,off,dis
rom=open(glob.glob('rom/*.sfc')[0],'rb').read()
fl={}  # addr->(M,X)
import struct
w=lambda a: struct.unpack_from('<H',rom,off(a))[0]
work=[(0x800000|w(0x00fffc),1,1),(0x800000|w(0x00ffea),0,0),(0x800000|w(0x00ffee),0,0)]
def trace(work):
    while work:
        a,M,X=work.pop()
        while True:
            if a in fl or (a&0xffff)<0x8000 or (a>>16&0x7f)>0x3f: break
            fl[a]=(M,X); o=off(a); mn,m=OPS[rom[o]].split(':'); l=oplen(m,M,X); v=int.from_bytes(rom[o+1:o+1+l],'little'); bk=a&0xff0000
            if mn=='rep': M,X=(0 if v&32 else M),(0 if v&16 else X)
            if mn=='sep': M,X=(1 if v&32 else M),(1 if v&16 else X)
            if m=='r8':
                t=bk|((a+2+(v-256 if v>127 else v))&0xffff); work.append((t,M,X))
                if mn=='bra': break
            elif m=='r16' and mn=='brl': work.append((bk|((a+3+v)&0xffff),M,X)); break
            elif mn in('jsr','jmp') and m=='a': 
                work.append((bk|v,M,X)); 
                if mn=='jmp': break
            elif mn in('jsl','jml') and m=='al': 
                work.append((v|0x800000,M,X)); 
                if mn=='jml': break
            elif mn in('jsr','jmp') and '(a,x)' in m:
                t=bk|v; lim=0xffff
                k=0
                while k<200:
                    e=w(t+2*k)
                    if e<0x8000 or (t+2*k)&0xffff>=lim: break
                    if e>v: lim=min(lim,e)
                    if (bk|(t+2*k)) in fl: break
                    work.append((bk|e,M,X)); k+=1
                if mn=='jmp': break
            elif mn in('rts','rtl','rti','stp','brk','cop','wdm') or mn in('jmp','jml'): break
            a+=1+l
trace(work)
out=open('tmp/dis.txt','w')
n=0
for bank in (0x80,0x81,0x82,0x83,0x84,0x85):
    a=bank<<16|0x8000; M=X=0; end=bank<<16|0xffff
    while a<=end:
        if a in fl: M,X=fl[a]; mark=' '
        else: mark='~'
        o=off(a); mn,m=OPS[rom[o]].split(':'); l=oplen(m,M,X)
        # do not overlap a known start
        if mark=='~' and any((a+k) in fl for k in range(1,1+l)):
            out.write('%06X~db %02X\n'%(a,rom[o])); a+=1; continue
        ln=dis(rom,a,M,X,1)[0]; out.write(ln[:6]+mark+' '.join(ln[19:].split()[1:])+'\n'); n+=mark==' '
        if mark=='~':
            v=rom[o+1] if o+1<len(rom) else 0
            if mn=='rep': M,X=(0 if v&32 else M),(0 if v&16 else X)
            if mn=='sep': M,X=(1 if v&32 else M),(1 if v&16 else X)
        a+=1+l
print(len(fl),n)
