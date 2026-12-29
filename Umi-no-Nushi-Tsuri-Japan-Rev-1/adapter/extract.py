"""ROM sạch -> data/master.tsv. IDs: T000-T710 (bảng con trỏ 86:9B25), I<table>_<n> (tên đồ), F<n>_<N|A|D|C> (từ điển cá)."""
import glob,struct,sys,os,csv
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tbl import *
B6,B7=0x30000,0x38000
DATA=set(range(91,98))|set(range(103,182,2))|set(range(687,708))
KEYB={10,11,12,75,76,77}       # bàn phím: thay bằng A-Z trong build
TABS={'BAIT':(0x8024,14,63),'HOOK':(0x8542,13,31),'LURE':(0x8794,12,26),'ROD':(0x899e,12,26),'FOOD':(0x8c05,8,12),'TOOL':(0x8ca5,6,28),'RIG':(0x8e18,10,30),'FOE':(0x9074,75,35)}
FISH=(0xc219,33,113)
def w(r,o): return struct.unpack_from('<H',r,o)[0]
def rd(r,o):
    s='';
    while r[o]:
        c=r[o]
        if c==0xcc: s+='[n]'
        elif c<=184: s+=KANA[c-1]
        elif 0xe0<=c<=0xe3: s+=KANJI[(c&15)<<8|r[o+1]]; o+=1
        else: s+='[%02X]'%c
        o+=1
    return s.replace(' ',' ')
def rows(r):
    out=[]
    for i in range(711):
        p=w(r,B6+0x9b25-0x8000+2*i)
        out.append(('T%03d'%i,p,None if i in DATA else rd(r,B6+p-0x8000)))
    for t,(a,st,n) in TABS.items():
        for i in range(n):
            p=w(r,B6+a-0x8000+i*st); out.append(('I_%s_%02d'%(t,i),p,rd(r,B6+p-0x8000)))
    for i in range(FISH[2]):
        for k,c in enumerate('NADC'):
            p=w(r,B7+FISH[0]-0x8000+i*FISH[1]+2*k); out.append(('F%03d_%s'%(i,c),p,rd(r,B7+p-0x8000)))
    return out
if __name__=='__main__':
    r=open(glob.glob('rom/*.sfc')[0],'rb').read()
    def cls(i):
        n=int(i[1:4])
        if n<=9 or n in(13,14,22,74,78,79): return 'menu','menu'
        if n<=21 or 182<=n<=188: return 'place','location'
        if n<=29: return 'records','menu'
        if n<=61: return 'names','name'
        if n<=71: return 'letters','letter'
        if n<=73: return 'system','dialogue'
        if n<=181: return 'newspaper','news'
        return 'dialog','dialogue'
    f=open('data/master.tsv','w',encoding='utf-8',newline='\n'); f.write('id\tscene\tspeaker\tkind\tjp\ten\tstatus\tnote\n'); n=0
    for i,p,s in rows(r):
        if s is None or not s.strip(): continue
        if i[0]=='T':
            if int(i[1:]) in KEYB: continue
            sc,k=cls(i)
        elif i[0]=='I': sc=i.split('_')[1].lower(); k='enemy' if sc=='foe' else 'item'
        else: sc='fish'; k={'N':'fish','A':'fish','D':'fish_desc','C':'cooking'}[i[-1]]
        f.write('\t'.join([i,sc,'',k,s.replace('\t',' '),'','todo',''])+'\n'); n+=1
    print(n)
