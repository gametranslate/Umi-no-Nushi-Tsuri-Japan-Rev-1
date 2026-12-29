#!/usr/bin/env python3
"""Engine thật chạy các câu thoại (mặc định: mọi câu có tên/số chèn), ghi từng ký tự và chỗ xuống dòng, so với phép đo của boxfit.  python3 adapter/dlgtrace.py [T357 ...]"""
import sys,os,re,csv
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]
exec(compile(open(H+'/gallery.py',encoding='utf-8').read().split("if __name__=='__main__'")[0],'g','exec'))
import entext as X
if not os.path.exists('tmp/s.sym'):
    import subprocess; shutil.copy(EN,'tmp/s.sfc'); subprocess.run(['../_gt_tools/asar/build/asar/bin/asar','--no-title-check','--fix-checksum=off','--symbols=wla','--symbols-path=tmp/s.sym','adapter/engine.asm','tmp/s.sfc'],capture_output=True)
S={l.split()[1]:int(l[:2],16)<<16|int(l[3:7],16) for l in open('tmp/s.sym') if re.match(r'[0-9A-Fa-f]{2}:[0-9A-Fa-f]{4} ',l)}
DC,NL,SC=S['DrawChar'],S['NewLine'],S['CallScroll']
def model(t):
    o=[]
    for para in t.split('\n'): o+=X.wrap(para.strip(),X.LINE,None if o else X.LINE1) if para.strip() else ['']
    return o
import extract as EX
NAMES={}                                                     # con trỏ tên theo loại: (RAM, danh sách con trỏ, độ dài)
def names():
    d=g.data
    for ram,t in ((0x1d26,'BAIT'),(0x1d3a,'HOOK'),(0x1d60,'RIG'),(0x1d4a,'LURE'),(0x1d78,'ROD'),(0x1d88,'FOOD'),(0x1d92,'TOOL'),(0x1e2a,'FOE')):
        a,stp,_=EX.TABS[t]; L=[]
        for k,v in X.IT.items():
            m=re.match(t+r'_(\d+)$',k)
            if m: o=0x30000+a-0x8000+int(m[1])*stp; L.append((X.width(v),d[o]|d[o+1]<<8))
        NAMES[ram]=sorted(L)
    L=[]
    for f in X.FI:
        if len(f[1])>2: o=0x38000+EX.FISH[0]-0x8000+int(f[0])*EX.FISH[1]; L.append((X.width(f[1]),d[o]|d[o+1]<<8))
    NAMES[0x1d08]=sorted(L)
def run(g,i,n,st,z=0):
    B=0x31b25; d=g.e.data if g.e else out; o=B+2*int(i[1:]); q=B+2*253
    g.load(st); g.force(0x838004,[(0x143a,1),(0xc54,n),(0xc56,n)]+[(a,L[int(z*(len(L)-1))][1]) for a,L in NAMES.items()],1,patch=[(q,d[o]),(q+1,d[o+1])]); e=g.e
    e.watch('x',[DC,NL,SC]); e.events(); L=['']; idle=0
    for k in range(700):
        p(e,0xc54,n); p(e,0xc56,n)
        e.run(2,'a' if k%6<3 else ''); ev=e.events(); idle=0 if ev else idle+1
        for x in ev:
            if x[3]==DC: L[-1]+=chr(x[5]&0xff)
            else: L.append('')
        if 'Is that all right?' in ''.join(L[-2:]): break
    return L
if __name__=='__main__':
    R=[r['id'] for r in csv.DictReader(open('data/master.tsv',encoding='utf-8'),delimiter='\t',quoting=3) if r['kind']=='dialogue' and X.runtime(r['id'])]
    SR=[r for r in csv.DictReader(open('data/master.tsv',encoding='utf-8'),delimiter='\t',quoting=3) if r['kind']=='dialogue' and not X.runtime(r['id']) and r['id'] not in('T505','T579','T609','T253','T258')]
    ids=sys.argv[1:] or R; g=G('en'); g.field((8,40,8)); p(g.e,0x144e,2000); g.e.save('tmp/dt.st'); bad=0
    names()
    for i in ids:
        for n,z in ((5,0),(300,1),(60,.5),(100,.3),(300,.8)):
            L=run(g,i,n,'tmp/dt.st',z); print(i,n,L) if len(ids)<6 else None
            T=[x.replace('`','\u00a0').replace('\x7f','—').rstrip(' ') for x in '\n'.join(L).split('Is that all right?')[0].split('\n')]
            full=' '.join(x.strip() for x in T if x.strip()); m=X.wrap(full,X.LINE,X.LINE1)
            got=[x.strip() for x in T if x.strip()]
            if got!=[x.strip() for x in m] and '/' not in X.D[i]: bad+=1; print('KHÁC',i,n,got,'| đo:',m)
            for a in got:
                if X.width(a)>193: bad+=1; print('TRÀN',i,a)
    ns=0
    if not sys.argv[1:]:                                     # câu không có biến: phải y như master
        for r in SR:
            i=r['id']; ns+=1; L=[x.strip() for x in '\n'.join(run(g,i,5,'tmp/dt.st')).replace('\x7f','—').split('Is that all right?')[0].split('\n') if x.strip()]; m=[x.strip() for x in r['en'].split('[n]') if x.strip()]
            if L!=m: bad+=1; print('KHÁC',i,L,m)
    print('câu cố định:',ns,'| tên thử:',{hex(k):len(v) for k,v in NAMES.items()})
    print('dlgtrace: %d câu × 5 bộ tên/số, lệch %d'%(len(ids),bad)); sys.exit(bool(bad))
