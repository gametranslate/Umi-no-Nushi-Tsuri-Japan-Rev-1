import sys; sys.path[:0]=['adapter','tmp']; from emu import *; from g import t2,sheet2
e=Emu(sys.argv[2] if len(sys.argv)>2 else 'tmp/jp.sfc'); e.load(sys.argv[1]); e.run(2); s=e.state(); r=s['regs']
print('BGMODE %02X SC %s NBA %02X %02X TM %02X TS %02X CGWSEL %02X CGADSUB %02X'%(r[5],r[7:11].hex(' '),r[0xb],r[0xc],r[0x2c],r[0x2d],r[0x30],r[0x31]))
c=np.frombuffer(s['cgram'],'<u2'); 
for i in range(0,32,4): print(i,['%04X'%x for x in c[i:i+4]],end='  ')
print()
v=e.vram.tobytes(); np.save('tmp/vram.npy',e.vram.copy())
sc=(r[9]&0xfc)<<8; ch=(r[0xc]&15)<<12
print('BG3 map word %04X char word %04X scroll'%(sc,ch))
m=np.frombuffer(v[sc*2:sc*2+0x800],'<u2').reshape(32,32)
for y in range(28): print(' '.join('%04X'%x for x in m[y]))
sheet2(v[ch*2:ch*2+0x4000],32,3).save('tmp/a.png')
