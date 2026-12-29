"""Đi/chèo ra khỏi mép từng khu, ghi khu tới"""
import sys,json; sys.path.insert(0,'adapter'); from gx import *; from gx import w
g=G('en'); g.boat=2
def go(m,x,y,d,n=260):
    g.tele(m,x,y); e=g.e; p(e,0x11a42,2); p(e,0x144a,100); p(e,0x1450,2000)
    a=(w(e,0x1442),w(e,0x1444),w(e,0x1446)); 
    for i in range(n//10):
        e.run(10,d)
        if w(e,0x1442)!=m: break
    e.run(40); print(m,(x,y),d,'từ',a,'->',(w(e,0x1442),w(e,0x1444),w(e,0x1446)),flush=True)
for m,L in {1:[(2,20,'left'),(61,50,'right'),(30,60,'down'),(14,3,'left'),(50,8,'right')],2:[(1,8,'left'),(126,20,'right'),(60,29,'down')],3:[(1,8,'left'),(1,28,'left'),(126,20,'right'),(60,29,'down')],4:[(1,30,'left'),(62,30,'right'),(30,61,'down'),(20,8,'up'),(46,8,'up')],5:[(1,30,'left'),(62,30,'right'),(30,61,'down'),(15,2,'up')],6:[(1,30,'left'),(62,30,'right'),(30,61,'down'),(30,2,'up')],7:[(1,30,'left'),(30,30,'right'),(15,94,'down'),(15,2,'up'),(1,70,'left')]}.items():
    for x,y,d in L: go(m,x,y,d)
