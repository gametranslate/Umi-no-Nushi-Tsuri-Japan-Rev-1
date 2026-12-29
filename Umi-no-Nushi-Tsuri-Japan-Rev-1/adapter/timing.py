#!/usr/bin/env python3
"""Đo số frame từ lúc bấm nút tới lúc màn hình xong (đứng yên), bản Nhật và bản Anh, cùng thao tác.  python3 adapter/timing.py [en|jp ...]"""
import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]
exec(compile(open(H+'/gallery.py',encoding='utf-8').read().split("if __name__=='__main__'")[0],'g','exec'))
def cap(e,key,n,hold=4):
    L=[]
    for k in range(n): e.run(1,KEY.get(key,key) if k<hold else ''); L.append(np.asarray(e.img(),np.int16))
    return L
def settle(L,thr=70):
    """(frame đầu tiên đổi, frame cuối còn đổi) – bỏ qua con trỏ nhấp nháy"""
    f=L[-1]; d=[int((abs(x-f).sum(-1)>40).sum()) for x in L]; a=L[0]; c=[int((abs(x-a).sum(-1)>40).sum()) for x in L]
    st=next((i for i,x in enumerate(c) if x>thr),0); en=max([i for i,x in enumerate(d) if x>thr],default=-1)+1
    return st,en
def runs(l):
    g=G(l); R={}
    def t(name,key,n=150): R[name]=settle(cap(g.e,key,n))
    q=(8,8,8)
    g.field(q); t('mở menu','a'); t('Bait mở','D',60); t('Bait mở','a'); t('Bait đổi ô','R',60); t('Bait đóng','b'); t('đóng menu','b')
    g.field(q); g.do('a','D2'); t('Tackle mở','a'); t('Tackle danh sách','a'); t('Tackle đổi ô','R',60); t('Tackle đóng ds','b'); t('Tackle đóng','b')
    g.field(q); g.do('a','R'); t('Eat mở','a'); t('Eat đóng','b'); g.do('D'); t('Items mở','a'); t('Items đổi ô','D',60); t('Items đóng','b')
    g.field(q); g.fish(9); g.do('a','R','D2'); t('Net mở','a'); t('Net cuộn','D',60); t('Net đóng','b')
    g.svc(2,(8,56,8),money=9999); t('shop mở hàng','a'); t('shop đổi hàng','R',80); t('shop hỏi mua','a',240); t('shop Yes/No đổi','D',40)
    g.load(ST+('en_home.st' if g.en else 'house.jp')); 
    for k in range(2): g.e.press('b',4,40)
    g.inv(items=[3,8,12]); g.do('a','R','D','a'); t('mở sổ câu','a',500); t('sổ câu: bản đồ','a',500); t('sổ câu: trang cá','a',500); t('sổ câu: trang kế','r',500); t('đóng trang','b',500)
    return R
def doors(l):
    """đi qua cửa: từ lúc màn hình bắt đầu tối tới lúc sáng hẳn"""
    g=G(l); R={}
    def br(e): return float(np.asarray(e.img(),float).mean())
    for name,st,k,n in (('ra khỏi nhà','home','down',420),('vào nhà','town','up',420)):
        if st=='home': g.load(ST+('en_home.st' if g.en else 'house.jp')); [g.e.press('b',4,40) for _ in range(2)]
        B=[]
        for i in range(n): g.e.run(1,k if i<170 else ''); B.append(br(g.e))
        s0=B[0]; lo=min(range(n),key=lambda i:B[i]); a=next((i for i in range(n) if B[i]<B[max(0,lo-90)]*0.93 and i>lo-90),0)
        fin=B[-1]; z=max(i for i in range(n) if abs(B[i]-fin)>fin*0.06)+1; R[name]=(a,z); R[name+' ms']=z-a
    return R
if __name__=='__main__':
    A={l:{**runs(l),**doors(l)} for l in (sys.argv[1:] or ['jp','en'])}; ks=list(A[next(iter(A))])
    print('%-20s'%'',*['%12s'%l for l in A]); [print('%-20s'%k,*['%12s'%str(A[l][k]) for l in A]) for k in ks]
