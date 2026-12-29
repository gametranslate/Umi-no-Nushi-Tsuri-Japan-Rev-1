"""Giải phòng bạch tuộc (West Far Isle) theo luật đọc ở 85:C2BE-C7D0, rồi chạy lại trong giả lập."""
import sys
from collections import deque
ST={(54,55),(55,55),(57,55),(58,55),(54,57),(54,58),(58,57),(58,58)}
FL={(x,y) for x in range(52,61) for y in range(52,61)}|{(56,61)}
FL-=ST
OC=((56,52),(52,54),(60,56)); D={'U':(0,-1),'D':(0,1),'L':(-1,0),'R':(1,0)}
def hit(p,pots,act):
    for i,o in enumerate(OC):
        if not act>>i&1: continue
        if p==o: return 1
        for dx,dy in D.values():
            # A: xuống, trái, phải; B: lên, xuống, phải; C: lên, xuống, trái
            if (i==0 and dy<0) or (i==1 and dx<0) or (i==2 and dx>0): continue
            x,y=o
            for k in range(12):
                x+=dx; y+=dy
                if (x,y) in pots: break
                if (x,y)==p: return 1
    return 0
def solve():
    s=((56,61),((54,56),(56,57),(57,54)),7); q=deque([s]); P={s:None}
    while q:
        p,pots,act=s=q.popleft()
        if act==0:
            o=[]
            while P[s]: s,m=P[s]; o.append(m)
            return ''.join(o[::-1])
        for m,(dx,dy) in D.items():
            n=(p[0]+dx,p[1]+dy)
            if n not in FL or n in OC: continue
            np,npots,na=n,pots,act; mm=m
            if n in pots:
                t=(n[0]+dx,n[1]+dy)
                if t not in FL or t in pots or t==(56,61): continue
                L=[x for x in pots if x!=n]; 
                for i in range(3):
                    if act>>i&1 and t==OC[i]: na&=~(1<<i); break
                else:
                    if t in OC: continue
                    L.append(t)
                npots=tuple(sorted(L)); np=n; mm=m.lower()       # đẩy hũ, người bước theo
            if hit(np,npots,na): continue
            z=(np,npots,na)
            if z not in P: P[z]=(s,mm); q.append(z)
r=solve(); print(len(r or ''),r)
if len(sys.argv)>1:
    sys.path.insert(0,'adapter'); from gx import *; from gx import w
    g=G('en'); g.boat=2; g.tele(7,9,109); e=g.e; e.run(70,'up'); e.run(120); [e.press('a',4,170) for _ in range(6)]; e.run(60); N={'U':'up','D':'down','L':'left','R':'right'}
    pos=lambda:(w(e,0x1444),w(e,0x1446)); po=lambda:[(w(e,0x10034+2*k),w(e,0x1008c+2*k)) for k in range(3)]
    print(pos(),po()); x=56; y=61; fr=[]
    for i,c in enumerate(r):
        d=N[c.upper()]; a=pos(); b=po()
        for k in range(90):
            e.run(1,d)
            if (pos()!=a) if c.isupper() else (po()!=b): break
        e.run(24); 
        print(i,c,pos(),po(),[hex(w(e,0x1019a+2*k)) for k in range(3)],w(e,0x1442))
        if i in (9,17,38,45,48,60,64) or i==len(r)-1: fr.append(np.asarray(e.img())[:224])
    e.run(200); fr.append(np.asarray(e.img())[:224])
    o=Image.new('RGB',(256*5,228*2)); [o.paste(Image.fromarray(f),(k%5*256,k//5*228)) for k,f in enumerate(fr[:10])]; o.save('/tmp/oct.png')
