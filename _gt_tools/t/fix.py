import re
s=open('adapter/engine.asm').read()
N=['SP0','SV0','NEST','PEN','LIM','IND','BASE','STR','FLG','GP0','GP1','GP2','GP3','T0','T1','CH','LIN','SAV','NUM','XT']
for n in N: s=re.sub(r'(?<![!\w.])'+n+r'\b(?!:)','!'+n,s)
open('adapter/engine.asm','w').write(s)
