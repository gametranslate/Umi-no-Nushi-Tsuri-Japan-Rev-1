"""Liệt kê mọi khối LZ game nạp (con trỏ tức thời trong code + bảng con trỏ) từ một ROM."""
import re,os,sys
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
import lz
off=lambda c:((c>>16&0x7f)<<15)|(c&0x7fff)
TAB=[(0x8098FA,8),(0x8098FE,8),(0x80ADE9,4),(0x80AE0D,4),(0x80B10F,4),(0x80B103,4),(0x80B0EB,4),(0x80B0EF,4),(0x81BE33,4),(0x81D976,4),(0x81DEAA,4),(0x83E6D1,4),(0x83E645,4),
     (0x84DF57,8),(0x84DF5B,8),(0x84E14F,12),(0x84E153,12),(0x84E157,12)]
def ok(r,c):
    b=c>>16
    if b==0x8d: return 0                                        # 8D: ảnh thô xen trong bảng 83E6D1, không nén
    if not(0x89<=b<=0xef and c&0x8000 and off(c)<len(r)-2): return 0
    n=r[off(c)]|r[off(c)+1]<<8
    return n if 32<=n<=0xc000 else 0
def scan(r,src=None):
    S={}
    for m in re.finditer(rb'\xa9(..)\x85\x3e\xa9(.)\x00\x85\x40',bytes(r[:0x30000]),re.S): 
        c=m[2][0]<<16|m[1][0]|m[1][1]<<8
        if ok(r,c): S.setdefault(c,[]).append('imm %06X'%m.start())
    for t,s in TAB:
        for k in range(400):
            o=off(t)+k*s; c=r[o]|r[o+1]<<8|r[o+2]<<16
            if c>>16==0x8d and not r[o+3]: continue
            if r[o+3] or not ok(r,c):
                if t in(0x8098FE,0x8098FA) and k<9: continue    # map 0 không có bộ riêng
                break
            S.setdefault(c,[]).append('%06X[%d]'%(t,k))
    return {c:w for c,w in S.items() if lz.exact(r,c)}
def cache(rom,sp):
    """bản đã giải nén cho các khối hay nạp (màn hình, bản đồ, menu) -> bank C9..DE; bảng tra cho adapter/speed.asm"""
    import struct
    S=scan(rom); rank={}
    def pr(w):
        w=w[0]
        if w.startswith('80') or w.startswith('81'): return 0
        if w.startswith('imm'): return 1
        return {'84DF57':3,'84DF5B':3,'83E6D1':4,'83E645':2}.get(w[:6],9)
    NO={0x939329,0x958497,0x93F716,0x95D10A}                     # chỉ cảnh mở đầu dùng: để bộ giải nén nhanh lo
    L=[]
    for c in S:
        k=min(pr([w]) for w in S[c]); d,n=lz.dec(rom,c)
        if c in NO: k=5
        if k<9: L.append((k,c,d+bytes(len(d)&1),n,len(d)))
    if sp.p&1: sp.p+=1
    # xếp khối vào bank (lớn trước, không cắt qua bank nếu được)
    free={b:(sp.p if b==sp.b else 0) for b in range(sp.b,0xdf)}; T=[]
    for k,c,d,n,m in sorted(L,key=lambda x:(x[0],-len(x[2]))):
        if len(d)>0x8000:
            q=[b for b in sorted(free) if free[b]==0 and free.get(b+1)==0]
            if not q: continue
            b=q[-1]; free[b]=0x8000; free[b+1]=len(d)-0x8000; p=0
        else:
            q=[b for b in free if free[b]+len(d)<=0x8000]
            if not q: continue
            b=max(q,key=lambda b:free[b]); p=free[b]; free[b]+=len(d)
        o=((b&0x7f)<<15)+p; rom[o:o+len(d)]=d
        e=off(c)+n; e=(c>>16)+((c&0x7fff)+n>>15)<<16|0x8000|((c&0x7fff)+n&0x7fff); T.append((c,b<<16|0x8000|p,m,e))
    f=lambda n,v: open('tmp/lz_%s.bin'%n,'wb').write(b''.join(struct.pack('<H',x) for x in v))
    f('lo',[t[0]&0xffff for t in T]); f('bk',[t[0]>>16 for t in T]); f('rlo',[t[1]&0xffff for t in T]); f('rbk',[t[1]>>16 for t in T]); f('n',[t[2] for t in T]); f('elo',[t[3]&0xffff for t in T]); f('ebk',[t[3]>>16 for t in T])
    print('khối giải nén sẵn',len(T),'/',len(L),sum(t[2] for t in T),'byte; còn trống',sum(0x8000-v for v in free.values()))
    return T
if __name__=='__main__':
    r=open(sys.argv[1],'rb').read(); S=scan(r); tot=0; import collections; T=collections.Counter()
    for c in sorted(S):
        d,k=lz.dec(r,c); tot+=len(d); T[S[c][0][:6]]+=len(d); print('%06X %5d <- %5d'%(c,len(d),k),S[c][:4],len(S[c]))
    print(len(S),'khối',tot,'byte',T)
