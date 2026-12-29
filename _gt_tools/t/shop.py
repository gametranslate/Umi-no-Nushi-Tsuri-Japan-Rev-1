import sys; sys.path[:0]=['tmp','adapter']
from tele import *; from go import go
im=[]
m,x,y=[int(v) for v in sys.argv[1].split(',')]
e=tele(m,x,y,wait=300); e.save('playtest/states/tmp.st')
go(e,sys.argv[2],im); sheet(im,6).save('tmp/a.png')
