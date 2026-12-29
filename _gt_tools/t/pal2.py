import sys; sys.path[:0]=['adapter','tmp']; from force import force; from emu import *
def pal(e,t):
    s=e.state(); c=np.frombuffer(s['cgram'],'<u2'); r=s['regs']; print(t,'mode%02X'%r[5],'BG3SC %02X NBA %02X %02X'%(r[9],r[11],r[12]),' '.join('p%d:'%i+','.join('%02d.%02d.%02d'%(x&31,x>>5&31,x>>10&31) for x in map(int,c[i*4+1:i*4+4])) for i in range(8)))
R='tmp/jp.sfc'
for t,tgt,pk in (('notes',0x81800C,[]),('news',0x818018,[]),('letter',0x818020,[]),('board',0x818014,[]),('rank',0x818010,[])):
    e,i=force(R,tgt,pk); pal(e,t); 
    if t=='notes': e.press('a',4,150); pal(e,'map'); e.press('a',4,150); pal(e,'fish')
