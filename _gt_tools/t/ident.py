import sys; sys.path[:0]=['tmp','adapter']; import lz, res, numpy as np, struct,glob
r=open(glob.glob('rom/*.sfc')[0],'rb').read()
C={}
for a in list(res.R)+[]:
    d,_=lz.dec(r,a)
    if len(d) in(0x800,0x1000,0x400): C[a]=np.frombuffer(d,'<u2')
def tab(a,n,step=4):
    out=[]
    for i in range(n):
        o=((a>>16&0x7f)<<15)|(a&0x7fff); lo,bk=struct.unpack_from('<HH',r,o+i*step); out.append(bk<<16|lo)
    return out
def ident(m):
    b=[]
    for a,d in C.items():
        for p in range(len(d)//1024):
            k=int((d[p*1024:p*1024+1024]==m.flatten()).sum()); nz=int(((d[p*1024:p*1024+1024]==m.flatten())&(m.flatten()&0x3ff!=0)).sum()); b.append((nz,k,'%06X/%d'%(a,p)))
    return sorted(b)[-2:]
