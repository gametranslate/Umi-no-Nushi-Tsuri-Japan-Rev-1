"""Dữ liệu guide: đọc ROM Nhật (số liệu) + master (tên tiếng Anh) -> data/guide/*.json"""
import sys,json,re; sys.path.insert(0,'adapter'); from gdata import *
AREA=['Breakwater','Beach','Rocky Shore','Inshore','Near Isle','Open Sea','Far Isle']
def n(k): return R.get(k,('',''))[1].strip()
def pc(a): return ((a>>16)&0x7f)*0x8000+(a&0x7fff)
BG={0:'worm pieces',1:'whole worms',2:'worm bunches',3:'shrimp',4:'krill & roaches',5:'crayfish & prawns',6:'shellfish & urchin',7:'crabs',8:'fish strips',9:'small whole fish',10:'big whole fish & squid',11:'seaweed',12:'watermelon',13:'dough bait'}
out={}
F=[]
for i in range(113):
    r=fish(i); W=lambda k:r[k]|r[k+1]<<8
    t=r[0x0b]
    F.append(dict(i=i,name=n('F%03d_N'%i),alt=n('F%03d_A'%i) if 'F%03d_A'%i in R else '',desc=n('F%03d_D'%i) if 'F%03d_D'%i in R else '',cook=n('F%03d_C'%i) if 'F%03d_C'%i in R else '',size=W(0),max=W(2),dmin=r[8],dmax=r[9],night=bool(t&8),day=bool(t&16),spines=bool(t&32),bait=[BG[b] for b in range(14) if W(0x17)>>b&1],raw=r.hex(' ')))
# 1 fish index in map = species+1
S={}
for m in range(1,8):
    for k in range(256):
        v=w(pc(0x879800)+0x200*(m-1)+2*k)
        if v and v<=113:
            x=w(pc(0x87A600)+0x200*(m-1)+2*k); y=w(pc(0x87B400)+0x200*(m-1)+2*k); S.setdefault(v-1,{}).setdefault(AREA[m-1],[]).append((x,y))
for f in F: f['spots']=S.get(f['i'],{})
out['fish']=F
json.dump(F,open('data/guide/fish.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
if __name__=='__main__':
    for f in F: print(f['i'],f['name'],'|',f['alt'],'|',f['size'],f['max'],'|',f['dmin'],f['dmax'],'N' if f['night'] else '','D' if f['day'] else '','*' if f['spines'] else '','|',{a[:3]:len(p) for a,p in f['spots'].items()},'|',','.join(b.split()[0]+('S' if b=='small whole fish' else '') for b in f['bait']))
    for a in AREA: print(a,sum(1 for f in F if a in f['spots']))
