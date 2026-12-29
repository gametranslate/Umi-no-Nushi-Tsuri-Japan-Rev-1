#!/usr/bin/env python3
"""Hộp thoại đã lấp đầy chưa: đo đúng như engine hiển thị (dòng đầu 192 px, sau 184 px, trang 2 dòng), câu có tên/số thử với mọi tên thật.
In: dòng ngắt sớm (từ kế còn vừa), trang cuối chỉ 1-2 từ, một từ lẻ ở dòng cuối.  exit 1 nếu còn ngắt sớm hoặc trang lẻ."""
import csv,sys,re,os,itertools
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import entext as X
IT=X.IT; g=lambda p:[v for k,v in IT.items() if k.startswith(p)]
POOL={'[CE]':g('BAIT'),'[CF]':g('HOOK'),'[D1]':g('RIG'),'[D2]':g('LURE'),'[D3]':g('ROD'),'[D5]':g('FOOD'),'[D6]':g('TOOL'),'[D9]':g('FOE'),'[D8]':[f[1] for f in X.FI if len(f[1])>2],'[CD]':['Ichiro','Mari','Katsuhir','Yoshie'],'[DA]':['5','60','300'],'[D4]':['5','60','300'],'[D7]':['north']}
FIX={'T357':{'[D8]':['Black Sea Bream','Sea Bass'],'[DA]':['100']},'T374':{'[D8]':['Whiting'],'[DA]':['100']},'T377':{'[DA]':['200']},'T586':{'[D8]':['Monkfish']}}
def lines(v,static):
    if static: return X.dialogue(v)
    out=[]
    for para in v.split('/'): out+=X.wrap(para.strip(),X.LINE,None if out else X.LINE1) if para.strip() else [' ']
    return out
R=[r['id'] for r in csv.DictReader(open('data/master.tsv',encoding='utf-8'),delimiter='\t',quoting=3) if r['kind']=='dialogue']
early=page=word=tot=gap=0; ng=0
for i in R:
    v=X.D.get(i)
    if v is None or i in('T505','T579','T609'): continue
    t=sorted(set(re.findall(r'\[\w\w\]',v))); P={**POOL,**FIX.get(i,{})}; seen=[]
    for c in itertools.islice(itertools.product(*[P.get(x,['x']) for x in t]),4000):
        u=v
        for a,b in zip(t,c): u=u.replace(a,b)
        if t: u=X.glue(u)
        L=lines(u,not t); n=len(L); tot+=1
        for k in range(n-1):
            lim=X.LINE1 if k==0 else X.LINE; nw=L[k+1].split(' ')[0]
            if not nw or not L[k].strip(): continue
            hang=k%2 and re.search(r'[.!?]["\')]*$',L[k])                 # cuối trang, hết câu: cố ý
            if '/' not in v and not hang and X.width(L[k]+' '+nw)<=lim: seen.append(('NGẮT SỚM',L))
            if not hang: gap+=lim-X.width(L[k]); ng+=1
        w=L[-1].split(' ')
        if n>1 and n%2 and len(w)<=2 and L[-1]!='The End': seen.append(('TRANG LẺ',L))
        elif n>1 and len(w)==1 and i!='T569': seen.append(('một từ',L))
    for kind in ('NGẮT SỚM','TRANG LẺ','một từ'):
        s=[x for k,x in seen if k==kind]
        if s:
            print(kind,i,'×%d'%len(s),' ¦ '.join(s[0]))
            if kind=='NGẮT SỚM': early+=1
            elif kind=='TRANG LẺ': page+=1
            else: word+=1
print('boxfit: %d câu, %d cách hiển thị | ngắt sớm %d | trang chỉ 1-2 từ %d | dòng cuối một từ %d | chỗ trống trung bình mỗi dòng %.1f px'%(len(R),tot,early,page,word,gap/max(ng,1)))
sys.exit(bool(early or page))
