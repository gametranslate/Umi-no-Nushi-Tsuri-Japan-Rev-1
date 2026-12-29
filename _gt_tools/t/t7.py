import sys; sys.path.insert(0,'adapter'); from emu import *
# usage: rom state mode pokes keys...   poke addr=val(hex16)
rom,st,mode=sys.argv[1:4]; e=Emu(rom); e.load(st); e.run(10); im=[]
if mode!='-': e.ram[0x141a]=int(mode)
A=sys.argv[4:]
for a in A:
    if '=' in a and not a.startswith(('left','right')):
        k,v=a.split('='); k=int(k,16); v=int(v,16); e.ram[k]=v&255; e.ram[k+1]=v>>8
    elif a[0]=='@': e.run(int(a[1:])); im.append(e.img())
    elif a.startswith('save:'): e.save(a[5:])
    else:
        k,_,n=a.partition(':'); e.run(int(n or 5),k.replace('+',' ')); e.run(45); im.append(e.img())
sheet(im,6).save('tmp/a.png')
