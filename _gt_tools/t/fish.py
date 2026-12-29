import sys; sys.path[:0]=['adapter','tmp']; from emu import *
R='build/out/Umi no Nushi Tsuri (English).sfc'
e=Emu(R); e.load('playtest/states/en_town.st'); e.run(int(sys.argv[1]),'down'); e.run(int(sys.argv[2]),sys.argv[3]) if len(sys.argv)>3 else 0; e.run(30)
e.press('a',4,50); e.press('a',4,120); e.press('a',4,60)
im=[]; last=None
def big(a,b): return (np.abs(np.asarray(a,int)-np.asarray(b,int)).sum(-1)>30).mean()
e.save('playtest/states/en_cast.st'); 
for i in range(700):
    e.run(10); g=e.img()
    m=int(e.ram[0x141a])
    if last is None or m!=last[1] or big(g.crop((20,160,240,224)),last[0].crop((20,160,240,224)))>0.5: im.append(g); print(i,m); 
    last=(g,m)
    if len(im)>22: break
im.append(g)
sheet(im,6).save('tmp/a.png')
