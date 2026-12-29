import sys,re,glob; sys.path[:0]=['adapter','tmp']; import lz
r=open(glob.glob('rom/*.sfc')[0],'rb').read()
L=[l.strip() for l in open('tmp/dis.txt')]
R={}
for i,l in enumerate(L):
    m=re.search(r'jsl \$8085(D0|CC)$',l)
    if not m: continue
    lo=bk=dst=None
    for j in range(i-1,i-16,-1):
        q=L[j][7:]
        def imm(k): 
            z=re.match(r'lda #\$([0-9A-F]{4})',L[k][7:]); return int(z[1],16) if z else L[k][7:]
        if q=='sta $3E' and lo is None: lo=imm(j-1); la=L[j-1][:6]
        if q=='sta $40' and bk is None: bk=imm(j-1); ba=L[j-1][:6]
        if q=='sta $42' and dst is None: dst=imm(j-1)
    if isinstance(lo,int) and isinstance(bk,int): R.setdefault(bk<<16|lo,[]).append((l[:6],m[1],dst if isinstance(dst,str) or dst is None else '%04X'%dst))
    else: print('dyn',l[:6],lo,bk,dst)
if __name__=='__main__':
    for k,v in sorted(R.items()):
        try: d,n=lz.dec(r,k); e=lz.enc(d); ok=lz.dec(e+b'\0'*9,0x8000)[0]==d
        except Exception as x: print('%06X'%k,'ERR',x,v); continue
        print('%06X raw %5X comp %5X re %5X %s'%(k,len(d),n,len(e),ok),v[:6])
