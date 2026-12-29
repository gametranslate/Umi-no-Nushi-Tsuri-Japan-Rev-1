#!/usr/bin/env python3
"""playtest/shots/ui → một file HTML tự chứa.  python3 adapter/gallery_html.py <out.html> [CRC]"""
import sys,os,json,base64,io,html
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]
S=open(H+'/gallery.py',encoding='utf-8').read(); import re
GR=re.findall(r"@grp\('(\w+)','([^']+)'",S)
en=json.load(open('playtest/shots/ui/en.json')); JPK={x[1] for x in json.load(open('playtest/shots/ui/jp.json'))}
def nojp(k):
    g,n=k.rsplit('_',1); n=int(n); return (g=='cup' and n>=5) or (g=='fight' and n>=8) or (g=='board' and n>=5)
def b64(p,box=None):
    i=Image.open(p).convert('RGB')
    if box: i=i.crop(box)
    q=i.quantize(256,dither=0) if len(i.getcolors(70000))<=256 else i
    b=io.BytesIO(); q.save(b,'PNG'); return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
FIX=[('T308', 'Thuyền, không có tiền', 'Hai trang còn một, không còn trang chỉ có chữ "port."', None),
('T575', 'Đón em bé', 'Không còn trang chỉ có chữ "that!"', None),
('T480', 'Hiroki', 'Hết khung mới xuống dòng, gọn trong một trang.', None),
('T559', 'Lúc sinh em bé', 'Dòng đầu lấp đầy khung.', None),
('T614', 'Chú chó ở bãi biển', 'Gọn trong một trang.', None),
('T357', 'Giải câu cá', 'Mỗi trang dừng ở chỗ hợp lý, số và đơn vị luôn đi liền.', None)]
FIX=[f for f in FIX if os.path.exists('tmp/ba/%s_old.png'%f[0])]      # phần trước/sau chỉ có khi còn ảnh so sánh
o=[]; w=o.append
crc=sys.argv[2] if len(sys.argv)>2 else ''
w('''<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Umi no Nushi Tsuri: toàn bộ UI để kiểm lỗi</title><style>
:root{--bg:#f3f5f7;--card:#fff;--ink:#17212b;--dim:#5a6774;--line:#d5dce3;--acc:#0b5c8a;--bad:#b3261e;--w:256px}
@media(prefers-color-scheme:dark){:root{--bg:#10161c;--card:#182129;--ink:#e6ecf1;--dim:#9aa8b5;--line:#2b3742;--acc:#6cb8e6;--bad:#ff8a80}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,"Segoe UI",Roboto,Arial,sans-serif}
main{max-width:1500px;margin:0 auto;padding:24px 16px 80px}h1{font-size:26px;line-height:1.25;margin:0 0 6px}h2{font-size:20px;margin:44px 0 12px;padding-top:12px;border-top:1px solid var(--line)}h2 small{font-weight:400;color:var(--dim);font-size:14px;margin-left:8px}p{margin:0 0 12px;max-width:75ch}
.dim{color:var(--dim)}nav{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0}nav a,button{font:inherit;font-size:14px;color:var(--acc);background:var(--card);border:1px solid var(--line);border-radius:6px;padding:6px 12px;text-decoration:none;cursor:pointer;min-height:36px}button[aria-pressed=true]{background:var(--acc);color:var(--card);border-color:var(--acc)}a:focus-visible,button:focus-visible,textarea:focus-visible,input:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0}.bar span{font-size:14px;color:var(--dim);margin-right:2px}.gap{width:12px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,calc(var(--w) + 18px)),max-content));gap:14px;align-items:stretch}body.jp .grid{grid-template-columns:repeat(auto-fill,minmax(min(100%,calc(var(--w)*2 + 26px)),max-content))}
figure{margin:0;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px;display:flex;flex-direction:column;gap:8px}figure.bad{border-color:var(--bad);box-shadow:0 0 0 1px var(--bad)}
.pics{display:flex;gap:8px;flex-wrap:wrap}.pics img{display:block;width:var(--w);max-width:100%;height:auto;image-rendering:pixelated;border-radius:3px;cursor:zoom-in}.pics img.j{display:none}body.jp .pics img.j{display:block}
figcaption{font-size:14px;line-height:1.4;max-width:var(--w)}body.jp figcaption{max-width:none}figcaption b{font-weight:500;color:var(--dim);font-size:12px;display:block}
.mk{margin-top:auto;display:flex;gap:8px;align-items:center}.mk button{padding:4px 10px;min-height:32px;color:var(--dim)}.bad .mk button{color:var(--bad);border-color:var(--bad)}.mk input{display:none;flex:1;min-width:0;font:inherit;font-size:14px;padding:4px 8px;min-height:32px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink)}.bad .mk input{display:block}
.fix{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,470px),1fr));gap:14px}.fix div.f{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px}.fix h3{margin:0 0 4px;font-size:16px}.fix p{font-size:14px;margin-bottom:10px}.ba{display:flex;flex-wrap:wrap;gap:12px}.ba img{max-width:100%;image-rendering:pixelated;display:block;border-radius:3px}.ba span{font-size:12px;color:var(--dim)}
textarea{width:100%;min-height:120px;font:14px/1.5 ui-monospace,Consolas,monospace;padding:10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink)}
dialog{border:0;padding:0;background:#000;max-width:100vw;max-height:100vh}dialog::backdrop{background:#000c}dialog img{display:block;width:min(100vw,calc(100vh*256/224),1024px);image-rendering:pixelated;cursor:zoom-out}ul{margin:0 0 12px;padding-left:20px;max-width:75ch}
</style></head><body><main id="top">''')
w('<h1>Umi no Nushi Tsuri: toàn bộ UI để kiểm lỗi</h1><p class="dim">%d ảnh chụp thật trong emulator từ bản build CRC32 %s. Bấm vào ảnh để phóng to.</p>'%(len(en),crc))
w('<p>Thấy lỗi ở ảnh nào thì bấm <b>Báo lỗi</b> dưới ảnh đó và ghi chú. Danh sách tự gom ở cuối trang để anh sao chép gửi lại.</p>')
w('<div class="bar"><span>Cỡ ảnh</span><button data-w="256">Nhỏ</button><button data-w="384">Vừa</button><button data-w="512">Lớn</button><i class="gap"></i><button id="jp" aria-pressed="false">Hiện bản Nhật bên cạnh</button></div>')
w('<nav aria-label="Các nhóm màn hình">'+('<a href="#fix">Đã sửa đợt này</a>' if FIX else '')+''.join('<a href="#%s">%s</a>'%(k,html.escape(t)) for k,t in GR)+'<a href="#list">Danh sách lỗi</a></nav>')
if FIX: w('<h2 id="fix">Đã sửa trong đợt này</h2>')
w('<div class="fix">')
for k,t,d,b in FIX: w('<div class="f"><h3>%s</h3><p>%s</p><div class="ba"><div><span>Trước</span><img alt="%s trước khi sửa" src="%s"></div><div><span>Sau</span><img alt="%s sau khi sửa" src="%s"></div></div></div>'%(t,html.escape(d),t,b64('tmp/ba/%s_old.png'%k,b),t,b64('tmp/ba/%s_new.png'%k,b)))
w('</div>')
w('''<h2 id="note">Lưu ý khi xem</h2><ul><li>Tiền, đồ, cá và thể lực trong ảnh là số liệu tôi bơm vào để mở đủ mọi màn, không phải tiến độ chơi thật.</li><li>Khung Yes / No trong tiệm đồ câu giữ chỗ cũ vì bên dưới là danh sách hàng. Mũi tên của menu phía sau còn thấy, bản Nhật cũng vậy.</li><li>Trong tiệm và nhà trọ, khung trạng thái ghi Home vì bản Nhật cũng ghi 家.</li><li>Logo 海のぬし釣り ở title và các tranh minh hoạ giữ nguyên theo luật LogoSafe.</li><li>Màn cá treo trên dây: dây câu đè lên khung chữ, giống bản Nhật.</li></ul>''')
for k,t in GR:
    L=[x for x in en if x[0]==k]; w('<h2 id="%s">%s<small>%d ảnh</small></h2><div class="grid">'%(k,html.escape(t),len(L)))
    for _,n,c in L:
        c=html.escape(c); w('<figure id="%s"><div class="pics"><img loading="lazy" width="256" height="224" alt="%s" src="%s">'%(n,c,b64('playtest/shots/ui/en/%s.png'%n)))
        if n in JPK and not nojp(n): w('<img class="j" loading="lazy" width="256" height="224" alt="Bản Nhật: %s" src="%s">'%(c,b64('playtest/shots/ui/jp/%s.png'%n)))
        w('</div><figcaption><b>%s</b>%s</figcaption><div class="mk"><button type="button">Báo lỗi</button><input aria-label="Ghi chú lỗi %s" placeholder="Lỗi gì?"></div></figure>'%(n,c,n))
    w('</div><p style="margin-top:12px"><a href="#top" style="color:var(--acc);font-size:14px">Về đầu trang</a></p>')
w('''<h2 id="list">Danh sách lỗi</h2><p class="dim" id="cnt">Chưa đánh dấu ảnh nào.</p><textarea id="out" readonly aria-label="Danh sách lỗi"></textarea><div class="bar"><button id="copy">Sao chép danh sách</button><span id="ok" role="status"></span></div></main><dialog id="z"><img alt=""></dialog><script>
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)],K='umi-ui-bugs';let B={};try{B=JSON.parse(localStorage.getItem(K))||{}}catch(e){}
function list(){const L=$$('figure').filter(f=>f.id in B).map(f=>f.id+' | '+$('figcaption',f).lastChild.data+' | '+(B[f.id]||'(chưa ghi chú)'));$('#out').value=L.join('\\n');$('#cnt').textContent=L.length?L.length+' ảnh có lỗi.':'Chưa đánh dấu ảnh nào.';try{localStorage.setItem(K,JSON.stringify(B))}catch(e){}}
$$('figure').forEach(f=>{const b=$('.mk button',f),i=$('.mk input',f),s=()=>{const on=f.id in B;f.classList.toggle('bad',on);b.textContent=on?'Bỏ đánh dấu':'Báo lỗi'};if(f.id in B)i.value=B[f.id];s();b.onclick=()=>{if(f.id in B)delete B[f.id];else B[f.id]=i.value;s();list();if(f.id in B)i.focus()};i.oninput=()=>{B[f.id]=i.value;list()}});list();
function size(w){document.documentElement.style.setProperty('--w',w+'px');$$('[data-w]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.w==w))}size(256);$$('[data-w]').forEach(b=>b.onclick=()=>size(b.dataset.w));
$('#jp').onclick=e=>{const on=document.body.classList.toggle('jp');e.target.setAttribute('aria-pressed',on)};
const z=$('#z');$$('.pics img,.ba img').forEach(i=>i.onclick=()=>{$('img',z).src=i.src;$('img',z).alt=i.alt;z.showModal()});z.onclick=()=>z.close();
$('#copy').onclick=async()=>{const t=$('#out');try{await navigator.clipboard.writeText(t.value)}catch(e){t.select();document.execCommand('copy')}$('#ok').textContent='Đã sao chép'};
</script></body></html>''')
open(sys.argv[1],'w',encoding='utf-8').write('\n'.join(o)); print(sys.argv[1],os.path.getsize(sys.argv[1])//1024,'KB',len(en),'ảnh')
