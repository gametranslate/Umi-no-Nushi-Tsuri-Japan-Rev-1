from tele import *
fl,ch=[int(x) for x in sys.argv[1:3]]; R='tmp/force.sfc'; d=bytearray(open(RE,'rb').read()); assert d[0x35bd:0x35c0]==b'\xa9\x0c\0'; d[0x35be]=int(sys.argv[4]); open(R,'wb').write(d)
im=[]
e=Emu(R); e.load('playtest/states/en_town.st'); e.run(5); e.w=lambda a:int(e.ram[a])|int(e.ram[a+1])<<8
def p(a,v): e.ram[a]=v&255; e.ram[a+1]=v>>8
p(0x1848,fl); p(0x1448,ch); e.run(110,'up'); e.run(60)
last=None
for i in range(int(sys.argv[3]) if len(sys.argv)>3 else 300):
    e.press('a',3,22)
    g=np.asarray(e.img(),int)
    if last is None or (abs(g-last).sum(-1)>40).mean()>0.015: im.append(e.img().resize((192,168)))
    last=g
    if len(im)>=48: break
print(len(im),e.w(0x141a),e.w(0x1442),e.w(0x1444),e.w(0x1446)); e.save('playtest/states/tmp.st'); sheet(im,8).save('tmp/a.png')
