import json,os,shutil,zipfile,re,zlib,glob
os.chdir('/home/claude/umi_guide'); O='/home/claude/oni/oni_guide_complete/'; PR='/home/claude/Umi-no-Nushi-Tsuri-Japan-Rev-1/'
E=PR+'build/out/Umi no Nushi Tsuri (English)'; CRC='%08X'%zlib.crc32(open(E+'.sfc','rb').read())
RD='''UMI NO NUSHI TSURI - ENGLISH PATCH
Super Famicom (SNES) | v1.0

HOW TO APPLY THE ENGLISH PATCH

No software installation or technical knowledge needed!

1. Open our online ROM Patcher:
   https://gametranslate.us/tools/rom-patcher/
   (You can also visit https://gametranslate.us/.)

2. Drag and drop your ORIGINAL JAPANESE .SFC file into the patcher.

3. Drag and drop the patch file:
   - Umi no Nushi Tsuri (English) v1.0.ips

4. Click "Apply Patch" and save the patched .SFC file.

That's it! Your English-patched game is ready.

IMPORTANT NOTES

- Extract the downloaded ZIP before patching.
- Always use a clean, unmodified Japanese game file, Rev 1
  (2 MB, CRC32 C985F568). Do not apply the patch to an already
  translated or modified game.
- If your file has a 512-byte copier header (2,097,664 bytes), the
  online patcher removes it for you.
- Keep a backup of your original game files.

PLAYING THE GAME

The patched game is 3 MB (CRC32 %s). It was tested in Snes9x.
Mesen, bsnes, ares and flash carts should work too, but have not
been tested yet.

NEED HELP?

Visit https://gametranslate.us/
Complete English walkthrough:
https://gametranslate.us/guides/umi-no-nushi-tsuri/

This download contains patch files only, not the original game.
Please use your own legally obtained Japanese game copy.
Original game rights belong to their respective owners.
Please do not re-upload this patch (or a patched game) to other sites
without written permission. Share this link instead:
https://gametranslate.us/umi-no-nushi-tsuri-english-patch/
'''%CRC
Z='2_patch_post/media/Umi-no-Nushi-Tsuri-English-v1.0.zip'
with zipfile.ZipFile(Z,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    z.write(E+'.ips','Umi no Nushi Tsuri (English) v1.0.ips'); z.writestr('README.txt',RD.replace('\n','\r\n')); z.write('/tmp/oz/GameTranslate.us Online Rom Patcher.url','GameTranslate.us Online Rom Patcher.url')
# thử vá lại từ zip
z=zipfile.ZipFile(Z); p=z.read('Umi no Nushi Tsuri (English) v1.0.ips'); b=bytearray(open(glob.glob(PR+'rom/*.sfc')[0],'rb').read()); i=5
while p[i:i+3]!=b'EOF':
    o=int.from_bytes(p[i:i+3],'big'); n=int.from_bytes(p[i+3:i+5],'big'); i+=5
    if n: d=p[i:i+n]; i+=n
    else: d=p[i+2:i+3]*int.from_bytes(p[i:i+2],'big'); i+=3
    if len(b)<o+len(d): b+=bytes(o+len(d)-len(b))
    b[o:o+len(d)]=d
assert '%08X'%zlib.crc32(b)==CRC; print('zip vá lại đúng',CRC,z.namelist())
# --- YouTube
Y='4_youtube/'; shutil.copy('/home/claude/video/out.mp4',Y+'youtube-video.mp4'); shutil.copy('/home/claude/video/subs.srt',Y+'subtitles-en.srt'); shutil.copy(O+Y+'thumbnail-style-ref.png',Y+'thumbnail-style-ref.png')
from PIL import Image
t=Image.open('/mnt/user-data/uploads/0babd4cd-image.png').convert('RGB'); t.resize((1280,720),Image.LANCZOS).save(Y+'youtube-thumbnail.png'); assert os.path.getsize(Y+'youtube-thumbnail.png')<2*1024*1024 or t.resize((1280,720),Image.LANCZOS).quantize(256).save(Y+'youtube-thumbnail.png') is None
chap=[l for l in open('/home/claude/video/chapters.txt').read().split('\n') if l.strip()]
d0=json.load(open(O+'bundle.json'))['youtube']['description']
desc='''🎣 *Umi no Nushi Tsuri (SNES) – 100% English Patch Released!*

A forgotten Japanese fishing RPG from the Super Famicom era is now available in English!

Originally released exclusively in Japan on July 19, 1996, by Pack-In-Video, Umi no Nushi Tsuri (Fishing for the Lord of the Sea) is the ocean entry in the series known in the West as Legend of the River King.

Pick one of four family members and set out from a small harbor town: Ichiro wants a four-meter blue marlin, Mari hopes to meet the gentle ocean sunfish, their mother needs a giant bluefin tuna, and their father has been challenged by a giant grouper!

Catch 109 species across seven areas, choose the right rod, hook and bait, win tournaments, make friends with animals (or fight them), upgrade the boat and sail to the far isles.

Thanks to the GameTranslate.us English fan translation, English-speaking players can finally explore this Japanese classic without the original language barrier!

✨ *English Patch Highlights:*

✅ 100% English fan translation (all 1,244 text entries)

✅ English story, menus, battles, items and shops

✅ All 109 pages of the Fishing Notes

✅ New proportional text, wider boxes and faster loading

✅ Fishing News, letters, maps and signs in English

✅ Free English translation patch

🎮 *Game Information:*
 

* Title: Umi no Nushi Tsuri 
* Japanese Title: 海のぬし釣り 
* English Meaning: Fishing for the Lord of the Sea 
* Platform: SNES / Super Famicom (SFC) 
* Genre: Fishing RPG 
* Original Release: July 19, 1996 
* Publisher: Pack-In-Video 
* Original Language: Japanese 
* Translation: English 
* English Patch: GameTranslate.us 


⏱️ *Chapters:*

'''+'\n'.join(chap)+'\n\n'+d0[d0.index('📥 *Download'):]
assert desc.count('{patch_url}')==1 and '<' not in desc and '>' not in desc and len(desc.encode())<5000,len(desc.encode()); print('mô tả',len(desc.encode()),'byte')
pr=open(O+Y+'CHATGPT_THUMBNAIL_PROMPT.md',encoding='utf-8').read()
open(Y+'CHATGPT_THUMBNAIL_PROMPT.md','w',encoding='utf-8').write('''Thiết kế YouTube thumbnail cho mình game **Umi no Nushi Tsuri** (海のぬし釣り, SNES, 1996) English patch 100%, phong cách vẽ pixel.

- Làm giống hệt phong cách ảnh ref mình gửi: logo game lớn góc trên bên trái, dòng chữ "ENGLISH PATCH" rồi "100%" thật to, băng chữ "SNES FAN TRANSLATION" bên dưới, huy hiệu tên máy góc trên bên phải, nhân vật và cá của game bên phải.
- Bạn tự tìm ảnh bìa (box art) gốc tiếng Nhật của game này trên web (MobyGames, Wikipedia, GameFAQs…), lấy nhân vật, cá và logo trên bìa làm nội dung chính, vẽ lại theo phong cách pixel như ảnh ref. Không dùng trang tải ROM.
- Tên game viết đúng: "UMI NO NUSHI TSURI".
- Khổ 16:9, 1280 × 720. Không để chữ hay chi tiết quan trọng ở góc dưới bên phải.

(Bộ này đã có sẵn `youtube-thumbnail.png` là ảnh bạn gửi, thu về 1280×720. Chỉ cần prompt này khi muốn làm ảnh khác.)
''')
# --- bundle.json
b=json.load(open(O+'bundle.json')); b['game']='Umi no Nushi Tsuri'; b['patch'].update(file=Z,folder='umi-no-nushi-tsuri')
P=b['post']; P.update(title='Umi no Nushi Tsuri English Patch (SNES) – Full Translation v1.0',slug='umi-no-nushi-tsuri-english-patch',tags=['Umi no Nushi Tsuri','Pack-In-Video','Super Famicom','Legend of the River King','Fishing RPG','English patch','fan translation'],featured={'file':'umi-english-patch-featured.png','alt':'Umi no Nushi Tsuri English patch for SNES – title screen, fishing and animal battle'},excerpt='Umi no Nushi Tsuri, the 1996 Super Famicom fishing RPG, is finally playable in English. Free patch with the full story, all 109 fish, wider text boxes and faster loading.')
P['seo']={'title':'Umi no Nushi Tsuri English Patch (SNES) – Free Download','description':'Play Umi no Nushi Tsuri (海のぬし釣り) in English. Free SNES patch for the fishing RPG: full story, 109 fish, wider text boxes and faster loading.','keywords':['Umi no Nushi Tsuri English patch','Umi no Nushi Tsuri translation','海のぬし釣り','Umi no Nushi Tsuri SNES','Legend of the River King SNES sea'],'og_image':'umi-english-patch-featured.png'}
b['youtube']={'title':'Umi no Nushi Tsuri (SNES) – 100% English Patch Released!','description':desc,'tags':['Umi no Nushi Tsuri','海のぬし釣り','Nushi Tsuri','Legend of the River King','Pack-In-Video','Super Famicom','Fishing RPG','SNES RPG']}
par=b['pages'][0]['parent']
def pg(k,t,sl,f,o,st,sd,kw,og,pa='hub'):
    d={'key':k,'title':t,'slug':sl,'parent':pa,'html':'1_guide/'+f}
    if o: d['menu_order']=o
    d['seo']={'title':st,'description':sd,'keywords':[kw],'og_image':og}; assert len(st)<=65 and len(sd)<=160,(len(st),len(sd),k); return d
G='Umi no Nushi Tsuri'
b['pages']=[pg('hub',G,'umi-no-nushi-tsuri','1-hub.html',0,G+' English Patch & Guides','Play Umi no Nushi Tsuri (SNES) in English. Get the fan translation patch, a full walkthrough, the complete fish list, an animal guide and secrets.','umi no nushi tsuri','og-umi-hub.png',par),
pg('walkthrough',G+' Complete Walkthrough','complete-walkthrough','2-complete-walkthrough.html',1,G+' Walkthrough (SNES) – Complete Guide','Umi no Nushi Tsuri walkthrough for the English patch: seven areas, four Lords, maps of every fishing spot, chests, tournaments and the octopus puzzle.','umi no nushi tsuri walkthrough','og-umi-walkthrough.png'),
pg('fish-list',G+' Fish List','fish-list','3-fish-list.html',2,G+' Fish List – All 109 Species','All 109 fish in Umi no Nushi Tsuri with size, time of day, areas, number of spots and every bait that works, read from the game data.','umi no nushi tsuri fish list','og-umi-fish.png'),
pg('animals',G+' Animal Guide','animals','4-animals.html',3,G+' Animal Guide – Weak Points','Weak points of all 35 animals in Umi no Nushi Tsuri, drawn on the battle screen, with HP, experience, taming food and escape odds.','umi no nushi tsuri animals','og-umi-animals.png'),
pg('secrets',G+' Secrets & Hidden Mechanics','secrets','5-secrets.html',4,G+' Secrets & Hidden Mechanics','The secret name, the hidden tension meter, tackle bonuses, growing fish, boat ranks and unused items in Umi no Nushi Tsuri.','umi no nushi tsuri secrets','og-umi-secrets.png')]
assert len(b['youtube']['title'])<=100 and P['translation_status']=='complete'
for f in [b['patch']['file'],P['html'],b['guides_hub']['card']]+[x['html'] for x in b['pages']]+['2_patch_post/media/'+P['featured']['file']]+['1_guide/og/'+x['seo']['og_image'] for x in b['pages']]+[m['path'] for m in b['media']]: assert os.path.exists(f),f
json.dump(b,open('bundle.json','w',encoding='utf-8'),ensure_ascii=False,indent=1); print('bundle ok',b['platform'],b['media'],b['guides_hub'])
# ảnh dùng trong HTML đều có trong media
have={os.path.basename(f) for f in glob.glob('1_guide/maps/*')+glob.glob('1_guide/og/*')+glob.glob('2_patch_post/media/*')}
for f in glob.glob('1_guide/*.html')+['2_patch_post/post.html']:
    for u in set(re.findall(r'/wp-content/uploads/2026/12/([^"]+)',open(f,encoding='utf-8').read())): assert u in have,(f,u)
