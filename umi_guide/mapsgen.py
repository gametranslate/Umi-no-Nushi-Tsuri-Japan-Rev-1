from data_mod import *
from PIL import Image,ImageDraw,ImageFont
OUT='/home/claude/umi_guide/1_guide/maps/'; SRC='/home/claude/video/maps/m%d.png'
F=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf',s); PX=lambda s:ImageFont.truetype('/home/claude/video/fonts/ps2p.ttf',s)
INK=(22,35,58); COL={'fish':(26,111,224),'mid':(46,139,87),'big':(230,126,34),'lord':(138,63,200),'npc':(230,126,34),'chest':(255,194,51),'shop':(255,255,255),'foe':(46,139,87)}
SL={'Breakwater':'breakwater','Beach':'beach','Rocky Shore':'rocky-shore','Inshore':'inshore','Near Isle':'near-isle','Open Sea':'open-sea','Far Isle':'far-isle'}
NPC=json.load(open('data/guide/npc_raw.json'))
def base(m):
    im=Image.open(SRC%m).convert('RGB'); return im.resize((im.width*2,im.height*2),0)
def dot(d,x,y,t,k,r=15):
    c=COL[k]; fg=INK if k in('chest','shop') else 'white'; b=(x-r,y-r,x+r,y+r)
    if k in('chest','shop'): d.rounded_rectangle(b,4,fill=c,outline=INK,width=3)
    else: d.ellipse(b,fill=c,outline=INK,width=3)
    d.text((x,y+1),t,font=F(int(r*(1.12 if len(t)<2 else 1.0))),fill=fg,anchor='mm')
def layout(m,im):
    """bản đồ dài: cắt khúc, xếp lại cho dễ xem"""
    g=24
    if m in(2,3):
        a=im.crop((0,0,2048,im.height)); b=im.crop((2048,0,4096,im.height)); o=Image.new('RGB',(2048,2*im.height+g+60),'white'); d=ImageDraw.Draw(o)
        L=('WEST HALF','EAST HALF'); y=0
        for p,t in ((a,L[0]),(b,L[1])): d.rectangle((0,y,2048,y+30),fill=INK); d.text((10,y+16),t,font=PX(16),fill=(255,194,51),anchor='lm'); o.paste(p,(0,y+30)); y+=30+im.height+g
        return o
    if m==7:
        P=[(im.crop((0,0,1024,48*32)),'NORTH'),(im.crop((0,48*32,1024,96*32)),'MIDDLE: EAST FAR ISLE'),(im.crop((0,96*32,1024,im.height)),'SOUTH: WEST FAR ISLE')]
        o=Image.new('RGB',(3*1024+2*g,48*32+30),'white'); d=ImageDraw.Draw(o)
        for i,(p,t) in enumerate(P): x=i*(1024+g); d.rectangle((x,0,x+1024,30),fill=INK); d.text((x+10,16),t,font=PX(16),fill=(255,194,51),anchor='lm'); o.paste(p,(x,30))
        return o
    return im
def kind(f): return 'lord' if f['name'] in LORDS else 'fish' if f['size']<=50 else 'mid' if f['size']<=100 else 'big'
LORDS=('Blue Marlin','Ocean Sunfish','Bluefin Tuna','Giant Grouper','Monkfish')
def fishmap(m):
    a=AR[m-1]; L=sorted([f for f in FISHL if a in f['spots']],key=lambda f:f['name']); im=base(m); d=ImageDraw.Draw(im); by={}
    for k,f in enumerate(L,1):
        for p in f['spots'][a]: by.setdefault(p,[]).append((k,f))
    for (x,y),q in sorted(by.items(),key=lambda t:t[0][1]):
        cx,cy=x*32+16,y*32+16
        off=[(0,0)] if len(q)==1 else [(-9,0),(9,0)] if len(q)==2 else [(-9,-9),(9,-9),(-9,9),(9,9)]
        for (dx,dy),(k,f) in zip(off,q): dot(d,min(im.width-15,cx+dx),min(im.height-15,cy+dy),str(k),kind(f),15 if len(q)==1 else 12)
    layout(m,im).save(OUT+'umi-fish-map-%s.webp'%SL[a],quality=88,method=5); return [(k,f,len(f['spots'][a])) for k,f in enumerate(L,1)]
# --- người và nơi: (nhãn, loại, x, y, mô tả)
PLACES={1:[('H','shop',22,4,'<b>Home</b> — free bed, family, blackboard'),('N','shop',27,4,"<b>Hiroki's house</b>"),('I','shop',35,5,'<b>Inn</b> — 10 yen a night; the old pirate stays here'),('T','shop',40,5,'<b>Tackle shop</b>'),('F','shop',45,5,'<b>Fish shop</b>'),
 ('A','chest',18,3,'<b>Shrine</b> — chest: Empty Canteen','chest-canteen'),('J','shop',32,4,'<b>Jizo statue</b> — save here'),('B','shop',30,12,'<b>Boat captain</b>'),('R','shop',31,6,'<b>Tournament</b> — five black sea bream'),
 ('1','npc',39,1,'<b>Old Man Canoe</b> — wants a black sea bream, gives the Canoe','canoe'),('2','npc',42,7,'<b>Girl</b> — asks you to let tiny fish go'),('3','npc',50,18,'<b>Angler</b> — black sea bream eat watermelon'),('4','npc',50,34,'<b>Angler</b> — magnifying glass tip'),('5','npc',13,24,'<b>Angler</b> — compass tip'),('6','npc',13,36,'<b>Angler</b> — flounder bite here'),('7','npc',19,49,'<b>Angler</b> — sabiki rigs'),('8','npc',45,50,'<b>Grandma</b> — marbled rockfish')],
2:[('T','shop',62,3,'<b>Tackle shop</b>'),('A','chest',56,3,'<b>Shrine</b> — chest: Casting Rod 4 m','chest-casting'),('J','shop',53,6,'<b>Jizo statue</b> — save here'),('R','shop',66,5,'<b>Tournament</b> — whiting, by number'),
 ('1','npc',78,1,'<b>Sea turtle</b> — push her into the water','turtle'),('2','npc',7,28,'<b>Angler</b> — sea bass like lures'),('3','npc',7,10,'<b>Mother</b> — goby tempura tonight'),('4','npc',24,9,'<b>Boy</b> — skipping school'),('5','npc',37,1,'<b>Surf caster</b>'),('6','npc',44,1,"<b>Baby</b>"),('7','npc',47,9,'<b>Shell digger</b> — clams'),('8','npc',57,8,'<b>Child and dog</b> — the dog points you to the turtle'),('9','npc',99,9,'<b>Old angler</b>'),('10','npc',113,1,'<b>Boy</b> — whiting are easy here')],
3:[('T','shop',59,5,'<b>Tackle shop</b>'),('A','chest',62,11,'<b>Cave</b> — chest: Cone Float; mushrooms','chest-cone'),('J','shop',61,6,'<b>Jizo statue</b> — save here'),('R','shop',36,4,'<b>Blackfish record board</b>'),
 ('1','npc',2,6,'<b>Guard pig</b> — no entry without Rock Boots'),('2','npc',10,13,'<b>Angler</b> — your rod is too weak'),('3','npc',30,5,'<b>Angler</b> — mind the current'),('4','npc',38,18,"<b>Angler</b> — puffers are poisonous"),('5','npc',69,9,'<b>A caught black sea bream</b>, and the angler who lost a bigger one'),('6','npc',64,12,'<b>Woman at prayer</b>'),('7','npc',58,7,'<b>Weeder</b>'),('8','npc',76,10,'<b>Angler</b>'),('9','npc',91,2,'<b>Walker</b> — slippery rocks'),('10','npc',102,6,'<b>Angler</b> — bait thieves'),('11','npc',113,1,'<b>River angler</b>')],
5:[('T','shop',24,47,'<b>Hut</b> — bed and tackle shop'),('A','chest',23,54,'<b>Pirate cave</b> — chest: Grouper Rod 5 m','chest-grouper'),('J','shop',25,43,'<b>Jizo statue</b> — save here'),('B','shop',33,51,'<b>Boat captain</b>'),('R','shop',31,40,'<b>Tournament</b> — five sea bass'),
 ('1','npc',38,45,'<b>Seal keeper</b>'),('2','npc',13,38,'<b>Angler</b> — kingfish'),('3','npc',34,11,'<b>Swimmer</b> on the north rock'),('4','npc',31,54,'<b>Angler</b> — grunts'),('5','npc',31,31,'<b>The Blackmouth master</b>'),('6','npc',22,28,'<b>Angler</b>'),('7','npc',40,44,'<b>Child</b> among the seals'),('8','npc',47,47,'<b>Angler</b> — parrotfish'),('9','npc',44,50,'<b>Lantern cleaner</b>'),('10','npc',43,32,'<b>Diver</b> — shellfish'),('11','npc',33,48,'<b>Seaweed gatherer</b>'),('12','npc',22,50,'<b>Digger</b> — pirate treasure rumor')],
7:[('T','shop',16,58,'<b>Hut</b> — bed and tackle shop'),('W','shop',9,108,'<b>Octopus cave</b> — fresh water','octopus'),('J','shop',18,53,'<b>Jizo statue</b> — save here'),('B','shop',15,66,'<b>Boat captain</b>'),('R','shop',17,51,'<b>Grouper record board</b>'),
 ('1','npc',8,57,'<b>Sea turtle</b> — ferry to the West Far Isle'),('2','npc',18,54,'<b>Villager</b> — begs for water'),('3','npc',9,25,'<b>Angler</b> — the fish are too strong'),('4','npc',13,12,'<b>Angler</b> — senses a big one'),('5','npc',20,18,'<b>Angler</b> — the old days'),('6','npc',14,56,'<b>Islander</b> — a turtle is passing'),('7','npc',14,63,'<b>Diver</b> — sea urchins'),('8','npc',7,80,'<b>Angler</b>'),('9','npc',10,79,'<b>Angler</b> fighting something huge'),('10','npc',17,80,'<b>Angler</b> — how Blackmouths are made'),('11','npc',23,81,'<b>Angler</b> — how Whitemouths are made'),('12','npc',7,107,'<b>Grouper master</b>'),('13','npc',22,113,'<b>Angler</b> — high waves')]}
if __name__=='__main__':
    for m in range(1,8): print(m,len(fishmap(m)))
    for m,L in PLACES.items():
        im=base(m); d=ImageDraw.Draw(im)
        for q in L:
            t,k,x,y=q[:4]; r=17; cy=y*32+16+(0 if k=='npc' else 0)
            if k=='npc' or (t in 'JBR'): cy-=30                      # ghim ở trên đầu nhân vật, không che
            else: cy-=14
            dot(d,min(im.width-18,x*32+16),max(18,cy),t,k,r)
        layout(m,im).save(OUT+'umi-place-map-%s.webp'%SL[AR[m-1]],quality=88,method=5)
    import subprocess
    # phòng bạch tuộc
    im=Image.open('data/guide/maps_raw/m8.png').convert('RGB').crop((51*16-6,49*16,62*16+6,62*16)); s=5; im=im.resize((im.width*s,im.height*s),0); d=ImageDraw.Draw(im)
    X=lambda x:(x-51)*16*s+6*s; Y=lambda y:(y-49)*16*s
    for x in range(52,62): d.line((X(x),Y(52),X(x),Y(61)),fill=(120,150,210),width=1)
    for y in range(52,62): d.line((X(52),Y(y),X(61),Y(y)),fill=(120,150,210),width=1)
    for (x,y,t,k) in ((54,56,'1','npc'),(56,57,'2','npc'),(57,54,'3','npc'),(60,56,'A','chest'),(52,54,'B','chest'),(56,52,'C','chest')): dot(d,X(x)+62,Y(y)+16,t,k,20)
    im.save(OUT+'umi-octopus-cave.webp',quality=92)
    for i in range(35): Image.open('data/guide/foe_grid/%02d.png'%i).save(OUT+'umi-animal-%02d-%s.webp'%(i+1,FOES[i]['name'].lower().replace(' ','-')),quality=88)
