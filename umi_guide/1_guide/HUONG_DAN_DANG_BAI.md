# Umi no Nushi Tsuri – đăng guide lên gametranslate.us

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
Up toàn bộ `maps/` (48 file) và `og/` (5 ảnh og + `umi-pixel-cover-512x512.webp`). Giữ nguyên tên file. Mở một ảnh, xem File URL: nếu không phải `/2026/12/` thì Ctrl+H trong các file HTML trước khi dán.

## Bước 2 – Tạo 5 trang (cha trước, con sau)
Mỗi trang: khối Shortcode `[rank_math_breadcrumb]`, rồi khối Custom HTML dán cả file. Walkthrough và Fish List nên dán trong Code editor (Ctrl+Shift+Alt+M). Đăng bằng tài khoản Administrator để WordPress không xoá `<script>`. Không đặt Featured image.

| # | Title (H1) | Slug | Parent | File | Ảnh chia sẻ |
|---|---|---|---|---|---|
| 1 | Umi no Nushi Tsuri | `umi-no-nushi-tsuri` | Guides | 1-hub.html | og-umi-hub.png |
| 2 | Umi no Nushi Tsuri Complete Walkthrough | `complete-walkthrough` | Umi no Nushi Tsuri | 2-complete-walkthrough.html | og-umi-walkthrough.png |
| 3 | Umi no Nushi Tsuri Fish List | `fish-list` | Umi no Nushi Tsuri | 3-fish-list.html | og-umi-fish.png |
| 4 | Umi no Nushi Tsuri Animal Guide | `animals` | Umi no Nushi Tsuri | 4-animals.html | og-umi-animals.png |
| 5 | Umi no Nushi Tsuri Secrets & Hidden Mechanics | `secrets` | Umi no Nushi Tsuri | 5-secrets.html | og-umi-secrets.png |

## Bước 3 – Rank Math
**Umi no Nushi Tsuri**
- SEO Title: `Umi no Nushi Tsuri English Patch & Guides`
- Description: `Play Umi no Nushi Tsuri (SNES) in English. Get the fan translation patch, a full walkthrough, the complete fish list, an animal guide and secrets.`
- Focus Keyword: `umi no nushi tsuri`

**Umi no Nushi Tsuri Complete Walkthrough**
- SEO Title: `Umi no Nushi Tsuri Walkthrough (SNES) – Complete Guide`
- Description: `Umi no Nushi Tsuri walkthrough for the English patch: seven areas, four Lords, maps of every fishing spot, chests, tournaments and the octopus puzzle.`
- Focus Keyword: `umi no nushi tsuri walkthrough`

**Umi no Nushi Tsuri Fish List**
- SEO Title: `Umi no Nushi Tsuri Fish List – All 109 Species`
- Description: `All 109 fish in Umi no Nushi Tsuri with size, time of day, areas, number of spots and every bait that works, read from the game data.`
- Focus Keyword: `umi no nushi tsuri fish list`

**Umi no Nushi Tsuri Animal Guide**
- SEO Title: `Umi no Nushi Tsuri Animal Guide – Weak Points`
- Description: `Weak points of all 35 animals in Umi no Nushi Tsuri, drawn on the battle screen, with HP, experience, taming food and escape odds.`
- Focus Keyword: `umi no nushi tsuri animals`

**Umi no Nushi Tsuri Secrets & Hidden Mechanics**
- SEO Title: `Umi no Nushi Tsuri Secrets & Hidden Mechanics`
- Description: `The secret name, the hidden tension meter, tackle bonuses, growing fish, boat ranks and unused items in Umi no Nushi Tsuri.`
- Focus Keyword: `umi no nushi tsuri secrets`

## Bước 4 – Thẻ trên trang Guides
Dán `hub-card.html` vào danh sách thẻ, giữ nguyên các thẻ cũ. Thẻ dùng ảnh `umi-pixel-cover-512x512.webp`, cắt từ thumbnail bạn gửi. Muốn dùng ảnh CDN khác thì đổi `data-img`.

## Sau khi đăng
- Tick một con cá ở Fish List, mở Walkthrough xem đã tick theo chưa.
- Gõ "Black Sea Bream" vào ô tìm kiếm, bấm Enter.
- Nút "English patch" trỏ tới `/umi-no-nushi-tsuri-english-patch/`; bài patch phải đúng slug này.
