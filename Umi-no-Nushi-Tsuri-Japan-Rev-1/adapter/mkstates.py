#!/usr/bin/env python3
"""Tạo lại savestate của bản Anh từ lúc bật máy (chạy sau mỗi lần đổi tileset/font): en_home.st, en_town.st"""
import os,sys
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]
_g={'__file__':H+'/playtest.py','__name__':'pt'}; exec(compile(open(H+'/playtest.py',encoding='utf-8').read().split("if __name__")[0],'pt','exec'),_g)
Emu,EN,ST,p,w=[_g[k] for k in 'Emu EN ST p w'.split()]
e=Emu(EN); e.run(1000)
for k,t in (('start',60),('a',60),('a',90),('start',20),('a',300)): e.press(k,4,t)
n=0
while n<80:                                               # lời dẫn + cảnh với Hiroki
    e.press('a',4,120); n+=1
    if w(e,0x141a)==2 and n>20: break
e.run(400); 
for k in range(3): e.press('b',4,60)
e.shot('tmp/home.png'); e.save(ST+'en_home.st'); print('home',n,hex(w(e,0x141a)),w(e,0x1442))
e.run(160,'down'); e.run(330); e.press('b',4,60); e.shot('tmp/town.png'); e.save(ST+'en_town.st'); print('town',hex(w(e,0x141a)),[w(e,a) for a in (0x1442,0x1444,0x1446)],'hàng tiệm',e.ram[0x7400:0x7410].tobytes().hex())
