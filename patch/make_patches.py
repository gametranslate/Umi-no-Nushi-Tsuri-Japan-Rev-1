import zlib,os
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'')
import sys
# python make_patches.py clean_japanese.sfc patched_english.sfc
S=open(sys.argv[1],'rb').read();T=open(sys.argv[2],'rb').read()
# --- IPS that writes every byte past 2 MB
def ips(a,b):
    out=bytearray(b'PATCH'); i=0; N=len(a)
    def rec(s,e):
        while s<e:
            if s==0x454f46: s-=1
            l=min(e-s,0xffff)
            if e-s-l and s+l==0x454f46: l-=1
            d=b[s:s+l]
            if l>8 and len(set(d))==1: out.extend(s.to_bytes(3,'big')+b'\0\0'+l.to_bytes(2,'big')+d[:1])
            else: out.extend(s.to_bytes(3,'big')+l.to_bytes(2,'big')+d)
            s+=l
    while i<N:
        if a[i]==b[i]: i+=1; continue
        s=l=i
        while i<N and i-l<6:
            if a[i]!=b[i]: l=i
            i+=1
        rec(s,l+1); i=l+1
    i=N
    while i<len(b):   # split long zero runs from data
        j=i
        while j<len(b) and b[j]==b[i]: j+=1
        if j-i>16: rec(i,j); i=j; continue
        s=i
        while i<len(b):
            j=i
            while j<len(b) and b[j]==b[i]: j+=1
            if j-i>16: break
            i=j
        rec(s,i)
    return bytes(out)+b'EOF'
def ipsap(a,p,fill):
    r=bytearray(a+fill); i=5
    while p[i:i+3]!=b'EOF':
        o=int.from_bytes(p[i:i+3],'big'); l=int.from_bytes(p[i+3:i+5],'big'); i+=5
        if l: d=p[i:i+l]; i+=l
        else: l=int.from_bytes(p[i:i+2],'big'); d=p[i+2:i+3]*l; i+=3
        r[o:o+l]=d
    assert i+3==len(p); return bytes(r)
# --- BPS
def num(n):
    o=bytearray()
    while 1:
        x=n&127; n>>=7
        if n==0: o.append(x|128); return bytes(o)
        o.append(x); n-=1
def bps(a,b):
    o=bytearray(b'BPS1'+num(len(a))+num(len(b))+num(0)); i=0; trel=0; lit=bytearray()
    def fl():
        if lit: o.extend(num((len(lit)-1)<<2|1)+lit); lit.clear()
    while i<len(b):
        j=i
        while j<len(b) and j<len(a) and a[j]==b[j]: j+=1
        if j-i>=8: fl(); o.extend(num((j-i-1)<<2)); i=j; continue
        j=i
        while j<len(b) and b[j]==b[i]: j+=1
        if j-i>=12:
            lit.append(b[i]); fl(); n=j-i-1; d=i-trel; o.extend(num((n-1)<<2|3)+num(abs(d)<<1|(d<0))); trel=i+n; i=j; continue
        lit.append(b[i]); i+=1
    fl(); o+=zlib.crc32(a).to_bytes(4,'little')+zlib.crc32(b).to_bytes(4,'little'); o+=zlib.crc32(o).to_bytes(4,'little'); return bytes(o)
def bpsap(a,p):
    assert p[:4]==b'BPS1' and zlib.crc32(p[:-4])==int.from_bytes(p[-4:],'little') and zlib.crc32(a)==int.from_bytes(p[-12:-8],'little'); i=4
    def rd():
        nonlocal i
        d=0; s=1
        while 1:
            x=p[i]; i+=1; d+=(x&127)*s
            if x&128: return d
            s<<=7; d+=s
    rd(); n=rd(); m=rd(); i+=m; r=bytearray(); sr=tr=0
    while i<len(p)-12:
        x=rd(); l=(x>>2)+1; k=x&3
        if k==0: r+=a[len(r):len(r)+l]
        elif k==1: r+=p[i:i+l]; i+=l
        else:
            y=rd(); y=-(y>>1) if y&1 else y>>1
            if k==2: sr+=y; r+=a[sr:sr+l]; sr+=l
            else:
                tr+=y
                for _ in range(l): r.append(r[tr]); tr+=1
    assert len(r)==n and zlib.crc32(r)==int.from_bytes(p[-8:-4],'little'); return bytes(r)
I=ips(S,T);B=bps(S,T); M=1<<20
for f in(bytes(M),b'\xff'*M,S[:M],os.urandom(M)): assert ipsap(S,I,f)==T
assert bpsap(S,B)==T
n=P+'Umi no Nushi Tsuri (English) v1.1'
open(n+'.ips','wb').write(I);open(n+'.bps','wb').write(B)
print('OK ips',len(I),'bps',len(B),'rom %08X base %08X'%(zlib.crc32(T),zlib.crc32(S)))
