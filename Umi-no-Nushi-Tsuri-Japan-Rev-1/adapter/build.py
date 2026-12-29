"""Build: ROM sạch + data/master.tsv -> build/out/Umi no Nushi Tsuri (English).sfc + .ips/.bps (ghi đè)."""
import glob,struct,sys,os,json,re,subprocess,zlib
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); os.chdir(os.path.join(H,'..'))
from tbl import *; import extract as X
ASAR='../_gt_tools/asar/build/asar/bin/asar'
OUT='build/out/Umi no Nushi Tsuri (English)'
os.makedirs('tmp',exist_ok=True); os.makedirs('build/out',exist_ok=True)
src=open(glob.glob('rom/*.sfc')[0],'rb').read()
assert zlib.crc32(src)==0xC985F568
rom=bytearray(src)+bytearray(0x100000)
off=lambda a:((a>>16&0x7f)<<15)|(a&0x7fff)
# ---------- font ----------
EXTRA={0x7f:0xfe,0x60:0x20}            # 0x7F = em dash, 0x60 = khoảng trắng không ngắt dòng (số + đơn vị)
FJ=json.load(open('fonts/FE5/font.json')); G={int(g['code'],16):g for g in FJ['glyphs']}
def glyph(c): return G[EXTRA.get(c,c)]
def fontbanks():
    W=bytearray(); banks=[bytearray(b'\0'*0x8000) for _ in range(4)]
    for i in range(96): W.append(glyph(0x20+i)['advance'])
    W+=bytes(32)
    for mono in (0,1):
        for s in range(8):
            for i in range(96):
                rows=glyph(0x20+i)['rows']; b=bytearray(64)
                for y in range(16):
                    st=sh=0
                    for x in range(8):
                        p=rows[y][x]
                        if p=='2': st|=0x8000>>(x+s)
                        elif p=='3' and not mono: sh|=0x8000>>(x+s)
                    setm=st|sh; clr=0xffff^sh
                    b[y]=setm>>8; b[16+y]=setm&255; b[32+y]=clr>>8; b[48+y]=clr&255
                o=(s&3)*0x2000+i*64; banks[mono*2+(s>>2)][o:o+64]=b
    open('tmp/widths.bin','wb').write(W)
    X_=bytearray()                                           # bề rộng nét*2 + cờ có nét ở hàng 2/13/14/15
    for i in range(96):
        r=glyph(0x20+i)['rows']; X_.append(2*max([x+1 for q in r for x in range(8) if q[x] in '23'],default=0)|any(q[x] in '23' for y in (2,13,14,15) for q in [r[y]] for x in range(8)))
        assert not any(c in '23' for y in (0,1) for c in r[y])
    open('tmp/glyphext.bin','wb').write(X_+bytes(32))
    for k,b in enumerate(banks): open('tmp/font%d.bin'%k,'wb').write(b)
fontbanks()
sys.modules.setdefault('build',sys.modules[__name__])
# ---------- text ----------
def enc(s):
    assert '`' not in s,s
    out=bytearray(); i=0
    s=s.replace('—','\x7f').replace('’',"'").replace('“','"').replace('”','"').replace('…','...').replace('\u00a0','`')
    while i<len(s):
        if s[i]=='[':
            j=s.index(']',i); t=s[i+1:j]; i=j+1
            out.append(0xcc if t=='n' else int(t,16)); continue
        c=ord(s[i]); assert 0x20<=c<0x80,(s,s[i]); out.append(c); i+=1
    return bytes(out)+b'\0'
def dectxt(b,o):
    s=''
    while b[o]:
        c=b[o]; s+='[n]' if c==0xcc else ('—' if c==0x7f else ' ' if c==0x60 else chr(c)) if 0x20<=c<0x80 else '[%02X]'%c; o+=1
    return s
def master():
    M={}
    for l in open('data/master.tsv',encoding='utf-8').read().split('\n')[1:]:
        if l: f=l.split('\t'); M[f[0]]=(f[4],f[5],f[3])
    return M
M=master(); TEST='--test' in sys.argv
def en(i):
    jp,e,k=M[i]
    if e and e!='=': return e
    return i if TEST or True else jp
class Bank:
    def __init__(s,b): s.b=b; s.d=bytearray(b'\0'); s.c={}      # first byte 0 = empty string
    def add(s,x):
        if x not in s.c:
            s.c[x]=len(s.d); s.d+=x
            assert len(s.d)<=0x8000,'bank %02X full'%s.b
        return s.c[x]
A,Bk,F=Bank(0xC4),Bank(0xC5),Bank(0xC6)
def add86(x):
    """bank A first, then bank B (pointer < $8000)"""
    if x in A.c or len(A.d)+len(x)<=0x7f00: return A.add(x)|0x8000
    return Bk.add(x)
PTR={}; RT={}
import entext
def pw(o,v): rom[o:o+2]=struct.pack('<H',v)
import ui
SPECIAL=ui.special(); SPECIAL.update(ui.layout(M)); ui.bins()          # keyboards, positioned menu strings
for i,p,jp in X.rows(src):
    if jp is None: continue
    if i in SPECIAL: t=SPECIAL[i]
    elif i in M:
        t=en(i); q=entext.runtime(i) if M[i][2]=='dialogue' else None
        if q:                                                # engine tự xuống dòng theo tên thật
            assert q.replace('[n]',' ').split()==t.replace('[n]',' ').split(),(i,q,t); RT[i]=t; t=q
    else: t=jp.strip() and i or ' '
    if i in RT or i[0]=='I': t=entext.glue(t)
    b=enc(t)
    if i[0]=='T': v=add86(b); pw(X.B6+0x1b25+2*int(i[1:]),v)
    elif i[0]=='I':
        _,t_,n=i.split('_'); a,st,_n=X.TABS[t_]; v=add86(b); pw(X.B6+a-0x8000+int(n)*st,v)
    else:
        v=F.add(b)|0x8000; pw(X.B7+X.FISH[0]-0x8000+int(i[1:4])*X.FISH[1]+2*'NADC'.index(i[-1]),v)
    PTR[i]=(v,)
for b in (A,Bk,F): rom[off(b.b<<16|0x8000):off(b.b<<16|0x8000)+len(b.d)]=b.d
print('text banks',[hex(len(b.d)) for b in (A,Bk,F)])
# ---------- UI/graphics ----------
if 1:
    SP=ui.apply(rom,src,M,en,off)
    import lzscan; lzscan.cache(rom,SP)
# ---------- code ----------
rom[0x7fd7]=0x0c
assert rom[0x995b:0x9963]==bytes.fromhex('4038e044e0220000'); rom[0x995b:0x9963]=b'Funetaro'   # tên bí mật ふね太郎 (81:98EB so 8 byte tên em trai)
fn=OUT+'.sfc'; open(fn,'wb').write(rom)
q=subprocess.run([ASAR,'--no-title-check','--fix-checksum=off','adapter/engine.asm',fn],capture_output=True,text=True)
print(q.stdout.strip(),q.stderr); 
if q.returncode or 'error' in q.stdout+q.stderr: os.path.exists(fn) and os.remove(fn); sys.exit('asar error')
rom=bytearray(open(fn,'rb').read()); assert len(rom)==0x300000,hex(len(rom))
import spcfix; spcfix.apply(rom)          # treo khi load savestate trên bsnes
rom[0x7fdc:0x7fe0]=b'\xff\xff\0\0'
cs=(sum(rom[:0x200000])+2*sum(rom[0x200000:]))&0xffff
rom[0x7fdc:0x7fe0]=struct.pack('<HH',cs^0xffff,cs); open(fn,'wb').write(rom)
# ---------- patch ----------
def ips(a,b):
    out=bytearray(b'PATCH'); a=a+bytes(len(b)-len(a)); i=0; n=len(b)
    while i<n:
        if a[i]==b[i]: i+=1; continue
        s=i; l=i
        while i<n and i-s<0xffff and (i-l)<6:
            if a[i]!=b[i]: l=i
            i+=1
        e=l+1
        if s==0x454f46: s-=1
        out+=s.to_bytes(3,'big')+(e-s).to_bytes(2,'big')+b[s:e]; i=e
    if b[-1]==0 : out+=(n-1).to_bytes(3,'big')+b'\0\1'+b[-1:]
    return bytes(out)+b'EOF'
def ips_apply(a,p):
    a=bytearray(a); i=5
    while p[i:i+3]!=b'EOF':
        o=int.from_bytes(p[i:i+3],'big'); l=int.from_bytes(p[i+3:i+5],'big'); i+=5
        if len(a)<o+l: a+=bytes(o+l-len(a))
        a[o:o+l]=p[i:i+l]; i+=l
    return bytes(a)
P=ips(src,bytes(rom)); assert ips_apply(src,P)==bytes(rom); open(OUT+'.ips','wb').write(P)
print('ROM %08X'%zlib.crc32(rom),'ips',len(P))
# ---------- readback ----------
def posread(s): 
    b=enc(s); return dectxt(b,0)
nr=bytes(rom); C=type('R',(),{})
def t86(p): return dectxt(nr,off((0xC4 if p>=0x8000 else 0xC5)<<16|0x8000|p))
with open('build/readback.tsv','w',encoding='utf-8',newline='\n') as f:
    f.write('id\ttext\n')
    for i in M:
        if i in SPECIAL: t=en(i) if dectxt(nr,off((0xC4 if X.w(nr,X.B6+0x1b25+2*int(i[1:]))>=0x8000 else 0xC5)<<16|0x8000|X.w(nr,X.B6+0x1b25+2*int(i[1:]))))==posread(SPECIAL[i]) else 'MISMATCH'
        elif i[0]=='T': p=X.w(nr,X.B6+0x1b25+2*int(i[1:])); t=t86(p)
        elif i[0]=='I': _,t_,n=i.split('_'); a,st,_n=X.TABS[t_]; t=t86(X.w(nr,X.B6+a-0x8000+int(n)*st))
        else: t=dectxt(nr,off(0xC60000|X.w(nr,X.B7+X.FISH[0]-0x8000+int(i[1:4])*X.FISH[1]+2*'NADC'.index(i[-1]))))
        if i in RT: t=RT[i] if t==entext.runtime(i) else 'MISMATCH '+t
        f.write(i+'\t'+t+'\n')
