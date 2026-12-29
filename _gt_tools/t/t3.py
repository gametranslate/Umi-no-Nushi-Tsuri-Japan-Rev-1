import sys; sys.path.insert(0,'adapter'); from emu import *
e=Emu('tmp/jp.sfc'); e.load('playtest/states/title.jp')
for i in range(5): e.press('start' if i==0 else 'a',4,70)
e.save('playtest/states/intro.jp')
e.flags.value=2; e.readpc[:]=0
e.run(74); e.img().save('tmp/b.png')
import collections
g=collections.defaultdict(list)
for a in np.nonzero(e.readpc)[0]:
    a=int(a)
    if (a&0xffff)<0x8000 or (a>>16)>=0x7e and (a>>16)<0x80: continue
    g[int(e.readpc[a])&0xffffff].append(a)
for pc,l in sorted(g.items()):
    # ranges
    r=[];s=p=l[0]
    for x in l[1:]+[None]:
        if x!=p+1 if x else True:
            r.append((s,p)); s=x
        p=x
    print('%06X'%pc,len(l),' '.join('%06X-%06X'%t for t in r[:12]))
