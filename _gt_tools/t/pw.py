import sys; sys.path[:0]=['adapter','tmp']; from emu import *
e=Emu('tmp/jp.sfc')
for st in ('playtest/states/menu.jp','playtest/states/title.jp','playtest/states/intro.jp'):
    e.load(st); b=e.ram.tobytes(); import re
    print(st,[hex(m.start()) for m in re.finditer(rb'\x84\x30\x8f\x52\xde\x7f',b)], [hex(m.start()) for m in re.finditer(rb'\x8f\x52',b)][:10])
# watch CGRAM color 30 writes via DMA from boot into field
e=Emu('tmp/jp.sfc'); e.flags.value=16; e.run(1000)
seen={}
def coll():
    for x in e.events():
        if x[0]==6 and x[5]==0x22: seen.setdefault((x[3],x[1]>>16),[]).append((x[4],hex(x[1]),x[2]))
coll()
for i in range(16): e.press('start' if i==0 else 'a',4,70); coll()
for k,v in seen.items(): print('%06X'%k[0],'%02X'%k[1],len(v),v[:4],v[-3:])
