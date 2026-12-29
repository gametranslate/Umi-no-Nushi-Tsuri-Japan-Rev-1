from grid import *; from force import force; from ident import ident
R='tmp/jp.sfc'
e,i=force(R,0x81800C,[],st='playtest/states/fishes.jp'); print('NOTES',ident(grid(e)))
e.press('a',4,150); print('MAP',ident(grid(e)))
e.press('a',4,150); print('FISH',ident(grid(e)))
e,i=force(R,0x818018,[]); m=grid(e); print('NEWS',ident(m)); pr(m)
e,i=force(R,0x818020,[]); m=grid(e); print('LETTER',ident(m)); pr(m)
e=Emu(R); e.load('playtest/states/title.jp'); e.run(3); m=grid(e); print('TITLE',ident(m)); pr(m)
e.press('start',4,120); m=grid(e); print('FILE',ident(m),{hex(x&0xfc00) for x in m.flat}); pr(m)
e.press('a',4,80);e.press('a',4,120); m=grid(e); print('NAME',ident(m)); pr(m)
