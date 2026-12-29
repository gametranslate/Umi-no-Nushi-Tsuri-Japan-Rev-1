import sys; sys.path.insert(0,'adapter'); from entext import *
print(TOK)
M=[l.rstrip('\n').split('\t') for l in open('data/master.tsv',encoding='utf-8')][1:]
miss=[f[0] for f in M if en(f[0],f[3],f[4]) is None]; print('missing',miss)
for f in M:
    e=en(f[0],f[3],f[4])
    if not e: continue
    if f[3]=='news':
        n=int(f[0][1:]); L=e.split('[n]'); t=n in(80,82,84,86,89) or 98<=n<=101
        if len(L)>(2 if t else 3) or any(width(x)>(112 if t else 240) for x in L): print(f[0],[ (x,width(x)) for x in L])
    if f[3]=='dialogue':
        for x in e.split('[n]'):
            if width(x)>184: print(f[0],x,width(x))
    if f[3]=='fish_desc':
        L=wrap(e,240,240-44)
        if len(L)>4: print(f[0],len(L),L[-1])
    if f[3] in('fish','cooking') and wpx(e)>(128 if f[3]=='fish' else 190): print(f[0],e,wpx(e))
    if f[3]=='item' and wpx(e)>150: print(f[0],e,wpx(e))
