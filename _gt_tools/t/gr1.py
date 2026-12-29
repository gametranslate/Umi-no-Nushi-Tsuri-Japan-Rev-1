from grid import *; from force import force
R='tmp/jp.sfc'
e,i=force(R,0x81800C,[],st='playtest/states/fishes.jp'); m=grid(e); print('NOTES',hex(m[0,0]),{hex(x&0xfc00) for x in m.flat}); pr(m)
e.press('a',4,150); m=grid(e); print('MAP'); pr(m)
e.press('a',4,150); m=grid(e); print('FISH'); pr(m)
