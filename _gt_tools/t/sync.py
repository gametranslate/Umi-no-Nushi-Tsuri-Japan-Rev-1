import sys; sys.path.insert(0,'adapter'); from entext import *
out=sys.argv[1]; n=0; o=open(out,'w',encoding='utf-8'); o.write('id\ten_old\ten_new\treason\n'); why=sys.argv[2]
for l in open('data/master.tsv',encoding='utf-8').read().split('\n')[1:]:
    f=l.split('\t')
    if len(f)<6: continue
    i=f[0]; e=en('T365' if 'T366'<=i<='T372' else i,f[3],f[4])
    if e is not None and e!=f[5]: o.write('\t'.join([i,f[5],e,why])+'\n'); n+=1
print('changes',n)
