#!/usr/bin/env python3
"""Cho engine thật hiện một câu thoại bất kỳ (ROM test: đổi con trỏ câu hỏi giá phòng trọ) và ghép ảnh các trang.  python3 adapter/dlgshot.py out.png T357 T583 ..."""
import sys,os
from PIL import Image,ImageDraw
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]
exec(compile(open(H+'/gallery.py',encoding='utf-8').read().split("if __name__=='__main__'")[0],'g','exec'))
if os.environ.get('ROM'): EN=os.environ['ROM']; out=open(EN,'rb').read()
def pages(g,i,mx=6):
    g.field((8,40,8)); B=0x30000+0x1b25; d=g.e.data; o=B+2*int(i[1:]); q=B+2*253; p(g.e,0x144e,2000)
    g.force(0x838004,[(0x143a,1)],20,patch=[(q,d[o]),(q+1,d[o+1])]); p(g.e,0xc56,int(os.environ.get('N','12'))); p(g.e,0xc54,int(os.environ.get('N','60')))
    F=os.environ.get('F')
    if F: [p(g.e,a,g.e.data[B-0x1b25+int(F,16)-0x8000]|g.e.data[B-0x1b25+int(F,16)-0x7fff]<<8) for a in (0x1e2a,)]
    I=[]; last=None
    for k in range(mx):
        g.e.run(150); im=g.e.img().convert('RGB').crop((16,160,240,216)); b=im.tobytes()
        if last==b: break
        I.append(im); last=b
        if g.e.ram[0x224]: pass
        n=np.asarray(im)[36:52,190:206]; 
        g.e.press('a',4,20)
        t=np.asarray(g.e.img().convert('RGB'))
        if (np.abs(t[120:168,32:104].astype(int)-[33,33,99]).sum(-1)<40).mean()>0.6: break          # hiện khung Yes/No = hết câu
    return I
if __name__=='__main__':
    dst=sys.argv[1]; g=G('en'); R=[(i,pages(g,i)) for i in sys.argv[2:]]; n=max(len(r) for _,r in R)
    W=Image.new('RGB',(n*228+44,len(R)*60),(120,0,120)); D=ImageDraw.Draw(W)
    for y,(i,r) in enumerate(R):
        D.text((4,y*60+20),i)
        for x,im in enumerate(r): W.paste(im,(44+228*x,y*60))
    W.save(dst); print(dst,W.size)
