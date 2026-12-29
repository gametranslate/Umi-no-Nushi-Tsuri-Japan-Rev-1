import sys; sys.path[:0]=['adapter','tmp']; from emu import *
def grid(e,rows=range(28),page=0):
    s=e.state(); r=s['regs']; sc=(r[9]&0xfc)<<8; v=e.vram.tobytes(); m=np.frombuffer(v[sc*2+page*0x800:sc*2+page*0x800+0x800],'<u2').reshape(32,32); return m
def pr(m,rows=range(28),blank=(0x0,)):
    for y in rows:
        if any((x&0x3ff) not in blank for x in m[y]): print('%2d '%y+' '.join('...' if (x&0x3ff) in blank else '%03X'%(x&0x3ff) for x in m[y]))
