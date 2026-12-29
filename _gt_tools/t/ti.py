import sys; sys.path[:0]=['adapter','tmp']; from emu import *
e=Emu(sys.argv[1] if len(sys.argv)>1 else 'tmp/jp.sfc'); im=[]
for i in range(20): e.run(100); im.append(e.img())
sheet(im,7).save('tmp/a.png')
e=Emu('tmp/jp.sfc'); e.run(1000); e.img().resize((768,672),0).save('tmp/z.png'); st=e.state(); print(st['regs'].hex(' ')); o=st['oam']
print([(o[4*i],o[4*i+1],hex(o[4*i+2]),hex(o[4*i+3])) for i in range(128) if o[4*i+1]<224])
