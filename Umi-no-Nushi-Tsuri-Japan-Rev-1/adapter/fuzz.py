#!/usr/bin/env python3
"""Bấm loạn trong menu/shop/thoại rồi thoát hết: màn hình cuối phải y như lúc đầu, không treo.  python3 adapter/fuzz.py [số lượt]"""
import sys,os,random
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]
exec(compile(open(H+'/timing.py',encoding='utf-8').read().split("\nif __name__=='__main__'")[0],'t','exec'))
def still(e):
    """ảnh trung vị nhiều frame (nước/nhân vật động bị loại bằng mặt nạ)"""
    L=[]
    for _ in range(24): e.run(7); L.append(np.asarray(e.img(),np.int16))
    a=np.stack(L); return a.min(0),a.max(0)
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 12; bad=0; g=G('en'); random.seed(7)
    for name,pos,mv,pool in (('menu trong nhà',(8,8,8),'','a a b up down left right x'.split()),('menu ngoài bến',(1,41,8),'','a a b up down left right'.split())):
        g.field(pos); g.e.press('b',4,60); g.e.save('tmp/fz.st'); lo,hi=still(g.e); xy=[int(g.e.ram[a]) for a in (0x1442,0x1444,0x1446)]
        for k in range(n):
            g.load('tmp/fz.st'); e=g.e; e.press('a',3,3)
            for _ in range(160): e.run(random.choice((1,2,3,5)),random.choice(pool)); e.run(random.choice((0,1,1,2,6)) or 1)
            for _ in range(14): e.press('b',4,24)
            e.run(60); f=e.frame; now=[int(e.ram[a]) for a in (0x1442,0x1444,0x1446)]
            e.press('a',4,40); m=np.asarray(e.img(),np.int16); e.press('b',4,50)                # menu vẫn mở được = không treo
            L2,H2=still(e)
            if now==xy:
                d=((L2>hi+24)|(H2<lo-24)).any(-1); d=int(d.sum())
                if d>400: bad+=1; e.img().save('tmp/fz_%d.png'%bad); print('  khác',name,k,d,'điểm')
            else: print('  đã đi chỗ khác',name,k,now)
    print('fuzz xong, lỗi',bad)
