"""build + readback + ảnh + kiểm khung + cập nhật CRC trong HUMAN_QA.md. Dừng ở lỗi đầu tiên."""
import subprocess,sys,re,zlib
def r(*a):
    q=subprocess.run([sys.executable,*a],capture_output=True,text=True); t=(q.stdout+q.stderr).strip().split('\n')
    print('>',' '.join(a[:3]),'|',(t[0] if 'lean' in a[0] else t[-1])[:170])
    if q.returncode: print('\n'.join(t[-15:])); sys.exit(1)
r('adapter/build.py'); r('tools/lean.py','readback','build/readback.tsv'); r('adapter/gfx.py'); r('tools/lean.py','graphics-check'); r('adapter/pagefit.py'); r('adapter/boxfit.py'); r('tools/lean.py','textfit'); r('tools/lean.py','check','--all')
c='%08X'%zlib.crc32(open('build/out/Umi no Nushi Tsuri (English).sfc','rb').read()); s=open('HUMAN_QA.md',encoding='utf-8').read()
open('HUMAN_QA.md','w',encoding='utf-8').write(re.sub(r'(sfc`  ·  CRC32: `)[0-9A-F]{8}',r'\g<1>'+c,s)); print('CRC',c)
# patch áp lên ROM sạch phải ra đúng ROM build
import glob
b=bytearray(open(glob.glob('rom/*.sfc')[0],'rb').read()); p=open(glob.glob('build/out/*.ips')[0],'rb').read(); i=5
while p[i:i+3]!=b'EOF':
    o=int.from_bytes(p[i:i+3],'big'); n=int.from_bytes(p[i+3:i+5],'big'); i+=5
    if n: d=p[i:i+n]; i+=n
    else: d=p[i+2:i+3]*int.from_bytes(p[i:i+2],'big'); i+=3
    if len(b)<o+len(d): b+=bytes(o+len(d)-len(b))
    b[o:o+len(d)]=d
assert '%08X'%zlib.crc32(b)==c,'patch != ROM'; print('patch -> ROM: khớp')
