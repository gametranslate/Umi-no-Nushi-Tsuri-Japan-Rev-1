import sys; sys.path[:0]=['adapter']; from playtest import *
e=force(0x818014,'house.jp'); R=Run('board_keys'); go(e,R,'a .60')
for k in range(2): e.press('up',4,20)
go(e,R,'!pos a .40 !caps D4 D4 a R4 a R4 a !typed'); 
for k in range(20): e.press('a',4,12)
R.shot(e,'long'); 
for k in range(75): e.press('a',4,8)
R.shot(e,'full'); go(e,R,'b b b s .20 !st b .40 !b'); R.end()
