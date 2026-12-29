import sys; sys.path[:0]=['tmp','adapter']; import lz,glob,numpy as np
from grid import pr
r=open(glob.glob('rom/*.sfc')[0],'rb').read()
for a in sys.argv[1:]:
    q=a.split('/'); d,_=lz.dec(r,int(q[0],16)); m=np.frombuffer(d,'<u2'); p=int(q[1]) if len(q)>1 else 0
    print('MAP',a,len(d),{hex(int(x)&0xfc00) for x in m}); pr(m[p*1024:p*1024+1024].reshape(-1,32),range(min(32,len(m)//32)))
