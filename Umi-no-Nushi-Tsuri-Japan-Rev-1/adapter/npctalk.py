"""Đi tới cạnh từng nhân vật và nói chuyện trong giả lập → data/guide/npc_text.json {map:[[slot,x,y,mã thoại,câu]]}"""
import sys,json,re,csv; sys.path.insert(0,'adapter'); from gx import *; from gx import w
S={l.split()[1]:int(l[:2],16)<<16|int(l[3:7],16) for l in open('tmp/s.sym') if re.match(r'[0-9A-Fa-f]{2}:[0-9A-Fa-f]{4} ',l)}
DC,NL=S['DrawChar'],S['NewLine']; D={r['id']:' '.join(r['en'].replace('[n]',' ').split()) for r in csv.DictReader(open('data/master.tsv',encoding='utf-8'),delimiter='\t',quoting=3) if r['id'][0]=='T'}
N=json.load(open('data/guide/npc_raw.json')); g=G('en'); O={}
for m in sys.argv[1].split(','):
    O[m]=[]
    for k,x,y in N[m]:
        if k in range(21,33) and m!='8': continue
        best=None
        for dx,dy,d in ((0,1,'up'),(1,0,'left'),(-1,0,'right'),(0,-1,'down')):
            if y+dy<0: continue
            g.tele(int(m),x+dx,y+dy); e=g.e
            if (w(e,0x1444),w(e,0x1446))!=(x+dx,y+dy): continue
            # nhân vật có thể đã đi: lấy vị trí hiện tại
            e.run(3,d); e.run(14); e.watch('x',[DC,NL]); e.events(); s=''
            for q in range(100):
                e.run(1,'a' if q<4 else '')
                for v in e.events(): s+=chr(v[5]&0xff) if v[3]==DC else ' '
            s=' '.join(s.split()); c=[i for i,t in D.items() if len(s)>7 and s[-24:].strip() in t]
            if c: best=(c[0],D[c[0]]); break
        O[m].append([k,x,y,*(best or ('',''))]); print(m,k,x,y,best,flush=True)
    json.dump(O[m],open('data/guide/npc_text_%s.json'%m,'w'))
