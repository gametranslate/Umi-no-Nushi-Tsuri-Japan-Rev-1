import sys; sys.path.insert(0,'adapter'); from emu import *
e=Emu('tmp/jp.sfc'); e.load('playtest/states/house.jp'); im=[]
def go(k,n=30,w=30): e.run(n,k); e.run(w); im.append(e.img())
for s in sys.argv[2:]:
    k,_,n=s.partition(':'); go(k.replace('+',' '),int(n or 6),40)
sheet(im,6).save('tmp/a.png')
if sys.argv[1]!='-': e.save(sys.argv[1])
