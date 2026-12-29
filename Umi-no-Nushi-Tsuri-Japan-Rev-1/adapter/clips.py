"""Các clip gameplay cho video. python3 adapter/clips.py <clip>[,<clip>...]  (cần /home/claude/video/voice.json)"""
import sys,json,os; sys.path[:0]=['/home/claude/video']; from rec import *; import rec, random
from script import S
V=json.load(open('/home/claude/video/voice.json')) if os.path.exists('/home/claude/video/voice.json') else {}
NEED={}
for s in S: NEED[s[2]]=V.get(s[0],[12])[0]+s[6]+1.2
C_={}
def clip(f): C_[f.__name__]=f; return f
class Setup:                                    # phần chuẩn bị không quay
    def __enter__(s):
        s.was=R.on; R.on=False
        if s.was: b=R.a; k=min(480,len(b)//4); a=np.frombuffer(bytes(b[-4*k:]),np.int16).reshape(-1,2)*np.linspace(1,0,k)[:,None]; b[-4*k:]=a.astype(np.int16).tobytes()
    def __exit__(s,*a): R.on=s.was
def say(g,n=1,wait=150,first=0):                # đọc n trang thoại
    if first: g.e.run(first)
    for i in range(n): g.e.press('a',4,wait)
def tap(g,keys,wait=40):
    for k in keys.split():
        if k[0]=='.': g.e.run(int(k[1:])); continue
        n=int(k[1:]) if len(k)>1 and k[1:].isdigit() else 1
        for i in range(n): g.e.press({'U':'up','D':'down','L':'left','R':'right','s':'start'}.get(k[0],k[0]),4,wait)
def walk(g,path):                               # 'R5 D3': đi n ô (đo bằng toạ độ thật)
    e=g.e
    for k in path.split():
        if k[0]=='.': e.run(int(k[1:])); continue
        d={'U':'up','D':'down','L':'left','R':'right'}[k[0]]; a=0x1446 if k[0] in 'UD' else 0x1444; t=w(e,a)+(int(k[1:]) if k[0] in 'DR' else -int(k[1:])); m=0
        while w(e,a)!=t and m<int(k[1:])*24+20: e.run(2,d); m+=2
    e.run(6)
def secs(): return R.n/60
def fill(g,T,moves='.60'):                      # kéo dài cho đủ T giây
    i=0; M=moves.split(',')
    while secs()<T:
        m=M[i%len(M)]; i+=1
        if m[0]=='.': g.e.run(min(int(m[1:]),max(2,int((T-secs())*60))))
        else: walk(g,m)
def at(g,m,x,y,**k):
    with Setup(): g.tele(m,x,y,**k); fit(g,**k)
    g.e.run(20)
def fit(g,**k):
    k.setdefault('stam',100); k.setdefault('money',850); g.inv(**k); p(g.e,0x1450,100); p(g.e,0x1448,1)
# --------------------------------------------------------------- mở đầu
@clip
def title(g,T): 
    with Setup(): g.boot(30)
    g.e.run(int(T*60))
@clip
def montage(g,T):
    q=T/5
    at(g,1,30,8); walk(g,'D3 R0'); fill(g,q,'D3,U3')
    with Setup(): hk(g,0x2e*2,40)
    g.e.run(int(q*60),'b')
    with Setup(): foe(g,4)
    tap(g,'a .60 a .60 a',60); fill(g,3*q)
    with Setup(): foe(g,19)
    fill(g,4*q)
    with Setup(): hk(g,0xbea,200)
    g.e.run(int(q*60),'b')
@clip
def montage2(g,T):
    q=T/6
    at(g,2,56,9); fill(g,q,'L3,R3')
    with Setup(): g.svc(2,(8,56,8),money=9999)
    tap(g,'a .30 R .30 R',30); fill(g,2*q)
    at(g,3,36,6); fill(g,3*q,'R2,L2')
    with Setup(): foe(g,18)
    tap(g,'a',60); fill(g,4*q)
    at(g,8,56,60); fill(g,5*q,'U3,D2')
    at(g,7,16,60); fill(g,T,'U2,D2')
@clip
def opening(g,T):
    with Setup(): g.boot(1000)
    g.e.run(int(T*60))
@clip
def breakwater(g,T): at(g,1,29,8); fill(g,T,'D6,.40,U6,L10,.30,D8,U4')
@clip
def rocky(g,T): at(g,3,30,7); fill(g,T/2,'R6,D2,L4'); at(g,3,66,8); fill(g,T,'R3,D1,L4,U1')
# --------------------------------------------------------------- gia đình
@clip
def who(g,T):
    with Setup(): g.boot(1000); g.do('s')
    g.e.run(50); tap(g,'a',90); t=(T-secs())/6
    for k in ('R','D','L','U','R'): tap(g,k,20); g.e.run(int(t*60))
    fill(g,T)
def intro(g,T,mv,n0,n):                         # chọn người → tên mặc định → mở đầu
    with Setup():
        g.boot(); g.do('s','a'); 
        if mv: g.do(mv)
        g.do('a','s'); g.e.press('a',4,20)
        for k in range(n0): g.e.press('a',4,150)
    for k in range(n): 
        g.e.run(int(T*60/n)-60); g.e.press('a',4,56)
    fill(g,T)
@clip
def intro1(g,T): intro(g,T,None,5,9)
@clip
def intro2(g,T): intro(g,T,'R',5,9)
@clip
def intro3(g,T): intro(g,T,'D',5,9)
@clip
def intro4(g,T): intro(g,T,'D R',5,9)
@clip
def intro5(g,T): intro(g,T,'D R',11,6)
# --------------------------------------------------------------- bước đầu
@clip
def home(g,T): at(g,8,8,10,money=100); fill(g,T/2,'U3,.30,R1,L2'); at(g,1,20,6,money=100); fill(g,T,'R8,D2,.30,D3')
@clip
def canoe(g,T):
    at(g,1,43,7); walk(g,'U5 L1 U1 L2'); g.e.run(20,'left'); g.e.press('a',4,260); g.e.press('a',4,260); fill(g,T,'.60')
@clip
def menu(g,T):
    at(g,1,30,10); g.e.run(60); tap(g,'a',80); t=(T-secs()-6)/6
    for k in ('D','D','R','U','U'): tap(g,k,20); g.e.run(int(t*60))
    tap(g,'a',90); fill(g,T)
@clip
def tackle(g,T):
    at(g,1,30,8); tap(g,'a D2 a',60); g.e.run(80); tap(g,'a',50); t=(T-secs()-4)/18
    for k in range(17): tap(g,'R',12); g.e.run(int(t*60)-10)
    tap(g,'a',60); fill(g,T)
def hk(g,off,cm,pos=(1,30,8)): 
    hook(g,off,cm)
STRONG=[0]
def pull(g,frames,th=0x1f):                   # kéo như người chơi giỏi: nhả dây khi cá quẫy (thanh $0F7E gần đầy)
    e=g.e; k=0; on=True
    while k<frames and w(e,0x10c2)==4:
        if w(e,0xff6)==0 and w(e,0xf72)>0x8000: break
        v=w(e,0xf7e)
        if v>=th: on=False
        elif v<=th>>1 or w(e,0xf76)==0: on=True
        e.run(2,'b' if on else ''); k+=2
        if STRONG[0]:
            if w(e,0xf7e)>=0x0f: p(e,0xf7e,1)
            p(e,0xff0,0); on=(k%170)<115
    return k
def reel(g,frames,th=0x1f): 
    k=pull(g,frames,th)
    if STRONG[0]: p(g.e,0xff6,0); p(g.e,0xf72,0xffff); return k
    if w(g.e,0x10c2)==4 and w(g.e,0xf82)==0:     # quá dài: rút ngắn dây
        p(g.e,0xf72,min(w(g.e,0xf72),40)); p(g.e,0xff6,min(w(g.e,0xff6),8)); k+=pull(g,900,th)
    return k
def hook2(g,off,cm,pos):                         # trên thuyền ngoài khơi, cần trolling
    g.field(pos); e=g.e; p(e,0x11a42,2); p(e,0x1450,100); e.run(30,'down'); g.do('a','a','.70','a'); e.run(60,'down b'); e.run(60); p(e,0x10212,0); p(e,0x10260,off); p(e,0x10c3e+off,cm); p(e,0x10c2,4); e.run(140)
def catch(g,off,cm,frames,after,pos=(1,30,8),wt=150):
    """thử nhiều hạt giống tới khi bắt được (không quay), rồi quay lại đúng thao tác đó"""
    with Setup():
        (hook2(g,off,cm,pos) if pos[0]!=1 else hook(g,off,cm)); st=g.e.save(); ok=None
        for seed in range(24):
            th=(0x1f,0x0f,0x07)[seed%3]; g.e.load(st); g.e.run(1+seed*3); k=reel(g,frames,th)
            if w(g.e,0xf82)==0 and k>60: ok=seed; break
        print('catch seed',ok,'frames',k,'f82',w(g.e,0xf82)); g.e.load(st); ok=ok or 0
    g.e.run(1+ok*3); reel(g,frames,(0x1f,0x0f,0x07)[ok%3]); g.e.run(150)
    for i in range(after): g.e.press('a',4,wt)
@clip
def cast(g,T):
    at(g,1,30,8); g.e.run(30,'down'); tap(g,'a',60); tap(g,'a',90); g.e.run(30); tap(g,'a',40); g.e.run(60,'down b'); g.e.run(200); fill(g,T)
@clip
def fight1(g,T): catch(g,0,26,int((T-9)*60),2); fill(g,T)
@clip
def fight2(g,T): catch(g,210,24,int((T-9)*60),2); fill(g,T)
@clip
def notes(g,T):
    with Setup():
        g.load(ST+'fishes.jp'); random.seed(3)
        for k in range(113): p(g.e,0x1944+2*k,(16+(k*37)%200)&0xf8); p(g.e,0x1a24+2*k,(4+(k*5)%19)*8); p(g.e,0x1b04+2*k,1+k*7%12); p(g.e,0x1be4+2*k,12+k%5); p(g.e,0x14ac+2*k,15+k*13%90)
        g.e.save('tmp/n_%s.st'%g.lang); g.force(0x81800C,wait=200)
    g.e.run(120); tap(g,'D D',50); tap(g,'a',150); tap(g,'D',50); tap(g,'a',170); t=max(100,int((T-secs())*60/6))
    for k in range(5): g.e.press('r',4,t)
    fill(g,T)
# --------------------------------------------------------------- battle
SEA={18:(4,30,30),19:(4,20,40),20:(4,30,44),25:(5,45,30),29:(6,30,30),30:(6,20,20),35:(6,40,40)}
def foe(g,n,fish=6,stam=100):
    g.field(SEA.get(n,(1,30,8)),stam=stam); p(g.e,0x11a42,2); p(g.e,0x1450,100); g.fish(fish); p(g.e,0x1d96,n); p(g.e,0x141a,7); g.e.run(30)
def turn(g,wait=80,good=(1,2)):                  # một lần bấm A; lúc ngắm thì chờ dấu ngắm vào chỗ yếu
    e=g.e
    if w(e,0xf3a):
        p(e,0xf3a,min(w(e,0xf3a),0x34)); old=w(e,0xf3c)
        for k in range(330):
            c=w(e,0xf3c); q=int(e.ram[0x1daa+c]) if c<128 else 0
            if (k>40 and q in good) or (k>240 and q): break
            e.run(1)
        e.run(3,'a'); e.run(3); p(e,0xf3a,0); e.run(100); return
    e.press('a',4,wait)
def rounds(g,T,wait=85,good=(1,2)):
    e=g.e; p(e,0xf3a,0); e.run(120)
    while secs()<T-1.5:
        turn(g,wait,good)
        if w(e,0x141a) in (1,2): break
    fill(g,T)
@clip
def crab(g,T): 
    with Setup(): foe(g,2)
    rounds(g,T/2,wait=90)
    with Setup(): foe(g,1)
    rounds(g,T,wait=90)
@clip
def crow(g,T):
    with Setup(): foe(g,3)
    g.e.run(140); rounds(g,T)
@clip
def cat(g,T):
    with Setup(): foe(g,5)
    rounds(g,T/2,wait=95)
    with Setup(): foe(g,4)
    rounds(g,T,wait=95)
@clip
def feed(g,T):
    with Setup(): foe(g,5)
    g.e.run(120); tap(g,'a',90); tap(g,'R',40); tap(g,'a',90); tap(g,'a',140); tap(g,'a',150)
    while secs()<T-2: tap(g,'a',140)
    fill(g,T)
@clip
def dolphin(g,T):
    for i,n in enumerate((25,18,19)):
        with Setup(): foe(g,n)
        rounds(g,T*(i+1)/3,wait=90)
@clip
def shark(g,T):
    for i,n in enumerate((29,30,20)):
        with Setup(): foe(g,n)
        rounds(g,T*(i+1)/3,wait=90)
@clip
def wave(g,T):
    with Setup(): foe(g,35)
    rounds(g,T,wait=110)
# --------------------------------------------------------------- tiền
@clip
def fishshop(g,T):
    with Setup(): g.svc(5,(8,8,24),fish=9,wait=60)
    g.e.run(260); tap(g,'a',200); tap(g,'a',160); tap(g,'a',200); fill(g,T)
@clip
def shop(g,T):
    with Setup(): g.svc(2,(8,56,8),money=2000)
    g.e.run(70); tap(g,'a',60); tap(g,'R R R',40); tap(g,'b',50); tap(g,'D D',30); tap(g,'a',60); tap(g,'R R',40); tap(g,'b',40)
    with Setup(): g.svc(3,(8,56,8),money=2000)
    g.e.run(50); tap(g,'a',60); tap(g,'R R R D',40); tap(g,'b',40); tap(g,'R D',30); tap(g,'a',60); tap(g,'R R',40); tap(g,'a',120); tap(g,'a',120); fill(g,T)
@clip
def cup(g,T):
    with Setup():
        g.field((1,30,8)); g.fill(0x17e6,[BREAM]*6,20)
        for k in range(20): p(g.e,0x145c+2*k,40+k if k<6 else 0)
        g.force(0x838056,wait=60)
    g.e.run(200)
    while secs()<T-1: tap(g,'a',190)
    fill(g,T)
@clip
def paper(g,T):
    L=(0,9,17,33)
    for i,n in enumerate(L):
        with Setup(): g.load(ST+'house.jp'); g.force(0x818018,[(0x1852,n)],60)
        fill(g,T*(i+1)/len(L))
# --------------------------------------------------------------- thế giới
@clip
def boat(g,T):
    with Setup(): g.svc(7,(1,30,8),wait=30)
    g.e.run(230); tap(g,'a',160); tap(g,'a',200); tap(g,'a',200)
    with Setup(): g.tele(4,30,20); p(g.e,0x11a42,0)
    fill(g,T,'R4,D4,L3,D3')
@clip
def jizo(g,T):
    with Setup(): g.svc(6,(1,30,8),wait=30)
    g.e.run(200); tap(g,'a',200); tap(g,'a',200); tap(g,'a',150); at(g,1,32,7); fill(g,T,'.60')
def chat(g,m,x,y,d,pages=1,wt=170,patch=None,**k):
    with Setup():
        g.tele(m,x,y,**k); fit(g,**k); 
        if patch: patch(g.e)
    g.e.run(24); g.e.run(3,d); g.e.run(14)
    for i in range(pages+1): g.e.press('a',4,wt if i<pages else 40)
def use(g,i,pos,wt=170,others=()):                # dùng món đồ thứ nhất
    with Setup(): g.tele(*pos,items=[i,*others]); fit(g,items=[i,*others])
    g.e.run(30); tap(g,'a R D a',34); g.e.press('a',4,wt)
@clip
def turtle(g,T): 
    chat(g,2,77,1,'right',4,190); g.e.run(150); g.e.run(260,'down'); fill(g,T,'.60')
@clip
def octopus(g,T): 
    at(g,8,56,60); g.e.run(50); walk(g,'U2'); g.e.run(170,'up'); g.e.run(40); walk(g,'D1 .30'); fill(g,T,'.60,U1,.50,D1')
@clip
def pirate(g,T): 
    chat(g,8,44,5,'up',2,170); chat(g,5,23,55,'up',3,150,patch=lambda e:p(e,0x184a,w(e,0x184a)|8)); at(g,8,16,60); fill(g,T,'U2,L2,.30,R3')
def boardnav(g,txt):
    e=g.e; from ui import BK
    for c in txt:
        for pg in (0,1):
            if any(c in r for r in BK[pg]): 
                if w(e,0x109c2)&1==pg or c==' ': break
        else: pg=0
        go2(g,c,pg)
@clip
def board(g,T):
    with Setup(): g.load(ST+'house.jp'); g.force(0x818014,wait=60)
    g.e.run(90); tap(g,'a',70)
    x=y=0; KB=["abcdefghij","klmnopqrst","uvwxyz.,'!"]
    for c in 'fishing!':
        r=[i for i,q in enumerate(KB) if c in q][0]; q=KB[r].index(c)
        for i in range(abs(r-y)): g.e.press('down' if r>y else 'up',4,20)
        for i in range(abs(q-x)): g.e.press('right' if q>x else 'left',4,12)
        x,y=q,r; g.e.press('a',4,34)
    fill(g,T)
@clip
def magnify(g,T): use(g,2,(8,56,8)); use(g,2,(8,24,26)); use(g,2,(8,12,59)); fill(g,T,'.60')
@clip
def chest(g,T): 
    chat(g,8,23,26,'up',2,170,items=[14]); at(g,8,8,56); fill(g,T,'R3,U3,D3,L3')
@clip
def release(g,T): catch(g,0x2e*2,10,300,0); g.e.run(120); g.e.press('down',6,200); fill(g,T)
@clip
def night(g,T): use(g,20,(1,30,8),200); tap(g,'b b b',20); fill(g,T,'D4,U3')
@clip
def tools(g,T): use(g,22,(1,30,9)); use(g,18,(3,66,10)); fill(g,T)
@clip
def talk1(g,T):
    L=((1,43,7,'left',1),(3,2,7,'up',2),(2,57,9,'up',1),(1,48,50,'left',2)); 
    for m,x,y,d,n in L: chat(g,m,x,y,d,n,150)
    fill(g,T,'.60')
@clip
def talk2(g,T):
    L=((2,37,2,'up',2),(5,38,46,'up',1),(7,15,56,'left',1),(3,61,7,'right',2))
    for m,x,y,d,n in L: chat(g,m,x,y,d,n,150)
    fill(g,T,'.60')
@clip
def secret(g,T):
    KB=["ABCDEFGHIJ","KLMNOPQRST","UVWXYZ.,'-","abcdefghij","klmnopqrst","uvwxyz!?& ","0123456789"]
    with Setup(): g.boot(1000); g.do('s','a','a'); tap(g,'b8',10)
    e=g.e; e.run(int(T*60*.45))
    for c in 'Funetaro':
        ty=[i for i,r in enumerate(KB) if c in r][0]; tx=KB[ty].index(c)
        for k in range(40):
            x,y=w(e,0x109b8),w(e,0x109ba)
            if y!=ty+1: e.press('down' if y<ty+1 else 'up',4,5)
            elif x!=tx: e.press('right' if x<tx else 'left',4,5)
            else: break
        e.press('a',4,16)
    e.run(60); e.press('start',4,30)
    with Setup():
        for i in range(16): e.press('a',4,150)
        e.run(200)
    tap(g,'a D2 a a',40); tap(g,'R7',10); fill(g,T)
# --------------------------------------------------------------- so sánh Nhật / Anh
def c_title(g,T,en):
    with Setup(): g.boot(420)
    g.e.run(int(T*36)); tap(g,'s',90); tap(g,'a',60); tap(g,'R D',60); fill(g,T)
def c_intro(g,T,en):
    with Setup():
        g.boot(); g.do('s','a','a','s'); g.e.press('a',4,20)
        for k in range(5 if en else 13): g.e.press('a',4,150)
    n=7 if en else 9
    for k in range(n): g.e.run(max(60,int((T-1)*60/n)-60)); g.e.press('a',4,56)
    fill(g,T)
def c_menu(g,T,en):
    at(g,1,30,8); g.e.run(40); tap(g,'a',110); tap(g,'D D',40); tap(g,'a',120); tap(g,'a',90); tap(g,'R R R',90)
    with Setup(): g.tele(1,30,8); fit(g)
    tap(g,'a R D',30); tap(g,'a',60); fill(g,T-6); 
    for i in range(9):
        if secs()<T-.5: tap(g,'D' if i%4<3 else 'R',36)
    fill(g,T)
def c_shop(g,T,en):
    with Setup(): g.svc(2,(8,56,8),money=2000)
    g.e.run(100); tap(g,'a',100); tap(g,'R R',100); tap(g,'a',200)
    with Setup(): g.svc(3,(8,56,8),money=2000)
    g.e.run(80); tap(g,'a',120); tap(g,'R R',80); fill(g,T)
def c_battle(g,T,en):
    with Setup(): foe(g,5)
    rounds(g,T,wait=100)
def c_notes(g,T,en): C_['notes'](g,T)
def c_paper(g,T,en):
    for i,n in enumerate((9,17)):
        with Setup(): g.load(ST+'house.jp'); g.force(0x818018,[(0x1852,n)],60)
        fill(g,T*(i+1)/5)
    d=g.data; ad=d[0x8a60]<<16|d[0x8a5b]|d[0x8a5c]<<8; TT=np.frombuffer(bytes(lz.dec(d,ad)[0]),np.uint8)
    for k,i in enumerate((0,3)):
        with Setup():
            g.load(ST+('en_home.st' if en else 'house.jp')); g.e.vram[0x4000:0x4000+len(TT)]=TT; g.force(0x818AEF,wait=250,patch=[(0x8b06,i)]); g.e.press('a',4,60)
        fill(g,T*(k+3)/5)
    with Setup(): g.load(ST+('en_town.st' if en else 'house.jp')); g.force(0x818010,[(0x1442,1)],60)
    fill(g,T)
def c_town(g,T,en): at(g,1,33,6); fill(g,T,'R12,.40,L12,.40')
CMP={k:v for k,v in list(globals().items()) if k.startswith('c_')}
@clip
def morning(g,T):
    with Setup(): g.boot(); g.do('s','a','a','s'); g.e.press('a',4,20)
    n=5
    for k in range(n): g.e.run(int((T-3)*60/n)-10); g.e.press('a',4,6)
    fill(g,T)
@clip
def give(g,T):
    with Setup(): g.svc(4,(8,8,8),wait=30)
    g.e.run(130); tap(g,'a',90); tap(g,'R R R',50); tap(g,'b',50); tap(g,'D',50); tap(g,'a',90); tap(g,'R R D',50); tap(g,'a',110); tap(g,'a',150); fill(g,T,'.60')
@clip
def homecoming(g,T):
    with Setup():
        g.e=None; g.e=REmu(EN); e=g.e; e.load(ST+'en_town.st'); e.run(5); p(e,0x1848,1); p(e,0x1448,4); e.ram[0x1452:0x145c]=np.frombuffer(b'Yoshie\0\0\0\0',np.uint8); e.run(110,'up'); e.run(60)
        for k in range(3): e.press('a',4,70)
    while secs()<T-2.5: g.e.press('a',4,140)
    fill(g,T,'.60')
@clip
def pig(g,T):
    at(g,2,50,3); fill(g,T*.4,'R6,D2,R6'); chat(g,3,2,7,'up',2,170,items=[2,3]); at(g,3,30,6); fill(g,T,'R5,L5')
@clip
def swept(g,T):
    with Setup(): g.tele(4,34,49); fit(g); p(g.e,0x11a42,0)
    g.e.run(30); walk(g,'D9'); g.e.run(150)
    with Setup(): g.tele(5,33,55); fit(g)
    fill(g,max(secs()+3,T*.55),'U3,.40')
    with Setup(): g.tele(6,30,30); fit(g); p(g.e,0x11a42,2)
    fill(g,T*.8,'L4,D3')
    with Setup(): g.tele(7,14,67); fit(g); p(g.e,0x11a42,2)
    fill(g,T,'.60')
def _area(i,pos):
    def f(g,T): at(g,*pos); fill(g,T)
    f.__name__='mapA%d'%i; C_[f.__name__]=f
for _i,_p in enumerate(((1,20,30),(2,56,9),(3,66,10),(4,30,30),(5,38,46),(6,30,30),(7,16,60))): _area(_i+1,_p)
@clip
def marlin(g,T): STRONG[0]=1; catch(g,0xbea,221,int((T-15)*60),2,(6,28,33),230); fill(g,T)
@clip
def ending(g,T):
    with Setup():
        d=bytearray(out); d[0x3a0e:0x3a12]=d[0x3a1e:0x3a22]; g.e=None; open('tmp/endc.sfc','wb').write(d); g.e=REmu('tmp/endc.sfc'); e=g.e; e.load(ST+'en_town.st'); e.run(5); p(e,0x1848,15); p(e,0x1448,1); e.run(110,'up'); e.run(60)
        for k in range(18): e.press('a',4,86)
    while secs()<T-6: g.e.press('a',4,150)
    fill(g,T,'.60')
def sheetof(n,k=10):
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',CL+n+'.mkv'],capture_output=True,text=True).stdout)
    os.makedirs('/home/claude/video/sh',exist_ok=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',CL+n+'.mkv','-vf','fps=%f,tile=%dx1:padding=3:color=magenta'%(k/d,k),'-frames:v','1','-update','1','/home/claude/video/sh/%s.png'%n])
if __name__=='__main__':
    for n in sys.argv[1].split(','):
        if n in CMP: L=[(n+'_en','en'),(n+'_jp','jp')]
        else: L=[(n,'en')]
        for nm,l in L:
            g=G(l); T=NEED.get(n,15); R.start(nm)
            try: CMP[n](g,T,l=='en') if n in CMP else C_[n](g,T)
            finally: R.stop()
            g.e=None; sheetof(nm)
