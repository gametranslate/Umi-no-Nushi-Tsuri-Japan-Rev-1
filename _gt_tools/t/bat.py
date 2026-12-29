from tele import *; from go import go
im=[]
n=int(sys.argv[1]) if len(sys.argv)>1 else 1
e=Emu(RE); e.load('playtest/states/en_town.st'); e.run(10); e.w=lambda a:int(e.ram[a])|int(e.ram[a+1])<<8
def p(a,v): e.ram[a]=v&255; e.ram[a+1]=v>>8
p(0x1d96,n); p(0x1d8e,n); p(0x141a,7); e.run(100); im.append(e.img())
go(e,sys.argv[2] if len(sys.argv)>2 else ".60 a .60 a .60 a .60 a .60 a .60 a .60 a .60 a",im); print(e.w(0x141a))
sheet(im,6).save('tmp/a.png')
