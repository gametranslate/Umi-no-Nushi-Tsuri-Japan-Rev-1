"""Kiểm số dòng/độ rộng các trang tự xuống dòng (sổ câu, báo, thư) theo đúng luật của engine. exit 1 nếu tràn."""
import csv,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import entext as X
bad=[]
for r in csv.DictReader(open('data/master.tsv',encoding='utf-8'),delimiter='\t',quoting=3):
    i,k,e=r['id'],r['kind'],r['en']
    if k=='fish_desc':
        L=e.split('[n]')
        if len(L)>4 or X.width(L[0])>184 or max(map(X.width,L))>232: bad.append((i,'fish_desc',len(L),e))
    elif k=='cooking':
        if X.width(e)>184: bad.append((i,'cooking',X.width(e),e))
    elif k=='news':
        n=int(i[1:]); title=n in(80,82,84,86,89) or 98<=n<=101; L=e.split('[n]')
        w=(115 if n==99 else 112) if title else 240           # T099: longest fish named there is 3 px shorter than [D8]
        if len(L)>(2 if title else 3) or max(map(X.width,L))>w: bad.append((i,'news',len(L),max(map(X.width,L)),e))
    elif k=='letter' or i in('T505','T579','T609'):
        L=e.split('[n]'); n=int(i[1:])
        if len(L)>5 or max(map(X.width,L))>(127 if n in(62,64,67,70) else 224): bad.append((i,'letter',len(L),max(map(X.width,L)),e))
for b in bad: print(b)
print('pagefit: %d lỗi'%len(bad)); sys.exit(bool(bad))
