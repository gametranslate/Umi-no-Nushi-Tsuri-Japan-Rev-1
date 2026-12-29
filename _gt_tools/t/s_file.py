import sys; sys.path[:0]=['adapter','tmp']; from emu import *; from go import go
def chk(s):
    w=np.frombuffer(bytes(s),'<u2'); return int(w[8:].sum())&0xffff
im=[]
for R,st in (('tmp/jp.sfc','en_new.st'),('build/out/Umi no Nushi Tsuri (English).sfc','en_new.st')):
    e=Emu(R); e.load('playtest/states/'+st); s=e.sram.copy(); print(hex(chk(s)))
    e=Emu(R); e.sram[:]=s; e.run(1000); 
    for k in ['start']: e.press(k,4,120)
    im.append(e.img()); go(e,"R4 a a .40 b b a",im); go(e,"b b L4 a .30 a .100 .60 a",im)
sheet(im,5).save('tmp/a.png')
