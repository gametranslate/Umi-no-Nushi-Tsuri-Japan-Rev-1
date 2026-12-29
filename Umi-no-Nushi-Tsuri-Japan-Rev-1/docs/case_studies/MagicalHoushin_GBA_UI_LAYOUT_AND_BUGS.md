# Handoff Tổng Hợp: Thiết Kế Layout UI & Toàn Bộ Lỗi Phát Sinh — *Magical Houshin* (GBA)

> **Phạm vi:** Tổng hợp trọn bộ **33 vòng Human QA (`BUG-001` → `BUG-118` + QA33)**, quy chuẩn thiết kế giao diện (Design System), chi tiết layout từng màn hình (Title, Intro, Save Select, Name Creation, Dialogue, Pause/Items/Skills/Order/Status/Recipes/Shop, Battle, Paopei Box & Timing Bar), và **11 nhóm lỗi kỹ thuật cốt lõi khi thiết kế lại layout mới** làm tài liệu bàn giao + cẩm nang phòng lỗi cho các dự án dịch game GBA/retro sau này.
>
> **Bản build cuối đã xác minh:** `build/Magical Houshin (English).gba` (`CRC32=DC234547`, `8,388,608` B) · Patch `build/Magical_Houshin_EN.bps` · `readback` 8,452/8,452 (0 lệch) · `graphics-check` 10/10 (0 lỗi).
> **Mã nguồn chính:** `adapter/vwf_patch.py`, `adapter/graphics_patch.py`, `bugs.tsv`, `DECISIONS.md`.
> **Tài liệu chuyên sâu đi kèm:** Xem thêm `docs/VWF_MENU_LAG_OVERLAP_FIX_HANDOFF.md` (kiến trúc 6 lớp + pseudocode chi tiết diệt lag 200×, delay, tile overlap và flip 1 frame khi chuyển option menu).

---

## 1. Bức Tranh Tổng Thể (118 Bug Qua 33 Vòng QA)

Quá trình nâng cấp UI của *Magical Houshin* đi qua 4 giai đoạn lớn:
1. **Giai đoạn 1 (R1–R5, `BUG-001`..`BUG-025`):** Dựng nền tảng VWF FE5, sửa boot crash ARMv4T, dịch Title/GC Link/Name Entry, tối màu nền Save Select, thử nghiệm font 8×8 FE5 cho menu và dọn tràn chữ.
2. **Giai đoạn 2 (R6–R15, `BUG-026`..`BUG-067`):** Chuyển toàn diện sang **UI Mockup chuẩn** — đồng bộ viền bo tròn `ARC0[7]` cho mọi menu, gộp tên người nói vào hộp thoại, chuyển toàn bộ Pause/Items/Skills/Order/Status/Recipes/GC Link sang **100% font FE5 16px nguyên bản**, giải quyết xung đột VRAM Double-Buffer và tối ưu tốc độ VWF **nhanh gấp 200 lần** (hết lag menu).
3. **Giai đoạn 3 (R16–R26, `BUG-068`..`BUG-099`):** Tái thiết kế toàn bộ **Battle UI** bằng **FE5 11px pixel-compositing**, thêm **Active-Turn BLACK Party Card**, cô lập 431 slot VRAM riêng trong `CBB2`, vá lỗi **freeze Battle lượt 1 do tràn Stack Coroutine**, căn giữa Combat Log bóng đen thuần, dọn Battle Status/Flee/No Paopei và Shop Gold VWF.
4. **Giai đoạn 4 (R27–R33, `BUG-100`..`BUG-118` + R33):** Đại tu toàn bộ **Paopei Box** (Read Tome, Craft Materials 12px không cắt nét, giữ vị trí con trỏ, Hear a Kotodama full-screen 30×20) và xây mới **Visual Arcade Timing Bar 60 FPS** đồng bộ 0 lệch pixel-to-frame cho đủ 75 công thức + tách thông báo sai công thức vs sai nhịp.

---

## 2. Phong Cách Thiết Kế Layout & Hệ Thống UI (Design System)

### 2.1. Triết lý thẩm mỹ chung ("OCD 30×20 Grid · Unified Rounded Box · 100% Real FE5")
- **Khung cửa sổ thống nhất toàn game:** Toàn bộ 18 tile viền 3D xám-xanh cũ trong `ARC1[0xAE]` được thay bằng bộ **9-slice bo tròn trắng + viền mảnh tối + nền xanh hoàng gia `#4242F7` (`RGB555 0x7908`)** lấy trực tiếp từ khung thoại `ARC0[7]`. Mọi bảng màu chữ trên nền cửa sổ (`ARC0[3]`, `ARC0[4]`, `ARC1[0xAD]`) phải khớp đúng `0x7908` RGB-for-RGB — tuyệt đối không để 2 tông xanh khác nhau giữa ô có chữ và ô trống.
- **Lưới 30×20 tile (`240×160 px`) đối xứng tuyệt đối:**
  - Các khung liền kề phải **bằng mép (flush)** nhau cả trái/phải/trên/dưới: thanh Header (Items/Skills/Order/Status) phải có bề rộng bằng đúng hộp chính bên dưới; Battle `Win[6]` (7×8) thẳng mép trái/phải với thẻ Sora; `Win[12]` (6×5) thẳng mép phải với thẻ Paohei và thẳng đáy với `Win[9]`/`Win[6]`.
  - Mọi khung giữ lề đệm (padding) đều **4–5 px** phía trong viền trắng; không bao giờ để chữ hoặc icon chạm viền.
- **Hệ font FE5 nguyên bản (credit: Lil' Manster team) — 2 lớp thuần:**
  - Chỉ dùng **nét trắng + bóng đổ đen (`#101010` / `#000000`)**, bỏ hoàn toàn lớp viền xám.
  - **Không ép dẹt / co giãn font.** Thay vì thu nhỏ font, dùng 4 mức nhịp dòng (line-height) bằng kỹ thuật pixel-Y compositing từ chính bitmap 8×16 gốc của FE5:
    | Chế độ (`is_16px`) | Nhịp dòng | Vùng dùng | Ghi chú kỹ thuật |
    |---|---|---|---|
    | `1` (Chuẩn 16px) | `16 px` | Dialogue, Pause, Items, Skills, Order, Status, Recipes, GC Link, Paopei Box Main/Tome/Yes-No | 2 tile dọc/dòng, thoáng nhất |
    | `3` & `4` (Nén an toàn 12px) | `12 px` | Craft Materials (`Win[21]`), Selected Slots (`Win[22]`), Hear a Kotodama (`Win[26]`) | `y_off ∈ {0, 4}` → `y_off + 12 ≤ 16` → **0 px bị cắt nét dưới** |
    | `2` (Nén Battle 11px) | `11 px` | Toàn bộ cửa sổ Battle (`Win[0..14]`) | Blit dòng `3..14` của FE5 gốc, đủ chứa 4 dòng lệnh + 3 dòng card không che quái |
    | `0` (FE5 8×8 gọn) | `8 px` | Thanh số trang đáy (`1/67`, `149/151`), header tên vũ khí hàng 7 (`Win[14]`) | Không chạm viền trên/dưới, chữ số rộng đều `7 px` |
- **Quy chuẩn căn chỉnh & khoảng hở (Spacing Rules):**
  - Khoảng hở mũi tên con trỏ → ký tự đầu tiên: **3–4 px** (hoặc lùi 3 dấu cách = 12 px khi mũi tên đứng ở `x=8`).
  - Khoảng hở icon `16×16` → tên vật phẩm/kỹ năng: **+8 px** (`in_x + 3` thay vì `in_x + 2`).
  - Cột số (`HP`, `MP`, `ATK/DEF/SPD/MPR`, số lượng item, Gold): luôn dùng chữ số **cùng độ rộng (`7 px`)** và ép khoảng trắng đệm trong cột số đúng `7 px` để số 2 chữ số (` 78`) và 3 chữ số (`185`) thẳng mép phải **0.0 px**.
  - **LogoSafe:** Giữ nguyên 100% logo gốc (`マジカル封神`, logo Koei, tranh nền title); chỉ dịch các nút/nhãn UI (`CONTINUE / NEW GAME / LINK MODE`, nhãn GC Link) khi đã xác nhận không phải logo nghệ thuật và giữ nguyên nền gốc.

---

## 3. Chi Tiết Layout Chuẩn Từng Màn Hình

### 3.1. Title Screen & Intro Narration
- **Title Screen (`ARC1[0x03]`):**
  - Giữ nguyên 100% logo Nhật và nền mây trời.
  - Dịch 3 nút menu thành `CONTINUE` / `NEW GAME` / `LINK MODE` theo đúng style gradient 12 px + viền trắng của `PRESS START`; mở rộng OAM `LINK MODE` từ `64×16` → `72×16`.
  - Nâng vị trí Y nút menu (`0x080438A2`) từ `84` → `74` để tạo khoảng thở 12 px phía trên dòng `https://gametranslate.us` (đặt căn giữa ngay trên `©2002 KOEI Co.,Ltd. Made in Japan` ở Frame 6 Pal 1).
  - Sửa Frame 9 (khung nhấp nháy tắt của `PRESS START`) trỏ sang tile trong suốt `0xDF` để hết bóng rác chữ `DE`.
- **Intro Narration (`0x080449F4` / `0x08044A10`):**
  - Ghi lại bề rộng advance FE5 thật vào EWRAM `0x0203FE00`, tự động căn giữa từng dòng trên màn hình 240 px (thay cho bước cứng 8 px kiểu `H E L L O`), và nâng `base_y` lên 8 px khỏi sát đáy màn hình.

### 3.2. Save Select & Name Creation (Tạo Tên Nhân Vật)
- **Save Select (`0x08043CAE`, `0x08043D26`, `ARC1[0xB1]`):**
  - Làm tối bảng màu nền màu nước `ARC1[0xB1]` xuống ~54% độ sáng (`0x60BD48`) để chữ trắng FE5 (đặc biệt nét mảnh 1 px của `c, t, o, d, w`) nổi bật rõ ràng, không bị nền pastel nuốt chữ.
  - Tiêu đề `"Select a mode:"` (`SYS_072F5C` rút gọn `≤ 14` ký tự vừa buffer stack 16 B!) dùng VWF FE5 tự căn giữa 240 px.
  - Đặt `BG3 HOFS = -10` (`+10 px` phải) và `VOFS = -2` (`0x01FE`, thay vì `-9`) để cả slot save thật 2 dòng (`Sora Village of Memories` / `LV15 Time 83:20`) lẫn slot `New Game` đều nằm gọn giữa khung chọn.
- **Name Creation (`ARC1[0xB2..B4]`, `0x0800BC3C`, `0x0800C468`, `0x0800CB50`):**
  - Thay toàn bộ bảng Hiragana/Katakana bằng 2 trang bàn phím tiếng Anh vẽ bằng font FE5:
    - **Page 0:** `A–Z`, `0–9`, ký hiệu; nhãn `Your Name?`, `ABC`/`abc`, `OK`, `Start = OK   Select = abc/ABC`.
    - **Page 1:** `a–z`, `0–9`, ký hiệu.
    - Cập nhật bảng tra 120 byte tại `0x0800BC3C` và tên mặc định `Sora` tại `0x0800B4E4` / `0x0800C3D8`.
  - Gắn **Palette Bank 14 (`0xE000`)** cho tiêu đề `Your Name?` (thiếu bank này khiến chữ mờ nhạt).
  - Đổi sprite tên đang gõ (`0x0800C468`) từ `anim=0x22` (bước cứng 16 px kiểu `S   o   r   a`) sang từng sprite riêng `anim=4+i` chạy theo advance FE5 thật; hạ Y từ `10` → `16` khớp **0.0 px** baseline với `Your Name?`.
  - Thu gọn **con trỏ gạch chân hồng** trong `ARC1[0xB4]` (Tiles `10, 11, 42, 43`) từ **16×3** (khổ Nhật) xuống **6×3** (khổ FE5), đặt tâm chuẩn dưới từng ký tự qua `spr_x = cur_x - 11 + (adv >> 1)`, `y = 7` (tức screen `y = 22`), đồng thời **NOP bỏ** 2 lệnh cũ ghi đè bước 16 px tại `0x0800C58E` & `0x0800C5E4`.

### 3.3. Dialogue Box (Hộp Thoại Thế Giới)
- **Gộp tên người nói vào hộp thoại (`0x08019D94`, `0x0801A0EC`, `0x08006850`):**
  - Bỏ hoàn toàn khung tên nổi (floating banner) phía trên hộp thoại.
  - Hook `SetDialogueStr` tự động ghép `[col:10]Speaker:[col:8] <nội dung>` (vàng cho tên, trắng cho lời thoại — đúng palette chữ `ARC0[4]` trên nền `0x7908`!) vào buffer EWRAM `0x0203F900`, đồng thời **word-wrap động theo bề rộng 218 px FE5** và tự chèn ngắt trang `0x0B` mỗi 3 dòng.

### 3.4. Hệ Thống Menu: Pause, Items, Skills, Order, Status, Recipes & Shop
- **Pause Main:** Lưới đối xứng **`8 + 11 + 11 = 30` tile** (`Win[0]=8×4`, `Win[1]=8×16`, `Win[11]=22×4`, 4 thẻ nhân vật `Win[3..6]=11×8`, lòng trong `72 px` chứa thoải mái `HP 145/145` & `MP 042/042`).
- **Items:**
  - Header `Win[10]` (`15×4`) flush bề rộng `Win[30]`; số lượng đẩy tab sang `[x:11]` (cách tên dài nhất ≥15 px); thanh số trang `L◀ 149/151 ▶R` ở hàng đáy 12 dùng 8 px FE5 + căn giữa sub-tile `+4 px`, `L/R` đặt cùng toạ độ ở **cả 2 frame blink** (`0x3A` & `0x3B`, `dy=0/1`).
  - **Chọn nhân vật (`0x0803C7BC`):** Chỉ hiện **1 sprite duy nhất** của nhân vật đang chọn ở `(102, 40)` với animation **chính diện đứng thẳng (`0x0D`)** (sau khi sửa đúng offset trạng thái KO từ `0x0A42` → `0x0A5E`), kẹp giữa 2 mũi tên `◀ ▶` động mới tạo (`ARC0[1] Anim 0x3D` tại `(102, 20)`). Mọi sprite nhân vật đều **tự ẩn** khi mở các khung bên phải (`Win[9]`, `Win[13]`, `Win[16]`, `Win[18]`).
  - **Equip / Unequip:** Tách không chồng lấp `Win[16]` (`15×6`, 2 dòng chỉ số) + `Win[9]` (`15×8 @ (15,6)`, chứa đủ **3 slot Paopei trang bị** của game gốc).
  - **Paopei Preview & Skills:** Cửa sổ xem trước Paopei riêng `Win[13]` cao **`15×14 @ (15,0)`** (chứa tối đa 6 skill 16 px không tràn); hộp dưới `Win[17]` (`30×6`) dùng **lưới 2×2** cho tối đa 4 skill và dồn đủ **6 chỉ số (`HP/MP/ATK/DEF/SPD/MPR`)** lên đúng 1 hàng `y+2` bằng cách truyền trực tiếp `tile_x` (`in_x+18`, `in_x+23`) trong code.
  - **Use / Equip / Toss:** `Win[18]` (`15×10 @ (15,4)`) với bước con trỏ 16 px; các thông báo lỗi `"Can't use / Can't equip / Can't toss"` in trực tiếp trong `Win[18]` (cùng kích thước → không bao giờ bị cắt đôi box khi đóng), còn Toss Yes gọi `CloseWin(0x12)` trước khi mở `"Tossed..."`.
- **Skills:** Header `Win[12]` (`12×4`) flush `Win[19]`; 4 sprite cách đều dọc **36 px** (`y=48, 84, 120, 156`, mũi tên `10, 46, 82, 118`); khi mở danh sách skill thì ẩn sprite; khi chọn mục tiêu hồi máu (`Use on whom?`) đẩy 4 sprite sang mép phải trống `x=220` (`arrow x=216`); cột preview bên phải `Win[23]` tự hiển thị 8 skill + `... (More)` nếu nhân vật có `≥10` skill; hộp thông báo góc dưới trái `Win[20]` (lòng 80 px) bẻ gọn 3 dòng (`Can't use / [str:5] / here.`).
- **Order:** Header `Win[10]` (`15×4`) flush thẻ `2×2`; 4 sprite ở `x=92+(i&1)*120, y=78+(i>>1)*64`, mũi tên `▼` ngay trên đầu (`y=40+(i>>1)*64`), huy hiệu số vàng `①②③④` ngay dưới chân (`y=84+(i>>1)*64`).
- **Status:** Header `Win[14]` (`16×4`) flush `Win[15]`; nâng sprite lên `y=0x22` (mũi tên `y=2`); thẻ phải `Win[23]` hiển thị đủ 3 Paopei trang bị + Skills.
- **Recipes (trong Pause):** Cột phải `Win[29]` dùng 100% 16 px FE5 cho cả Trang 1 và Trang 2, tự word-wrap `ITEM_DESC ≤ 118 px` vào EWRAM `0x0203FC00`; thanh đáy `L◀ 1/67 ▶R` ở hàng 18 căn giữa `+2 px` thẳng baseline 0.0 px.
- **Shop Gold:** Hook `0x0803AB64` đo bề rộng FE5 thật và căn phải mượt sát `x=228` (bỏ kiểu giãn 11 px cố định `G o l d :   9 9 6 8 7`).

### 3.5. Battle UI (Chiến Đấu)
- **Bố cục lưới 100% FE5 11px (`ARC1[0xAD]` mở rộng lên 82 hàng):**
  - **4 Party Cards (`Win[1..4]`):** `7×6` (đặt từ `x=1..28`); HP/MP dùng `[x:2]` + khoảng trắng `7 px` căn phải thẳng cột.
  - **Active-Turn BLACK Party Card:** Mở rộng palette `ARC1[0xAD] ct=2` từ 32 B → 160 B thêm 4 Bank `12..15` (nền đen `0x0000` + viền trắng + chữ trắng/vàng/đỏ). Hook ngay trong **coroutine vẽ 60fps `0x08024DF4`** cộng `+0x4000` cho thẻ nhân vật đang chọn lệnh (và chép nóng 128 B palette đen vào PRAM để hoạt động ngay cả khi load savestate cũ).
  - **Command Box (`Win[6]`):** Bỏ dòng tiêu đề thừa `"Command?"` và tên nhân vật; thu gọn thành **`7×8 @ (1, 12)`** flush mép trái/phải với thẻ Sora, 4 dòng lệnh căn giữa dọc (`py=106, 117, 128, 139`, đệm 5 px trên/dưới), luôn gọi `OpenWin(6)` trước mỗi lần in để diệt sạch bóng ma khi bấm B hủy.
  - **Enemy List (`Win[5]`):** `15×8 @ (8, 12)` flush trên/dưới với `Win[6]`, đếm số lượng `[x:11]`, con trỏ chọn mục tiêu ở `base_x=9, base_y=13` (`y=106`), tự gọi `CloseWin(5)` khi thoát `MainCmd` / bấm `Flee`.
  - **Skills / Items (`Win[7/8]` `21×8 @ (8,7)`) & Paopei (`Win[14]` `21×9 @ (8,6)`):** `Win[14]` có hàng 7 riêng in tên vũ khí Paopei bằng 8 px FE5 + tự xóa nền xanh hàng 7 trước khi in (hết lỗi vỡ viền trên & bóng chữ `"rd"`).
  - **Skill/Item Desc (`Win[9]` `15×5 @ (8,15)`) & Cost (`Win[12]` `6×5 @ (23,15)`):** Toàn bộ 167 `SKILL_DESC` wrap `≤ 88 px`, tối đa 2 dòng; icon đặt `x=0xA2` (cách chữ ≥2 px, cách viền phải 4 px); `Win[12]` flush phải với thẻ Paohei và flush đáy với `Win[9]`/`Win[6]`, tự gọi `ClearWin(12)` mỗi lần chuyển kỹ năng để hết số đè.
  - **Battle Status:** `Win[6]` (7×8) + `Win[10]` Stats (9×8 @ `(8,12)`, `[x:4]` căn phải) + `Win[11]` Equip (12×8 @ `(17,12)` đủ chứa `"Fire Dragon Dart"`), tự `ClearWin(10)` & `ClearWin(11)` khi đổi nhân vật.
  - **Popup `"No Paopei / equipped!"` (`Win[0]` `7×6 @ (1,6)`):** Nằm gọn giữa thẻ Sora và `Win[6]`, đóng `Win[14]`/`Win[9]` trước VBlank nên không che quái.
  - **Combat Log (`Win[13]` `28×6 @ (1,14)`):** Flush trái/phải với 4 thẻ nhân vật; VWF FE5 tỷ lệ thật qua `fe5_cell_asm`; căn giữa ngang `start_x = ((240 - total_w) >> 1) + 8` và căn giữa dọc `y = 0x90` (`13.0 px` trên / `13.1 px` dưới); đổi màu bóng đổ OBJ Pal 8 idx 3 từ xám (`0x294A`) → **đen thuần (`0x0000`)**.

### 3.6. Paopei Box & Visual Arcade Timing Bar
- **Main Menu (`Win[0]`):** Lùi 3 dấu cách cho 3 dòng chọn; nâng mũi tên lên `(13+sel*2)*8 + 3` (`107/123/139`) thẳng tâm chữ 16 px.
- **Read Paopei Tome (`Win[23]=13×20 @ (0,0)` + `Win[24]=17×20 @ (13,0)`):** 100% 16 px FE5 (7 mục/trang), `VBlank(1)` khi mở cửa sổ để diệt chớp rác 1 frame; hộp `Craft this Paopei? / Yes No` cũng dùng 16 px FE5 căn đúng khoảng cách 4 px sau cả 2 mũi tên.
- **Craft a Paopei (`Win[21]=16×10 @ (0,10)` + `Win[22]=14×10 @ (16,10)`):**
  - Chạy **12 px FE5 (`is_16px=3`)**: 4 nguyên liệu/trang, 0 px cắt nét dưới; `"None"` khung trái đổi sang trắng (hết vệt trắng dưới chữ đỏ); khung phải 4 slot căn **giữa dọc (`py=96,108,120,132`)** và **thẳng cột trái tại `x=144`** cho cả `"None"` lẫn nguyên liệu đã chọn.
  - **Giữ vị trí con trỏ (`BUG-113`):** Hook `0x0801FC5C` & `0x0801FD08` đọc `(cur, top)` hiện tại từ `0x03006024` và đóng gói `(cur<<23)|(top<<14)|(count<<5)|4` truyền vào `MenuInit(1)` để không bị nhảy ngược về `"None"`.
- **Hear a Kotodama (`Win[26]=30×20 @ (0,0)`):** Mở rộng toàn màn hình, 12 px FE5 (`is_16px=4`), 12 mục/trang (đúng 2 trang sạch cho đủ 24 Kotodama), con trỏ `9 + sel*12`.
- **Visual Arcade Timing Bar (`0x08020700`, `0x05EA84`, `0x080209D6`):**
  - Thanh 192 px (24 tile) chạy 60 FPS mượt từng pixel trên hàng 11 BG3 (chữ màu CYAN → VÀNG KIM trong vùng đích → ĐỎ khi quá trớn) + mũi tên `▼` vàng hàng 10; bỏ banner `PRESS A!` gây quá dễ.
  - **Đồng bộ 100% pixel-to-frame:** Cả 75 công thức được chuẩn hóa vào đúng **vùng đích 2 tile (16 px)** với 3 cấp độ khó: `14f (0.23s)` đầu game / `12f (0.20s)` giữa game / `10f (0.17s)` cuối game (`total_f = 12 * win_len = 168/144/120f` → **0/75 lệch ở mọi frame**), cộng bù độ trễ hiển thị 1 frame (`elapsed - 1` khi bấm A).
  - Luôn hiện thanh bar ở **cả Craft a Paopei lẫn Read Paopei Tome** (dùng mốc giả 2.0s khi `recipe_id == 0`), và tách hẳn 2 thông báo thất bại: **sai công thức** (`" No recipe matches these materials..."`) vs **đúng công thức nhưng bấm lệch nhịp** (`"The Kotodama didn't take..."` + `"Seems a bit too early/late..."`).

---

## 4. Tổng Hợp 11 Nhóm Lỗi Kinh Điển Khi Tạo Layout Mới (Kinh Nghiệm Xương Máu)

| # | Nhóm lỗi | Bug tiêu biểu | Nguyên nhân gốc rễ | Quy tắc khắc phục & phòng tránh |
|---|---|---|---|---|
| **1** | **Lệnh CPU Thumb-2 trên GBA ARMv4T** | `BUG-001` | Assembler sinh lệnh ARMv6T2 `NOP` (`0xBF00`) hoặc `adds.w`/`subs.w` 32-bit → GBA không hiểu, treo đen màn hình. | Luôn dùng `mov r8, r8` (`0x46C0`) làm NOP; viết **validator tự động kiểm tra mọi opcode** sau khi assemble (cấm `0xBF00` và lệnh 32-bit). |
| **2** | **Tràn Stack Coroutine gây Freeze** | `BUG-085` | Coroutine trên GBA có stack cực nhỏ (chỉ vài chục byte). Hàm VWF + blitter ăn `136 B` vượt ranh giới `0x02000400`, ghi đè PC đã lưu của coroutine kế cận → treo cứng sau lượt 1 Battle. | **Pivot `SP` sang vùng stack EWRAM riêng** (vd `0x0203FFFC`) ngay đầu hàm hook nặng, lưu `SP` gốc vào biến cố định rồi phục hồi khi thoát → giảm tải stack coroutine từ 136 B xuống còn **12 B**. |
| **3** | **Đọc nhầm Charblock / Ghi đè VRAM BG & Font tĩnh** | `BUG-013`, `BUG-018`, `BUG-059`, `BUG-072`, `BUG-079`, `BUG-082` | 1) Hardcode đọc `BG3CNT` thay vì so khớp screenblock `SBB` với shadow `BG0..3CNT` → ghi đè ảnh nền.<br>2) Cấp phát tile VWF đè lên font tĩnh `0..127` (đặc biệt ô space `ClearRect`!) hoặc tràn sang `CBB3` nơi `BG1` chứa vách đá Battle.<br>3) Chế độ trong suốt chỉ xóa plane 0 (`0xCCCC`) để sót rác plane 1. | Luôn map **toàn bộ bản đồ VRAM của từng cảnh** (mở VRAM viewer của mGBA kiểm từng `CBB0..3`, `SBB` và tile border trước khi cấp phát pool!). Cô lập tuyệt đối tile pool VWF (vd Pause `128..383` trong `CBB2`; Battle 431 slot tách né `tid=0`, `192..255` border và tuyệt đối không chạm `CBB3`). |
| **4** | **Race Condition Double-Buffer & Lag VWF 200×** | `BUG-063`, `BUG-067`, `BUG-109` | 1) Quét tile đang dùng chỉ trên EWRAM shadow làm ghi đè tile vẫn đang hiện trên Live VRAM trước VBlank → chớp chữ rác (`zz.mp4`).<br>2) Quét lại toàn bộ 1024 ô shadow+VRAM cho từng ký tự làm tốn ~5.6M chu kỳ (~0.7s lag mỗi lần bấm D-pad).<br>3) Mở cửa sổ mới không đợi VBlank làm chớp rác 1 frame. | 1) Quét **CẢ EWRAM shadow LẪN Live VRAM** vào bitmask `in_use[64]`, và **cache bitmask này trong RAM** (chỉ quét lại khi đổi cảnh/mode/SBB hoặc hết slot ~300 tile/lần) + bỏ `push/pop` khỏi inner loop → **nhanh gấp 200 lần (60fps tức thì)**.<br>2) Chèn `VBlank(1)` + `cache_valid=0` khi chuyển sang cửa sổ phủ kín màn hình. |
| **5** | **Nén Line-Height gây Cắt Nét Dưới & Chồng Màu Tile** | `BUG-112`, `BUG-077`, `BUG-080`, `BUG-093` | 1) Nhịp 13 px tạo ra `y_off ∈ {5, 6, 7}` → `y_off + 12 = 17..19 > 16` (2 tile dọc) làm cắt mất 1–3 px chân chữ.<br>2) Trên GBA 4bpp, **1 tile 8×8 chỉ có đúng 1 Palette Bank**: hai dòng chữ khác màu (`None` đỏ + `Pine Branch` trắng) dùng chung 1 hàng tile trung gian sẽ sinh vệt màu lạ dính dưới chữ! | 1) Chọn nhịp chia hết hoặc sao cho `y_off + glyph_h ≤ 16` (nhịp **12 px** chỉ có `y_off = 0` và `4` → 0 cắt nét!).<br>2) Không bao giờ để 2 dòng chữ khác Palette Bank chạm chung 1 tile dọc khi dùng pixel-Y compositing (đồng bộ màu hoặc cách ranh giới tile). |
| **6** | **Bóng Ma Chữ Cũ & Cửa Sổ Thò Đầu Khi Đổi Kích Thước Box** | `BUG-038`, `BUG-056`, `BUG-058`, `BUG-062`, `BUG-077`, `BUG-083`, `BUG-095`, `BUG-096` | Game gốc giả định box sau che kín box trước (vd `Win[13]` che `Win[5]` ở `y=14`; `Win[9]` khớp `Win[18]`). Khi nới/dịch 1 box lớn hơn, các lệnh đóng/mở cũ không xóa hết → lộ nửa viền thò đầu hoặc số cũ đè số mới (`MP 00` đè `08`). | Khi đổi tọa độ/kích thước bất kỳ `Win[k]` nào, phải **truy vết toàn bộ cặp Open/Close** của cả các cửa sổ đè lên nó (thêm `ClearWin`/`CloseWin`/`OpenWin` đồng bộ). Khi đặt hook trampoline, **kiểm mọi lệnh branch nhắm vào giữa vùng ghi đè** (`BUG-058` đè mất đích nhánh `b #0x0803D6FC` gây tự thoát ở frame 1; `BUG-091` lệch 2 byte làm hỏng `base_tile` ring-buffer). |
| **7** | **Coroutine 60fps Ghi Đè Hiệu Ứng Đổi Màu 1 Lần** | `BUG-081` | Đổi màu thẻ nhân vật lúc vào lượt nhưng game có coroutine nền (`0x08024CC0`) vẽ lại cả 4 thẻ màu xanh ở 60fps → hiệu ứng bị xóa sạch ngay frame kế. | Khi cần đổi diện mạo phần tử UI động, đặt breakpoint ghi vào screenblock để kiểm xem có coroutine 60fps nào đang vẽ lại không; nếu có, **hook thẳng vào cuối coroutine đó** dùng biến trạng thái (`BTL_ACTIVE_CARD`) + chép nóng PRAM để hỗ trợ cả savestate cũ. |
| **8** | **Lệch Bước Con Trỏ (Stride), OAM Blink & Sprite Đè Chữ** | `BUG-029`, `BUG-033`..`041`, `BUG-045`..`054`, `BUG-064`..`065`, `BUG-089`, `BUG-098`, `BUG-100`, `BUG-103`..`104`, `BUG-113` | 1) Đổi chữ từ 8 px sang 16/12/11 px nhưng sót 1 vị trí tính tọa độ con trỏ → bấm `Equip` lại ra `Toss`!<br>2) Chỉ sửa 1 frame trong hoạt ảnh nhấp nháy (`0x3B` mà quên `0x3A`) → nút `L/R` nhảy qua lại.<br>3) Quên ẩn sprite khi mở submenu bên phải; gọi lại `MenuInit` khiến con trỏ tụt về dòng 0 (`None`). | Lập bảng đối chiếu đủ 4 thứ cho mỗi danh sách: **(1) chiều cao dòng chữ, (2) bước Y con trỏ ở MỌI trạng thái (idle/confirm/target), (3) số mục/trang (`MenuCurInit`), (4) tọa độ OAM trên TẤT CẢ các frame blink + danh sách sprite cần ẩn/hiện**. |
| **9** | **Giới Hạn Token & Terminator Nội Bộ Của Engine** | `BUG-001`, `BUG-057`, `BUG-073`, `BUG-090`, `BUG-108` | 1) `[x:n]` chỉ mã hóa 4 bit (`0..15`): ghi `[x:18]`/`[x:23]` bị tràn bit về `2`/`7` in đè lên cột đầu.<br>2) Terminator thật là `0x01` chứ không phải `0x00` → vòng lặp wrap chạy tràn EWRAM gây crash.<br>3) Gõ nhầm 1 byte offset struct (`+15` vs `+5`, `0x0A42` vs `0x0A5E`).<br>4) Chuỗi nối 1 dòng bỏ qua `[n]` làm dính chữ. | Khai báo **hằng số tập trung** cho mọi offset RAM (`MENU_VWF_RAM+5`, `KO_OFFSET=0x0A5E`) và mọi mã điều khiển (`TERM=0x01`); với tab `> 15` thì truyền `tile_x` trực tiếp qua thanh ghi `r1` thay vì token 4-bit. |
| **10** | **Tương Phản Palette, Nền Hai Tông & Bóng Xám** | `BUG-015`, `BUG-017`, `BUG-030`, `BUG-031`, `BUG-090` | 1) Nền pastel quá sáng làm nét trắng 1 px của FE5 trông như bị đứt nét.<br>2) Dùng nhầm Bank màu map (`[col:4]/[col:2]`) thay vì Bank màu text (`[col:10]/[col:8]`).<br>3) Màu bóng đổ mặc định của OBJ là xám `0x294A` thay vì đen `0x0000`. | Luôn kiểm tra RGB555 của **cả 3 thành phần** (màu nền cửa sổ, màu nét chữ, màu bóng đổ) trên từng màn hình riêng; đặt bóng đổ `0x0000`/`0x0842` và ép mọi màu nền text trùng khít màu nền 9-slice (`0x7908`). |
| **11** | **Lệch Hình Ảnh ↔ Logic Hitbox & Lỗi Quy Trình Dữ Liệu** | `BUG-061`, `BUG-110`, `BUG-111`, `BUG-115`, `BUG-117`, `BUG-118`, `QA33` | 1) Làm tròn biên vùng đích theo ô tile 8 px làm 82% phần màu vàng là vùng fail giả + hình ảnh trễ 1 frame so với lúc đọc nút bấm → người chơi bấm chuẩn mắt vẫn thua.<br>2) Giả định sai số slot gốc (2 vs 3) mà chưa kiểm ROM sạch.<br>3) Quên `quoting=csv.QUOTE_NONE` khi đọc TSV có dấu ngoặc kép (`"Woof! Woof!"`). | 1) Ràng buộc toán học **bội số chính xác** giữa độ rộng pixel tile đích và số frame (`total_f = 12 * win_len`), chạy script kiểm chứng **0 lệch trên 100% công thức × từng frame**, cộng bù `elapsed - 1` cho độ trễ hiển thị.<br>2) Luôn đối chiếu ROM Nhật sạch trước khi cắt bớt slot/tính năng.<br>3) Tách rõ thông báo lỗi theo từng nguyên nhân cho người chơi. |

---

## 5. Checklist 10 Điểm Trước Khi Đóng Build Sau Mỗi Lần Đổi Layout

1. **VRAM Map Check:** Xác nhận vùng tile pool VWF không chạm tile `0` (trống), font tĩnh `ClearRect`, tile viền cửa sổ, hay charblock của `BG0/BG1/BG2` đang hiển thị.
2. **Double-Buffer & VBlank:** Quét cả EWRAM shadow + Live VRAM (có cache bitmask) và kiểm tra không có khung hình rác 1 frame khi mở/đóng menu.
3. **ARMv4T + Coroutine Stack:** Chạy validator cấm opcode Thumb-2 (`0xBF00`, 32-bit); mọi hook VWF/blitter phức tạp phải chạy trên stack EWRAM riêng.
4. **Pixel Math (`y_off` & Padding):** Đảm bảo `y_off + glyph_h ≤ 16` (không cắt nét dưới), không dùng chung tile giữa 2 dòng khác màu palette, padding đều ≥4 px khỏi viền trắng.
5. **Flush Grid & Box Lifecycle:** Các hộp liền kề bằng mép nhau; kiểm tra hủy (`B`), đóng popup lỗi, và chuyển đổi giữa mọi cặp cửa sổ chồng nhau không để sót nửa viền hay bóng chữ cũ.
6. **Cursor, OAM Blink & Sprite Hiding:** Kiểm đủ mọi frame blink (`A/B`), khớp 100% bước Y con trỏ với bước dòng chữ, ẩn sạch sprite khi popup đè lên, và giữ vị trí con trỏ khi chọn nhiều món liên tiếp.
7. **Palette Consistency:** Nền ô chữ trùng RGB555 với nền cửa sổ (`0x7908`), bóng đổ màu tối (`0x0000`/`0x0842`), độ tương phản đạt chuẩn trên nền tranh/save/intro.
8. **Worst-Case Strings:** Test trực tiếp bằng chuỗi dài nhất trong `master.tsv` (tên Paopei 16 ký tự, quái 15 ký tự, địa danh 18 ký tự, số 3 chữ số `HP 145/145`, nhân vật có 10+ skill, 3 slot trang bị đầy).
9. **Interactive Timing Sync (nếu có minigame/bar):** Kiểm chứng toán học pixel-to-frame đạt 0 lệch + bù trễ 1 frame hiển thị + phân biệt rõ thông báo thất bại.
10. **Regression Verification:** Sau mỗi lần sửa layout: `adapter/cli.py build` → `lean.py readback build/readback.tsv` (0 lệch) → `lean.py graphics-check` (0 lỗi) → test bằng file save đầy đủ dữ liệu thật (3 slot: Shop, Battle đủ 4 người/3 Paopei, Paopei Box).
