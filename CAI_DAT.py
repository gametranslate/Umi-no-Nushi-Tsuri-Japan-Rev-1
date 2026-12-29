#!/usr/bin/env python3
"""Chuẩn bị bộ source sau khi giải nén (Linux hoặc WSL).
   python3 CAI_DAT.py "đường/dẫn/Umi no Nushi Tsuri (Japan) (Rev 1).sfc"
Việc làm: kiểm CRC ROM gốc, chép ROM vào hai chỗ cần dùng, đổi đường dẫn cũ trong script sang thư mục này,
bật quyền chạy cho asar và snes9x, tạo lại bản đồ phóng 2x cho video."""
import sys,os,zlib,glob,shutil
R=os.path.dirname(os.path.abspath(__file__)); OLD='/home/'+'claude'; P=R+'/Umi-no-Nushi-Tsuri-Japan-Rev-1'
if len(sys.argv)<2: sys.exit(__doc__)
b=open(sys.argv[1],'rb').read(); c='%08X'%zlib.crc32(b)
if c!='C985F568': sys.exit('ROM không đúng: CRC32 %s, cần C985F568 (Rev 1, không header)'%c)
for t in (P+'/rom/Umi no Nushi Tsuri (Japan) (Rev 1).sfc',R+'/_gt_tools/jp.sfc'):
    os.makedirs(os.path.dirname(t),exist_ok=True)
    if not os.path.exists(t): open(t,'wb').write(b)
n=0
for d in (P+'/adapter',R+'/umi_guide',R+'/video'):
    for f in glob.glob(d+'/**/*.py',recursive=True):
        s=open(f,encoding='utf-8').read()
        if OLD in s: open(f,'w',encoding='utf-8').write(s.replace(OLD,R)); n+=1
for f in (R+"/_gt_tools/asar/build/asar/bin/asar",R+"/_gt_tools/snes9x/libretro/snes9x_libretro.so"):
    if os.path.exists(f): os.chmod(f,0o755)
    else: print("Thiếu (xem README.md, mục build):",f)
for d in ('tmp','build/out','build/test','handoff'): os.makedirs(P+'/'+d,exist_ok=True)
try:
    from PIL import Image
    for f in glob.glob(R+'/video/maps/m[1-7].png'):
        i=Image.open(f).convert('RGB'); i.resize((i.width*2,i.height*2),0).save(os.path.join(os.path.dirname(f),'x2_'+os.path.basename(f)))
except ImportError: print('Thiếu Pillow: pip install pillow numpy')
print('xong: ROM đúng, đổi đường dẫn trong %d file.\nBuild: cd "%s" && python3 adapter/finish.py   (CRC32 phải ra 87B9C47A)'%(n,P))
