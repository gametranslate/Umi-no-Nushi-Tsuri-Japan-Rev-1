"""5x7 letters (public classic LCD shapes) for the 8x8 name tags on the notebook maps."""
F="""0000000000 00005F0000 0007000700 147F147F14 242A7F2A12 2313086462 3649562050 0008070300 001C224100 0041221C00 2A1C7F1C2A 08083E0808 0080703000 0808080808 0000606000 2010080402
3E5149453E 00427F4000 7249494946 2141494D33 1814127F10 2745454539 3C4A494931 4121110907 3649494936 464949291E 0000140000 0040340000 0008142241 1414141414 0041221408 0201590906
3E415D594E 7C1211127C 7F49494936 3E41414122 7F4141413E 7F49494941 7F09090901 3E41415173 7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040 7F021C027F 7F0408107F 3E4141413E
7F09090906 3E4151215E 7F09192946 2649494932 03017F0103 3F4040403F 1F2040201F 3F4038403F 6314081463 0304780403 6159494D43 007F414141 0204081020 004141417F 7F3E1C0800 4040404040
0003070800 2054547840 7F28444438 3844444428 384444287F 3854545418 00087E0902 18A4A49C78 7F08040478 00447D4000 2040403D00 7F10284400 00417F4000 7C04780478 7C08040478 3844444438
FC18242418 18242418FC 7C08040408 4854545424 04043F4424 3C4040207C 1C2040201C 3C4030403C 4428102844 4C9090907C 4464544C44 0008364100 0000770000 0041360800 0201020402 3C2623263C""".split()
def font():
    out=bytearray()
    assert len(F)==96
    for g in F:
        c=bytes.fromhex(g); m=[[1]*8 for _ in range(8)]
        for x in range(5):
            for y in range(8):
                if c[x]>>y&1:
                    if m[y][x+1]!=3: m[y][x+1]=3
        for y in range(7,0,-1):
            for x in range(7,0,-1):
                if m[y][x]==1 and m[y-1][x-1]==3: m[y][x]=2
        for r in m:
            p0=p1=0
            for v in r: p0=p0<<1|v&1; p1=p1<<1|v>>1
            out+=bytes([p0,p1])
    return bytes(out)

def fit(s):
    n=2
    for c in s:
        g=bytes.fromhex(F[ord(c)-32]); k=[x for x in range(5) if g[x]]; n+=k[-1]-k[0]+2 if k else 2
    return n<=72
def tags(names):
    """113 x (tile count, 9 tiles): letters packed by their own width"""
    out=bytearray()
    for s in names:
        cols=[0,0]
        for c in s:
            g=bytes.fromhex(F[ord(c)-32]); k=[x for x in range(5) if g[x]]
            cols+=[g[x] for x in range(k[0],k[-1]+1)]+[0] if k else [0,0]
        nt=max(1,(len(cols)+7)//8)
        if not s: nt=1
        assert nt<=9,(s,len(cols))
        w=nt*8; cols=[0]*((w-len(cols))//2)+cols; cols+=[0]*(w-len(cols)); m=[[3 if cols[x]>>y&1 else 1 for x in range(w)] for y in range(8)]
        for y in range(7,0,-1):
            for x in range(w-1,0,-1):
                if m[y][x]==1 and m[y-1][x-1]==3: m[y][x]=2
        t=bytearray()
        for k in range(nt):
            for y in range(8):
                p0=p1=0
                for v in m[y][k*8:k*8+8]: p0=p0<<1|v&1; p1=p1<<1|v>>1
                t+=bytes([p0,p1])
        out+=bytes([nt])+bytes(t).ljust(144,b'\0')
    return bytes(out)
