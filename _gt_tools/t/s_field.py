import sys; sys.path[:0]=['adapter','tmp']; from emu import *
R='build/out/Umi no Nushi Tsuri (English).sfc'; im=[]
e=Emu(R); e.load('playtest/states/en_new.st'); e.press('b',4,40); e.press('b',4,40); im.append(e.img())
def seq(ks,w=50):
    for k in ks: e.press(k,4,w); im.append(e.img())
seq(['a','down','a']); seq(['b','down','a']); seq(['a','b','b','b'])
seq(['a','right','a']); seq(['a','b','b','b','a','down','a','a','b','b','a','down','a','b'])
seq(['b','b','b'])
sheet(im,6).save('tmp/a.png')
