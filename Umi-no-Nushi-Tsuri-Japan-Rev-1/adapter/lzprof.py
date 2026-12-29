"""Đếm frame game đứng chờ giải nén, theo từng khối, khi chạy gallery/playtest.  python3 adapter/lzprof.py"""
import sys,os,collections,json,bisect,io,contextlib
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]
GF=H+'/gallery.py'; exec(compile(open(GF,encoding='utf-8').read().split("\nif __name__=='__main__'")[0],'g','exec'))
import lz,lzscan
zS=lzscan.scan(out); zB=sorted((lzscan.off(c),lzscan.off(c)+lz.dec(out,c)[1],c) for c in zS); zK=[b[0] for b in zB]; zC=collections.Counter(); zC2=collections.Counter(); last=[None]
o0=Emu.run
def run(s,n=1,k=''):
    for _ in range(n):
        o0(s,1,k); r=s.ram; a=int(r[0x3e])|int(r[0x3f])<<8|int(r[0x40])<<16
        if a!=last[0] and 0x89<=a>>16<=0xdf:
            i=bisect.bisect(zK,lzscan.off(a))-1
            if i>=0 and lzscan.off(a)<=zB[i][1]+1: zC[zB[i][2]]+=1
        last[0]=a
Emu.run=run

g=G('en'); G.shot=lambda s,cap,idn=None:s.e.run(72); zT=collections.Counter()
for k,t,n,f in GR:
    zC.clear(); g.grp=k; f(g); zT.update(zC); print(k,sum(zC.values()),*['%06X:%d'%x for x in sorted(zC.items(),key=lambda q:-q[1])[:14]],flush=True)
json.dump({'%06X'%a:n for a,n in zT.items()},open('tmp/lzprof.json','w'))
