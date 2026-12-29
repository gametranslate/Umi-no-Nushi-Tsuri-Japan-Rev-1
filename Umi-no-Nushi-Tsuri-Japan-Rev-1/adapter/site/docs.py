import json,os,shutil,glob
os.chdir('/home/claude/umi_guide'); PR='/home/claude/Umi-no-Nushi-Tsuri-Japan-Rev-1/'; b=json.load(open('bundle.json')); W=lambda f,s:open(f,'w',encoding='utf-8').write(s)
nm=len(os.listdir('1_guide/maps'))
W('HUONG_DAN.md','''# Umi no Nushi Tsuri – Bộ hoàn chỉnh: Guide + bài Patch + YouTube (23/12/2026)

## Trong bộ này có gì

| Thư mục | Nội dung | Hướng dẫn chi tiết |
|---|---|---|
| `1_guide/` | 5 trang guide, thẻ cho trang Guides, %d ảnh map/con vật, 5 ảnh og + ảnh bìa, `preview/` để xem thử offline | `1_guide/HUONG_DAN_DANG_BAI.md` |
| `2_patch_post/` | Bài patch `post.html`, ảnh, file patch zip v1.0 | `2_patch_post/HUONG_DAN_DANG_POST.md` |
| `4_youtube/` | Video 21 phút 48 giây, thumbnail bạn gửi (thu về 1280×720), phụ đề `.srt` | Mục YouTube bên dưới |
| `data/` | Số liệu đọc từ ROM và nguồn tham khảo | `data/ROM_TABLES.md`, `data/sources.md` |

Không có trang Missables như bộ ONI: game này không có gì mất vĩnh viễn. Thay vào đó là Fish List và Animal Guide.

## Thứ tự đăng

**Cách nhanh:** nén cả thư mục `umi_guide_complete` thành zip (hoặc dùng luôn file zip đã gửi), vào Posts › Import bundle, bấm Upload and check, đọc lại rồi bấm Publish everything.

**Đăng tay:**
1. Up ảnh trong `1_guide/maps/`, `1_guide/og/` và `2_patch_post/media/`. HTML đang trỏ `/wp-content/uploads/2026/12/`; nếu up sang tháng 1 thì Ctrl+H đổi thành `/2027/01/`.
2. Đăng bài patch, slug `umi-no-nushi-tsuri-english-patch`.
3. Đăng 5 trang guide, trang cha trước.
4. Chèn `hub-card.html` vào trang Guides, cạnh các thẻ đang có.

## YouTube (GT Posts Kit 2.61.0 trở lên)

- `youtube-video.mp4` (1080p, 295 MB) và `youtube-thumbnail.png` đã nằm sẵn trong `4_youtube/`. Tiêu đề, mô tả (có mốc chương) và tag nằm trong `bundle.json`.
- Đọc lại Description ở màn kiểm tra trước khi publish.
- Sau khi đăng: **Open the comment** → ⋮ → Pin.
- Phụ đề đã hiện sẵn trong hình. `subtitles-en.srt` để up thêm vào YouTube Studio nếu muốn khán giả bật tự dịch.
- Giọng đọc là giọng máy (Kokoro).

## Khác với bộ mẫu ONI

- Đầu file `post.html` của ONI dính một đoạn chú thích bị hỏng, làm trình duyệt bỏ qua màu và khung của cả bài nếu dán nguyên file. Bài này đã bỏ đoạn đó. Nên kiểm tra lại bài ONI trên site.
- Mục "Controls added by the patch" đổi thành "Controls worth knowing" vì bản dịch không thêm nút mới.
- Icon đầu trang guide là con cá thay cho bản đồ kho báu.

## Độ tin cậy

- **Đọc từ ROM:** 1.792 điểm câu, cỡ cá, giờ cắn câu, mồi, cần, lưỡi câu, giá, hàng tiệm, chỉ số và vùng yếu điểm của 35 con vật, luật nâng cấp thuyền, đồng hồ khát, độ căng dây.
- **Chạy thử trong giả lập:** tên bí mật Funetaro, lời giải phòng bạch tuộc (chạy đủ các bước từ đầu tới cuối), cửa ra vào, vị trí nhân vật.
- **Theo người chơi Nhật (có gắn nhãn Public guides):** điều kiện mở phần kết là đủ 108 loài rồi save và load lại.
- GameFAQs chỉ có trang thông tin phát hành, không có guide cho game này.

## Đã kiểm tra

- 5 trang guide và bài patch ở 1000–1100 px và 375 px: không lỗi JavaScript, không ảnh hỏng, không link chết trong trang, không tràn ngang. Tick giữ nguyên sau khi tải lại và dùng chung giữa các trang.
- Patch trong zip vá lên ROM gốc ra đúng CRC32 `18EAF46A`.
- **Chưa làm:** đăng thử lên site thật, xem thẻ trong trang Guides hiện tại, chơi tự nhiên từ đầu đến cuối, máy thật, Mesen/bsnes.
'''%nm)
rows='\n'.join('| %d | %s | `%s` | %s | %s | %s |'%(i+1,p['title'],p['slug'],'Guides' if i==0 else 'Umi no Nushi Tsuri',p['html'].split('/')[1],p['seo']['og_image']) for i,p in enumerate(b['pages']))
seo='\n\n'.join('**%s**\n- SEO Title: `%s`\n- Description: `%s`\n- Focus Keyword: `%s`'%(p['title'],p['seo']['title'],p['seo']['description'],p['seo']['keywords'][0]) for p in b['pages'])
W('1_guide/HUONG_DAN_DANG_BAI.md','''# Umi no Nushi Tsuri – đăng guide lên gametranslate.us

## Cấu trúc URL
```
/guides/umi-no-nushi-tsuri/                        ← 1-hub.html
/guides/umi-no-nushi-tsuri/complete-walkthrough/   ← 2-complete-walkthrough.html
/guides/umi-no-nushi-tsuri/fish-list/              ← 3-fish-list.html
/guides/umi-no-nushi-tsuri/animals/                ← 4-animals.html
/guides/umi-no-nushi-tsuri/secrets/                ← 5-secrets.html
```
Tất cả là **Page**, không phải Post.

## Bước 1 – Up ảnh
Up toàn bộ `maps/` (%d file) và `og/` (5 ảnh og + `umi-pixel-cover-512x512.webp`). Giữ nguyên tên file. Mở một ảnh, xem File URL: nếu không phải `/2026/12/` thì Ctrl+H trong các file HTML trước khi dán.

## Bước 2 – Tạo 5 trang (cha trước, con sau)
Mỗi trang: khối Shortcode `[rank_math_breadcrumb]`, rồi khối Custom HTML dán cả file. Walkthrough và Fish List nên dán trong Code editor (Ctrl+Shift+Alt+M). Đăng bằng tài khoản Administrator để WordPress không xoá `<script>`. Không đặt Featured image.

| # | Title (H1) | Slug | Parent | File | Ảnh chia sẻ |
|---|---|---|---|---|---|
%s

## Bước 3 – Rank Math
%s

## Bước 4 – Thẻ trên trang Guides
Dán `hub-card.html` vào danh sách thẻ, giữ nguyên các thẻ cũ. Thẻ dùng ảnh `umi-pixel-cover-512x512.webp`, cắt từ thumbnail bạn gửi. Muốn dùng ảnh CDN khác thì đổi `data-img`.

## Sau khi đăng
- Tick một con cá ở Fish List, mở Walkthrough xem đã tick theo chưa.
- Gõ "Black Sea Bream" vào ô tìm kiếm, bấm Enter.
- Nút "English patch" trỏ tới `/umi-no-nushi-tsuri-english-patch/`; bài patch phải đúng slug này.
'''%(nm,rows,seo))
P=b['post']
W('2_patch_post/HUONG_DAN_DANG_POST.md','''# Đăng bài patch Umi no Nushi Tsuri

Bài này là **Post**, một khối Custom HTML, không có JavaScript.

1. Up ảnh trong `media/` (6 ảnh trong bài, `umi-english-patch-featured.png` 1200×630 làm Featured image; `umi-english-patch-tackle.png` là ảnh dự phòng).
2. File tải về: `media/Umi-no-Nushi-Tsuri-English-v1.0.zip` (patch IPS, README, shortcut ROM Patcher). Nút Download dùng shortcode của plugin, không có link cứng.
3. Tạo bài:
   - **Tiêu đề:** `%s`
   - **Slug:** `%s`
   - **Tags:** %s
   - **Alt ảnh đại diện:** `%s`
   - **Excerpt:** `%s`
   - Bật Allow comments.
4. Rank Math:
   - **Title:** `%s`
   - **Description:** `%s`
   - **Focus Keyword:** %s

## Số liệu để đối chiếu
- 1.244/1.244 mục chữ (500 câu thoại và thông báo, 109 trang cá, còn lại là đồ, tên, báo, menu).
- ROM gốc Rev 1: CRC32 C985F568, 2 MB.
- ROM sau vá v1.0: CRC32 18EAF46A, SHA-1 c97198a76476f3e598a0122a73fea559a0f42ca5, 3 MB.
- Chỉ thử trên Snes9x. Bài viết ghi rõ điều này và ghi chưa có ai chơi trọn một lượt tự nhiên.
'''%(P['title'],P['slug'],', '.join('`%s`'%t for t in P['tags']),P['featured']['alt'],P['excerpt'],P['seo']['title'],P['seo']['description'],', '.join('`%s`'%k for k in P['seo']['keywords'])))
# --- data
import data_mod as D
os.chdir('/home/claude/umi_guide')
J=lambda f,o:json.dump(o,open('data/'+f,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
J('fish.json',[{k:v for k,v in f.items() if k!='raw'} for f in D.FISHL]); J('tackle.json',dict(rods=D.RODS,hooks=D.HOOKS,lures=D.LURES,baits=D.BAITS,floats_sinkers=D.RIGS)); J('items.json',dict(food=D.FOOD,tools=D.TOOLS)); J('animals.json',D.FOES); J('shops.json',D.SHOP)
for f in glob.glob(PR+'data/guide/npc_text_*.json')+[PR+'data/guide/npc_raw.json']: shutil.copy(f,'data/')
W('data/ROM_TABLES.md','''# Bảng dữ liệu trong ROM (Japan Rev 1, CRC32 C985F568)

| Bảng | Địa chỉ | Định dạng |
|---|---|---|
| Cá | 87:C219−19h, 33 byte × 113 | +00 cỡ thường, +02 cỡ tối đa (word) · +08/+09 độ sâu · +0B bit3 đêm, bit4 ngày, bit5 gai · +10 sức kéo · +14 độ căng khởi đầu (số bit) · +17 nhóm mồi (word) |
| Điểm câu | 87:9800+200h×(khu−1): loài · 87:A600: X · 87:B400: Y | 256 word mỗi khu; loài = số thứ tự + 1 |
| Cần câu | 86:899E−8, 12 byte | +02 tầm dây · +03/+04 loài hợp · +07 cỡ cá (0–3) · +0A giá |
| Lưỡi câu | 86:8542−7, 13 byte | +00 cỡ · +01 loài hợp · +06 số lưỡi · +09 giá |
| Mồi giả | 86:8794−10, 12 byte | +01 cỡ · +02 loài hợp · +06 nhóm mồi · +08 giá |
| Mồi | 86:8024−12, 14 byte | +08 nhóm mồi · +0A giá |
| Đồ ăn | 86:8C05−4, 8 byte | +00 stamina · +01 khát · +06 giá |
| Con vật | 86:9074−73, 75 byte × 35 | +00 HP · +01 tỉ lệ chạy thoát /256 · +04 độ thân · +05 EXP · +06/+07 ăn cá/đồ ăn · +08 kiểu đánh · +09 lưới 8×8 yếu điểm (xếp theo cột) |
| EXP nâng stamina | 83:D5E4 | word |

Luật đọc trong mã: độ căng $0F7E và so khớp đồ câu 84:9600–9943; khát 80:B27F và 80:B336; bạch tuộc 85:C2D2–C7D0; Jizo 83:A0D7 và 81:E80D; số con vật theo độ thân 80:E185; tên bí mật 81:98EB.
Nhân vật và cửa: chạy trong giả lập snes9x (`npc_text_*.json`: ô đứng, toạ độ, mã câu thoại).
''')
W('data/sources.md','''# Nguồn và độ tin cậy

- **ROM/giả lập:** toàn bộ số liệu, bản đồ, điểm câu, yếu điểm. Script tiếng Nhật và bản dịch: `T###`.
- **Người chơi Nhật (đối chiếu thứ tự truyện, điều kiện phần kết):** note.com/yakiuken – 矢木羽研 (2026-10-14); note.com/taka_tv_show – タカ (2025-07-18); oyururi.info – おゆるり (2023-07-17, 2025-11-24); retrogamemania.xyz – ゆぶね (2020-12-09, 2023-10-24); xneo.jp/uminonushi (2018-08-23).
- **Thông tin phát hành:** GameFAQs 571466 (19/7/1996, SHVC-A6UJ-JPN; không có guide), Wikipedia tiếng Nhật, superfamicom.org.
- **Chưa xác nhận bằng chơi thật:** điều kiện 108 loài + save/load để mở phần kết.
''')
print('docs ok',nm)
