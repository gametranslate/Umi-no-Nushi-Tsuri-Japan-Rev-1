import sys; sys.path[:0]=['tmp','adapter']
from tele import *
e=tele(8,56,8,wait=300)
for k in 'aa': pass
e.run(20,'left'); e.run(10); e.press('a',4,60)
e.watch('x',[0x82843b,0x828956,0x82b19e,0x8397f4])
for x in e.events(): print('%06X A%04X'%(x[3],x[5]),x[12][:14].hex(' '))
print([hex(e.w(a)) for a in (0x12,0x14)])
