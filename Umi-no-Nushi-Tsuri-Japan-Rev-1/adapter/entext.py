"""data/en/*.txt -> {id: en} with [n] line breaks measured in pixels."""
import re
import json,re,os,glob
W=json.load(open('fonts/FE5/font_widths.json')); W=W.get('widths',W) if isinstance(W,dict) else W
def wpx(s): return sum(W.get(c,6) for c in s)
def load():
    D={}
    for f in ('dialog1','dialog2','dialog3','news'):
        for l in open('data/en/%s.txt'%f,encoding='utf-8'):
            if '|' in l: k,v=l.rstrip('\n').split('|',1); D[k]=v
    IT={}
    for l in open('data/en/items.txt',encoding='utf-8'):
        k,v=l.rstrip('\n').split('|',1); IT[k]=v
    FI=[l.rstrip('\n').split('|') for l in open('data/en/fish.txt',encoding='utf-8')]
    CK=dict(l.rstrip('\n').split('|',1) for l in open('data/en/cook.txt',encoding='utf-8'))
    return D,IT,FI,CK
D,IT,FI,CK=load()
mx=lambda p:max(wpx(v) for k,v in IT.items() if k.startswith(p))
PLACES=[D['T%03d'%i] for i in range(182,189)]
TOK={'[CD]':64,'[CE]':mx('BAIT'),'[CF]':mx('HOOK'),'[D1]':mx('RIG'),'[D2]':mx('LURE'),'[D3]':mx('ROD'),'[D4]':28,'[D5]':mx('FOOD'),'[D6]':mx('TOOL'),'[D7]':30,'[D8]':max(wpx(f[1]) for f in FI),'[D9]':mx('FOE'),'[DA]':28,'[DB]':max(map(wpx,PLACES))}
def width(s):
    n=0
    for t in re.findall(r'\[\w+\]|.',s): n+=TOK.get(t,0) if len(t)>1 else W.get({'\u00a0':' ','\x02':'/'}.get(t,t),6)
    return n
def wrap(s,lim,first=None):
    out=[]
    for para in s.split('/'):
        if not para.strip(): out.append(' '); continue
        cur=''
        for w in para.strip().split(' '):
            t=(cur+' '+w) if cur else w; L=first if (first and not out) else lim
            if width(t)<=L or not cur: cur=t
            else: out.append(cur); cur=w
        out.append(cur)
    return out
def glue(v): return re.sub(r'(\d|\]) (?=(yen|cm|m|km/h)\b)','\\1\u00a0',v)       # number + unit stay together
WEAK={'a','an','the','of','to','in','on','at','and','or','for','with','my','your','but','so','if','is','are','be','i','it','we','they','from','into','by','as','his','her','its','our','no'}
LINE1,LINE=192,184            # hộp thoại: dòng đầu dùng hết 24 ô; các dòng sau đứng ở hàng dưới, 8 px cuối là mũi tên
def cost(line,gap):
    """giá của một chỗ xuống dòng, tính bằng px bỏ trống. Lấp đầy là chính; chỉ nhường <= ~1 từ ngắn để câu ngắt êm hơn"""
    l=line[-1]; p=gap+max(0,gap-24)           # khoảng trống lớn phạt gấp đôi: không dồn chỗ trống vào một dòng
    if re.sub(r'\W','',l).lower() in WEAK and l[-1].isalnum(): p+=16
    if len(line)>1 and l[-1] not in '.!?,;:"' and line[-2][-1] in '.!?': p+=24        # chữ đầu câu bị bỏ lại cuối dòng
    if l[-1] in '.!?,': p-=4
    return p
def fill(w,lim,first,row=0):
    """ít dòng nhất, các dòng đầu đầy nhất; dòng cuối không chỉ còn 1-2 từ (nặng hơn khi phải cuộn sang dòng mới)"""
    import functools
    n=len(wrap(' '.join(w),lim,first))
    @functools.lru_cache(None)
    def go(i,k):
        L=first if (first and i==0) else lim
        if k==1:
            x=width(' '.join(w[i:]))
            if x>L: return (1e9,())
            orphan=n>1 and len(w)-i<=2 and x<lim*0.4
            return ((90 if row+n>2 else 40 if len(w)-i==1 else 12) if orphan else 0,(len(w),))
        r=(1e9,())
        for j in range(i+1,len(w)-k+2):
            x=width(' '.join(w[i:j]))
            if x>L: break
            c,t=go(j,k-1); c+=cost(w[i:j],L-x)
            if c<r[0]: r=(c,(j,)+t)
        return r
    c,t=go(0,n)
    if c>=1e9: return wrap(' '.join(w),lim,first)
    o=[]; p=0
    for j in t: o.append(' '.join(w[p:j])); p=j
    return o
def soft(v,lim,first=None):
    out=[]; v=glue(v).replace('km/h','km\x02h')
    for para in v.split('/'):
        if not para.strip(): out.append(' '); continue
        g=wrap(para.strip(),lim,None if out else first)         # lấp đầy; chỉ chia lại khi dòng cuối còn đúng một từ
        out+=g if len(g)<2 or len(g[-1].split())>1 else fill(para.strip().split(' '),lim,None if out else first,len(out))
    return [x.replace('\u00a0',' ').replace('\x02','/') for x in out]
def pagebreak(L,lim):
    """cuối trang (dòng chẵn) chỉ còn 1-2 từ đầu của câu mới: đưa sang trang sau, nếu không phải thêm trang và trang cuối không lẻ chữ"""
    L=list(L); q=1
    while q<len(L)-1:
        m=re.match(r'(.*[.!?]["\')]*) (\S+( \S+)?)$',L[q])
        if m and not re.search(r'[.!?]["\')]*$',L[q]):
            N=wrap(m[2]+' '+' '.join(L[q+1:]),lim)
            if (q+2+len(N))//2<=(len(L)+1)//2 and not((q+1+len(N))%2 and len(N[-1].split())<=2): L=L[:q]+[m[1]]+N
        q+=2
    return L
def dialogue(v):
    """hộp thoại: mỗi dòng lấy hết số từ còn vừa. Câu nào vì thế mà lẻ 1-2 chữ ở trang cuối thì viết lại câu (adapter/boxfit.py báo)"""
    out=[]
    for para in glue(v).replace('km/h','km\x02h').split('/'): out+=[' '] if not para.strip() else wrap(para.strip(),LINE,None if out else LINE1)
    return [x.replace('\u00a0',' ').replace('\x02','/') for x in (pagebreak(out,LINE) if '/' not in v else out)]
def runtime(i,v=None):
    """câu có tên/số chèn vào: ROM chỉ giữ chỗ xuống dòng cố ý, engine tự xuống dòng theo tên thật"""
    v=D.get(i) if v is None else v
    if i[0]!='T' or v is None or not re.search(r'\[[CD][0-9A-F]\]',v): return None
    return '[n]'.join(x.strip() or ' ' for x in v.split('/'))
def en(i,kind,jp):
    if i[0]=='T':
        v=D.get(i)
        if v is None: return None
        if i in('T505','T579','T609'): kind='letter'            # drawn on letter paper
        if kind=='dialogue': return '[n]'.join(dialogue(v))
        if kind=='news':
            n=int(i[1:]); title=n in(80,82,84,86,89) or 98<=n<=101
            return '[n]'.join(wrap(v,115 if n==99 else 112) if title else soft(v,240))
        if kind=='letter': return '[n]'.join(wrap(v,224))
        return v
    if i[0]=='I': return IT[i[2:]]
    n=int(i[1:4]); r=FI[n]; assert int(r[0])==n
    if i[-1]=='N': return r[1]
    if i[-1]=='A': return r[2] or None
    if i[-1]=='D': return '[n]'.join(soft(r[3],232,184))
    return CK.get(jp)
