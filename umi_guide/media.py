import subprocess,os
from PIL import Image,ImageDraw,ImageFont
C='/home/claude/video/clips/'; M='2_patch_post/media/'
def grab(clip,t): 
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',C+clip+'.mkv','-frames:v','1','/tmp/g.png'],check=True); return Image.open('/tmp/g.png').convert('RGB')
SH={'title':('title',14),'dialogue':('intro1',15),'fishing':('fight2',15),'battle':('cat',5),'notes':('notes',14),'tackle':('tackle',6.5),'newspaper':('paper',3)}
I={k:grab(*v) for k,v in SH.items()}
for k,i in I.items(): assert i.size==(256,224); i.resize((512,448),0).save(M+'umi-english-patch-%s.png'%k)
P=lambda n:ImageFont.truetype('/home/claude/video/fonts/ps2p.ttf',n); BLUE=(26,111,224); DEEP=(15,63,143); YEL=(255,194,51); INK=(22,35,58)
def T(d,x,y,t,s,f='white',sh=0,c=DEEP):
    q=t.split('·'); 
    for i,p in enumerate(q):
        if sh: d.text((x+sh,y+sh),p,font=P(s),fill=c)
        d.text((x,y),p,font=P(s),fill=f); x+=P(s).getlength(p)
        if i<len(q)-1: u=s//5; d.rectangle((x+s//2-u,y+s//2-u,x+s//2+u-1,y+s//2+u-1),fill=f); x+=s
def bg():
    im=Image.new('RGB',(1200,630),BLUE); d=ImageDraw.Draw(im)
    for x in range(0,1200,30): d.line((x,0,x,630),fill=(34,119,231))
    for y in range(0,630,30): d.line((0,y,1200,y),fill=(34,119,231))
    return im,d
im,d=bg(); T(d,60,58,'GAME TRANSLATE · SNES',19,YEL); T(d,60,106,'Umi no',44,'white',4); T(d,60,170,'Nushi Tsuri',44,'white',4); T(d,60,248,'ENGLISH PATCH v1.0',26,YEL)
for i,t in enumerate(('109 fish, all in English','Story, menus & battles','Proportional text','Faster dialogue')): T(d,63,319+42*i,'+ '+t,17 if i==0 else 17)
d.rectangle((66,517,476,578),fill=DEEP if 0 else INK); d.rectangle((60,510,470,572),fill=YEL,outline=INK,width=5); d.text((87,527),'FREE DOWNLOAD',font=P(26),fill=INK)
def fr(i,x,y,w,h):
    d.rectangle((x+8,y+8,x+w+8,y+h+8),fill=DEEP); d.rectangle((x,y,x+w,y+h),fill=INK); im.paste(i.resize((w-11,h-11),Image.LANCZOS if (w-11)%256 else 0),(x+6,y+6))
fr(I['title'],814,38,332,291); fr(I['fishing'],554,294,332,291); fr(I['battle'],894,364,268,236)
im.save(M+'umi-english-patch-featured.png')
B=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30)
mp=Image.open('/home/claude/video/maps/m1.png').convert('RGB').crop((210,0,682,472))
for k,(t,s,pic) in {'hub':(None,'English patch & guides',mp),'walkthrough':('Complete Walkthrough','Every area · fishing maps',mp),'fish':('Fish List','109 species · spots · bait',I['fishing'].crop((16,0,240,224)).resize((472,472),0)),'animals':('Animal Guide','35 animals · weak points',Image.open('1_guide/maps/umi-animal-05-calico-cat.webp').convert('RGB').crop((12,0,372,360)).resize((472,472),0)),'secrets':('Secrets & Mechanics','Hidden rules, explained',I['title'].crop((20,0,244,224)).resize((472,472),0))}.items():
    im=Image.new('RGB',(1200,630),INK); d=ImageDraw.Draw(im); d.rectangle((10,10,1189,619),fill=BLUE); d.rectangle((40,71,511,542),fill=INK); im.paste(pic.resize((462,462),0) if pic.size!=(472,472) else pic.crop((5,5,467,467)),(45,76))
    T(d,539,93,'GAME TRANSLATE · SNES',16,YEL); T(d,539,150,'Umi no',40,'white',4); T(d,539,215,'Nushi Tsuri',40,'white',4)
    if t: T(d,539,303,t,26,YEL,2)
    d.text((540,322 if not t else 372),s,font=B,fill='white') if 1 else 0
    T(d,539,537,'gametranslate.us',16); im.save('1_guide/og/og-umi-%s.png'%k)
Image.open('/mnt/user-data/uploads/0babd4cd-image.png').convert('RGB').crop((15,195,435,615)).resize((512,512),Image.LANCZOS).save('1_guide/og/umi-pixel-cover-512x512.webp',quality=92)
W=Image.new('RGB',(1810,1500)); W.paste(Image.open(M+'umi-english-patch-featured.png'),(0,0))
for i,k in enumerate(('hub','walkthrough','fish','animals','secrets')): W.paste(Image.open('1_guide/og/og-umi-%s.png'%k).resize((600,315)),((1205,i*320) if i<2 else ((i-2)*605,640)))
for i,k in enumerate(I): W.paste(I[k],(i*258,965))
W.paste(Image.open('1_guide/og/umi-pixel-cover-512x512.webp').resize((256,256)),(0,1200)); W.save('/tmp/f.png')
