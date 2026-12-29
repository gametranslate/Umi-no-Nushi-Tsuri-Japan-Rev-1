"""Pack-In LZSS (80:91A5 / 80:92C6): u16 size, flag byte LSB first, 1=literal, 0=(pos12, len4+3) with absolute window position mod 4096."""
def dec(r,cpu):
    o=((cpu>>16&0x7f)<<15)|(cpu&0x7fff); s=o; n=r[o]|r[o+1]<<8; o+=2; out=bytearray()
    while len(out)<n:
        f=r[o]; o+=1
        for b in range(8):
            if len(out)>=n: break
            if f>>b&1: out.append(r[o]); o+=1
            else:
                p=r[o]|(r[o+1]>>4)<<8; l=(r[o+1]&15)+3; o+=2
                d=(len(out)-p)&0xfff; d=d or 0x1000; k=len(out)-d
                for i in range(l): out.append(out[k+i] if k+i>=0 else 0)
    return bytes(out[:n]),o-s
def exact(r,cpu):
    """khối thật luôn kết thúc đúng ở byte cuối"""
    o=((cpu>>16&0x7f)<<15)|(cpu&0x7fff); n=r[o]|r[o+1]<<8; o+=2; k=0
    while k<n:
        f=r[o]; o+=1
        for b in range(8):
            if k>=n: break
            if f>>b&1: k+=1; o+=1
            else: k+=(r[o+1]&15)+3; o+=2
    return k==n
def enc(d):
    """greedy, distance <= 0xE00 and never touching the window seam (safe for the VRAM reader)"""
    out=bytearray([len(d)&255,len(d)>>8]); i=0; n=len(d); tab={}
    while i<n:
        fp=len(out); out.append(0); f=0
        for b in range(8):
            if i>=n: break
            best=0;bp=0
            if i+3<=n and (i&0xfff)<0xfe0:
                for j in reversed(tab.get(d[i:i+3],[])[-64:]):
                    if i-j>0xe00: break
                    if (j&0xfff)>=0xfd0: continue
                    l=3
                    while l<18 and i+l<n and j+l<i and d[j+l]==d[i+l]: l+=1
                    if l>best: best=l;bp=j
                    if l==18: break
            if best>=3 and (i&0xfff)+best<=0xfed:
                out+=bytes([bp&255,(bp>>8&15)<<4|(best-3)]); step=best
            else:
                f|=1<<b; out.append(d[i]); step=1
            for k in range(step): tab.setdefault(d[i+k:i+k+3],[]).append(i+k)
            i+=step
        out[fp]=f
    return bytes(out)
