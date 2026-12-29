"""Ghép bản đồ khu từ ảnh chụp game (camera thật $141E/$1420), che nhân vật.  python3 adapter/mapshot.py <map> → tmp/map/m<map>.png"""
import sys; from gx import *; from gx import w
m=int(sys.argv[1]); g=G('en'); g.tele(m,8,8); W,H=w(g.e,0x6ba)+1,w(g.e,0x6bc)+1
A=np.zeros((H*16,W*16,3),np.uint8); F=np.zeros((H*16,W*16),np.uint8); bad=0
xs=sorted({min(x,W-1) for x in range(7,W+8,11)}); ys=sorted({min(y,H-1) for y in range(6,H+7,8)})
import os
if m in (5,6,7): g.boat=2
def add():
    global bad
    e=g.e
    if w(e,0x1442)!=m: bad+=1; return
    cx,cy=w(e,0x141e),w(e,0x1420); a=np.asarray(e.img())[:224]; hx,hy=w(e,0x1444)*16-cx,w(e,0x1446)*16-cy
    k=np.full((224,256),2,np.uint8); k[max(0,hy-14):hy+20,max(0,hx-6):hx+22]=1
    if a.max()<60: bad+=1; return
    h=min(224,H*16-cy); b=min(256,W*16-cx); f=F[cy:cy+h,cx:cx+b]; q=k[:h,:b]>f; f[q]=k[:h,:b][q]; A[cy:cy+h,cx:cx+b][q]=a[:h,:b][q]
for y in ys:
    for x in xs: g.tele(m,x,y); add()
import random; random.seed(1)
for k in range(260):
    q=np.argwhere(F<2)
    if len(q)<60 : break
    y,x=q[random.randrange(len(q))]; g.tele(m,min(W-1,max(0,x//16+random.randint(-6,6))),min(H-1,max(0,y//16+random.randint(-5,5)))); add()
print(m,W,H,'bad',bad,'trống',int((F==0).sum()),'che',int((F==1).sum())); Image.fromarray(A).save('data/guide/maps_raw/m%d.png'%m)
