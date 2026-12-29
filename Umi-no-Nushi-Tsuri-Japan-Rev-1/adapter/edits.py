"""Sửa câu trong data/en/*.txt theo file 'ID|câu mới' (Txxx, BAIT_42..., hoặc nD = mô tả cá số n).  python3 adapter/edits.py FILE"""
import sys,glob
E=dict(l.rstrip('\n').split('|',1) for l in open(sys.argv[1],encoding='utf-8') if '|' in l and l[0]!='#'); done=set()
for f in glob.glob('data/en/*.txt'):
    L=open(f,encoding='utf-8').read().split('\n')
    for i,l in enumerate(L):
        k=l.split('|')[0]
        if f.endswith('fish.txt') and k+'D' in E: p=l.split('|'); p[3]=E[k+'D']; L[i]='|'.join(p); done.add(k+'D')
        elif not f.endswith('fish.txt') and k in E: L[i]=k+'|'+E[k]; done.add(k)
    open(f,'w',encoding='utf-8').write('\n'.join(L))
print('sửa',len(done),'thiếu',set(E)-done)
