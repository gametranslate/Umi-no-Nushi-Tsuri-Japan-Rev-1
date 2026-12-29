"""Đi vào từng cửa, ghi nơi tới → data/guide/doors.json"""
import sys,json; sys.path.insert(0,'adapter'); from gx import *; from gx import w
C=[(7,16,58),(7,17,58),(7,9,108)]
g=G('en'); O=[]
for m,x,y in C:
    r=None
    for yy in (y+1,y+2):
        g.tele(m,x,yy); e=g.e; e.run(70,'up'); e.run(60)
        if w(e,0x1442)!=m: r=(w(e,0x1442),w(e,0x1444),w(e,0x1446)); Image.fromarray(np.asarray(e.img())).save('tmp/door_%d_%d.png'%(m,x)); break
    print(m,x,y,r,flush=True); O.append((m,x,y,r))
pass
