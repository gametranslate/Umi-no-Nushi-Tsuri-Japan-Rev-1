# UI_LAYOUT_GUIDE — redesign layout UI, tối ưu VWF và các lỗi layout thường gặp (v2.2.8)

Mở file này ở **Phase D** (và khi sửa bug UI ở Phase G). Luật gốc vẫn là `AGENTS.md` mục 0B (font FE) và 0C (texture); file này là **cách làm** để đạt các luật đó khi phải dựng lại layout.
Rút ra từ dự án *Magical Houshin* (GBA, 118 bug / 33 vòng Human QA). Chi tiết địa chỉ, hook và số liệu thật nằm trong `docs/case_studies/` — chỉ dùng làm **ví dụ**, không chép địa chỉ sang game khác.

---

## 1. Khi nào phải redesign layout (không chỉ thay font)

Font Nhật rộng cố định (8 hoặc 16 px/ký tự, 1 tile/ký tự). Tiếng Anh với FE dài hơn, cao 16 px và rộng theo từng chữ. Gặp **bất kỳ** dấu hiệu nào sau đây thì dựng lại layout màn đó, không vá bằng cách cắt chữ / bỏ dấu cách / ép font:

- Chữ dài nhất (theo `font_tool.py measure`) vượt lòng khung.
- Khung tên nổi, nhãn, nút được vẽ theo đúng độ dài chữ Nhật.
- Số và nhãn in bằng 2 routine khác nhau (lệch baseline).
- Menu dùng bước con trỏ cố định theo dòng 8 px nhưng chữ FE cao 16 px.
- Cửa sổ chồng nhau mà game gốc giả định "cửa sổ sau che kín cửa sổ trước".

## 2. Quy trình 8 bước cho mỗi màn

1. **Chụp màn gốc** (ROM sạch) và **màn build** ở cùng thời điểm (savestate). Mọi so sánh dựa trên 2 ảnh này.
2. **Vẽ bản đồ VRAM của cảnh**: charblock/screenblock của từng BG, OBJ, vùng tile font tĩnh, tile viền cửa sổ, tile ô trống (`tid 0`), tile "space" của hàm xoá vùng. Ghi vào `adapter/notes/vram_<màn>.md`. (mGBA: *Tools → View Tiles / View Map / View Sprites / View Palette*; SNES: bsnes-plus/Mesen VRAM viewer.)
3. **Kiểm kê cửa sổ**: mọi `Win[k]`/box: toạ độ, kích thước (tile), ai mở/đóng/xoá nó, cửa sổ nào đè lên nó.
4. **Kiểm kê nguồn chữ & số** của màn (mục 4): mỗi nguồn phải chuyển sang FE.
5. **Thiết kế lại trên lưới tile** (mục 3): vẽ bảng ASCII hoặc PNG mockup 1:1 trước khi sửa code.
6. **Sửa theo nhóm**: dời khung thì dời luôn vị trí in, vùng xoá, vùng tô/highlight, con trỏ (mọi trạng thái), sprite đi kèm, mọi frame blink.
7. **Dựng thử** bằng `font_tool.py preview "<chuỗi>" --guides` ở đúng toạ độ, rồi build.
8. **Tự chơi thử** màn đó trong emulator (docs/AGENT_PLAYTEST.md), chụp ảnh, so với mockup và màn gốc. Ghi vào `audit/agent_playtest.tsv`.

## 3. Design system chuẩn (áp dụng cho mọi game, chỉnh số theo màn hình)

### 3.1 Khung và lưới
- **Một kiểu khung cho cả game**: nếu game có nhiều kiểu viền (menu vs thoại), thống nhất về một bộ 9-slice (thường lấy từ khung thoại). Màu nền ô có chữ phải **trùng RGB** màu nền khung (không để 2 tông nền giữa ô chữ và ô trống).
- **Lưới tile đối xứng** theo màn hình (GBA 30×20 tile, SNES 32×28, GB 20×18, NDS 32×24 mỗi màn). Tổng bề rộng các cột = bề rộng màn (vd `8 + 11 + 11 = 30`).
- **Flush**: các khung kề nhau bằng mép trái/phải/trên/dưới; thanh header có bề rộng đúng bằng khung chính bên dưới.
- **Padding** 4–5 px trong viền ở mọi phía. Chữ, icon, con trỏ không chạm viền.

### 3.2 Nhịp dòng (line-height) — không bao giờ ép font
Giữ glyph FE nguyên 8×16. Muốn nhiều dòng hơn thì đổi **nhịp dòng** bằng ghép pixel theo trục Y (pixel-Y compositing), không co glyph:

| Nhịp | Dùng khi | Điều kiện bắt buộc |
|---|---|---|
| 16 px | Thoại, menu thường, danh sách | 2 tile dọc/dòng, thoáng nhất — mặc định |
| 12 px | Danh sách dày (nguyên liệu, kho lớn, danh mục dài) | `y_off ∈ {0, 4}` → `y_off + 12 ≤ 16` → 0 px cắt chân chữ |
| 11 px | Battle UI chật (nhiều thẻ + lệnh) | blit hàng 3..14 của glyph gốc; kiểm g/j/p/q/y |
| 8 px | Thanh số trang, nhãn phụ 1 dòng | dùng bộ glyph FE 8×8 gọn nếu có; chữ số cùng độ rộng |

Luật toán: với nhịp `h`, mọi `y_off = (k*h) mod 8` phải thoả `y_off + chiều cao glyph thật ≤ 16`. Nhịp 13 px cho `y_off ∈ {5,6,7}` → cắt 1–3 px chân chữ: **cấm**.

### 3.3 Khoảng cách
- Mũi tên con trỏ → ký tự đầu: 3–4 px.
- Icon 16×16 → tên: ≥ 8 px.
- **Cột số**: chữ số FE cùng độ rộng (thường 7 px, gồm cả khoảng trắng đệm), căn phải tuyệt đối: ` 78` và `185` thẳng mép phải 0 px.
- Cặp nhãn + số (`ATK 50`, `HP 145/145`): cùng baseline (hàng 11 của ô 16 px). Số in bằng routine riêng là nguồn lệch số 1.

### 3.4 Màu
- Chữ FE 2 lớp: nét trắng + bóng đen (`#000000`/`#101010`). **Không** lớp xám.
- Mỗi màn kiểm 3 màu: nền khung, nét chữ, bóng chữ (`font_tool.py contrast`). Bóng OBJ mặc định của nhiều game là xám (vd `0x294A`) → đổi đen.
- Màu nhấn (tên người nói vàng, cảnh báo đỏ) lấy **đúng bank màu chữ** của khung đó, không lấy nhầm bank màu của map/BG.
- **Ngoại lệ duy nhất: title screen.** Nhãn menu title dịch theo **đúng style chữ Nhật gốc** (màu, gradient, viền, cỡ, blink) — xem mục 5.1.

## 4. Bản đồ nguồn chữ & số (lỗi "bỏ sót font gốc" hay gặp nhất)

Game Nhật thường có **nhiều nguồn glyph**, thay font chính chưa đủ. Phase A/D phải liệt kê đủ và chuyển **từng nguồn** sang FE:

| Nguồn | Hay nằm ở | Dấu hiệu sót |
|---|---|---|
| Font chính (thoại/menu) | bảng glyph lớn, VWF/ô cố định | — (thường đã thay) |
| **Chữ Latin full-width trong font Nhật** (Ａ–Ｚ, ａ–ｚ) | cùng bảng font, mã SJIS/bảng riêng | chữ Anh to, vuông, cách đều `H e l l o` |
| **Chữ số riêng** (lớn/nhỏ/HP bar/giá/damage) | routine itoa → bảng tile chữ số riêng, OBJ sprite | số gầy/béo khác FE, lệch baseline |
| Số trên OBJ (damage pop-up, timer, combo) | sprite sheet | chỉ thấy khi đánh/nhận damage |
| Bàn phím đặt tên | tilemap/graphic vẽ sẵn + bảng tra ký tự | kana còn, hoặc A–Z font gốc |
| Nhãn UI vẽ sẵn (tab, header) | texture/tile | chữ Nhật trong ảnh |
| Title menu / Press Start | sprite/OBJ hoặc BG riêng | kana/kanji ở title |
| Chuỗi hệ thống (lỗi save, link cable) | bảng chuỗi tách khỏi script | chỉ hiện khi lỗi |
| Tên tự đặt / tên mặc định | save, bảng tên mặc định | tên mặc định vẫn kana |
| Ngày giờ / thời gian chơi trên save slot | routine số riêng | số gốc ở Save/Load |

Với mỗi nguồn: tìm routine/bảng → thay glyph bằng FE (export đúng format) hoặc chuyển routine sang VWF → kiểm bằng `tools/fontscan.py` (mục 4 docs/AGENT_PLAYTEST.md) → chụp ảnh thật.

## 5. Mẫu layout theo từng loại màn

### 5.1 Title screen
- Logo, title art, nền: **giữ 100%** (LogoSafe).
- Nhãn menu (Press Start, New Game, Continue, Load, Options/Settings, Link...): dịch hết, **không để sót mục con hoặc frame blink nào**.
- **Style = style chữ Nhật gốc**: cùng bảng màu/gradient, cùng kiểu viền/bóng, cùng chiều cao chữ, cùng vị trí căn (giữa/trái), cùng hiệu ứng chọn/nhấp nháy. Nếu title gốc có sẵn chữ Latin vẽ tay (vd `PRESS START`), dùng **chính bộ chữ đó** làm mẫu cho chữ còn thiếu; nếu không, dùng hình chữ FE tô theo palette gốc. Không đổi sang trắng + đen nếu bản gốc không phải trắng + đen.
- Nhãn dài hơn bản Nhật: mở rộng OAM/sprite (vd 64×16 → 72×16) hoặc dời nhẹ cả nhóm để cân, không ép chữ.
- Frame tắt của hiệu ứng blink phải trỏ tile trong suốt thật (tránh bóng rác).
- **Dòng `https://gametranslate.us`** (chủ dự án duyệt sẵn cho mọi game):
  - Đặt **ngay trên dòng copyright**, căn giữa theo bề rộng màn (GBA 240, SNES 256, GB 160 px) theo độ rộng pixel thật của chuỗi.
  - Cách copyright 2–4 px; nếu đụng nút menu thì nâng cả nhóm nút lên, không chồng.
  - Style giống dòng copyright (cùng màu/kiểu chữ); copyright là ảnh thì dùng FE 8 px gọn trắng + bóng tối.
  - Vẽ trên **lớp riêng** (OBJ hoặc vùng tile/tilemap trống) để không đổi byte logo/title art → `graphics-check` của logo vẫn khớp. Không thể thì ghi `DECISIONS.md` + manifest.
  - Phải còn sau khi title lặp lại vòng demo/attract và khi quay về title từ game.

### 5.2 Intro / lời dẫn / màn công ty
- Ghi advance FE thật để **căn giữa từng dòng** theo bề rộng màn (không bước cứng 8 px).
- Palette riêng → kiểm bóng (chữ nhòe). Nâng `base_y` nếu dòng cuối sát mép màn.

### 5.3 Save select / Continue
- Nền màu nước/pastel sáng → giảm sáng nền (~50–60%) để nét 1 px của FE (c, t, o, w) không bị nuốt.
- Buffer tiêu đề trên stack có giới hạn byte: rút gọn chuỗi cho vừa (vd ≤ 14 ký tự), đừng tràn stack.
- Căn slot 2 dòng (tên vùng / LV + thời gian) và slot "New Game" cùng nằm giữa khung chọn.

### 5.4 Đặt tên (name entry)
- Thay bảng kana bằng bàn phím A–Z / a–z / 0–9 / ký hiệu vẽ bằng FE; cập nhật **bảng tra ký tự** khớp với lưới mới và tên mặc định.
- Tên đang gõ: mỗi ký tự một sprite đặt theo advance FE (không bước cứng 16 px); khớp baseline với tiêu đề.
- Con trỏ gạch chân thu về bề rộng chữ FE (vd 16×3 → 6×3), tâm `x = cur_x + (adv >> 1)`; xoá mọi lệnh cũ ghi đè bước 16 px.
- Kiểm palette bank của tiêu đề (thiếu bank → chữ mờ).

### 5.5 Hộp thoại
- Bỏ khung tên nổi nếu nó vẽ theo độ dài tên Nhật: gộp `Tên:` (màu nhấn) vào đầu lời thoại.
- Word-wrap động theo bề rộng pixel lòng khung; tự chèn ngắt trang mỗi N dòng của khung.

### 5.6 Menu chính & submenu (Items, Skills, Order/Formation, Status, Equip, Crafting/Recipes)
- Lưới cột đối xứng; thẻ nhân vật đủ rộng cho `HP 145/145` 3 chữ số.
- Header flush bề rộng khung chính; số lượng đẩy sang tab đủ xa tên dài nhất (≥ 15 px).
- Thanh số trang (`L◀ 1/67 ▶R`) dùng 8 px, căn giữa sub-tile; **mọi frame blink** cùng toạ độ.
- Mở khung bên phải → **ẩn** sprite nhân vật/mũi tên bên dưới; đóng → hiện lại.
- Popup lỗi ("Can't use…") in **trong** khung cùng kích thước khung đang mở, để đóng không cắt đôi khung khác.
- Danh sách nhiều mục hơn chỗ: hiển thị N mục + `... (More)`.
- Chọn nhiều món liên tiếp: **giữ vị trí con trỏ** (đọc `cur/top` hiện tại rồi truyền vào hàm init menu), không nhảy về dòng 0.

### 5.7 Shop
- Tiền (Gold) đo bề rộng FE thật, căn phải sát lề (không giãn cách cố định `G o l d`).
- Cột tên / giá / số đang có thẳng mép; câu hỏi số lượng, xác nhận, không đủ tiền, túi đầy, không bán được: mỗi câu kiểm riêng.

### 5.8 Battle
- Battle thường chật nhất: cân nhắc nhịp 11 px; 4 dòng lệnh + 3 dòng thẻ không che quái.
- Thẻ nhân vật đang tới lượt: nếu game có coroutine vẽ lại thẻ mỗi frame, hook **cuối coroutine đó** (không đổi màu 1 lần rồi bị vẽ đè).
- Khung lệnh / danh sách quái / mô tả skill / chi phí MP: flush với nhau; mỗi lần đổi mục gọi xoá khung (`ClearWin`) trước khi in để không còn số cũ.
- Log trận: căn giữa ngang theo tổng bề rộng pixel, căn giữa dọc trong khung; bóng đen thuần.
- Cửa sổ chiến đấu có pool tile riêng, **không** chạm charblock của BG nền trận.

### 5.9 Minigame / thanh thời gian (nếu có)
- Ràng buộc toán học: độ rộng vùng đích (px) và số frame phải là bội số chính xác (`total_f = k * win_px`), kiểm bằng script 0 lệch cho **mọi** công thức × mọi frame; bù trễ hiển thị 1 frame (`elapsed - 1`).
- Tách thông báo thất bại theo nguyên nhân (sai công thức vs sai nhịp).

## 6. Tối ưu VWF menu (hết lag, hết chớp rác, hết chồng tile)

Chi tiết + pseudocode đầy đủ: `docs/case_studies/MagicalHoushin_GBA_VWF_MENU_LAG_OVERLAP_FIX.md`. Tóm tắt 6 lớp:

1. **RAM trạng thái nhỏ cố định** (~96 B vùng RAM trống): pen_x, slot hiện tại, mode nhịp dòng, `cache_valid`, bitmask `in_use[]`, SP đã lưu.
2. **Bất biến double-buffer**: nếu game ghi tilemap vào bản nháp RAM rồi DMA lên VRAM ở VBlank → (a) **cấm tái dùng tile tại chỗ** khi ghi vào bản nháp; (b) khi dựng `in_use[]`, quét **cả bản nháp lẫn tilemap VRAM đang hiện**. Thiếu (b) = chớp chữ cũ 1 frame.
3. **Cache bitmask**: chỉ quét lại tilemap khi đổi cảnh/mode/screenblock hoặc khi pool hết; đánh dấu bận ngay khi cấp; nhảy cóc 8 slot khi byte = `0xFF`; xoá tile bằng ghi 32-bit. Kết quả thật: ~5.6M → ~70K chu kỳ cho một lần vẽ lại menu (80–200×), hết lag D-pad.
4. **Blitter không push/pop trong vòng lặp trong**: giữ biến ở thanh ghi cao, bỏ hàng trống, thoát sớm khi hết pixel.
5. **Pool tile cô lập**: `pool ≥ 1.6 × số tile chữ tối đa cùng lúc trên màn` (double-buffer giữ cả màn cũ lẫn mới); tránh `tid 0`, font tĩnh, tile "space" của hàm xoá, tile viền, charblock của BG khác.
6. **Chuyển màn phủ kín**: `OpenWin` → đợi 1 VBlank → `cache_valid = 0` → in chữ (hết chớp rác 1 frame). Đổi chuỗi trong khung cố định: xoá khung trước khi in. Hàm nặng chạy trong coroutine stack nhỏ: **pivot SP** sang stack RAM riêng ở đầu hàm, khôi phục khi thoát.

Áp dụng tương tự cho SNES (WRAM shadow + DMA VRAM), NDS, PS1 (VRAM upload theo frame).

## 7. 11 nhóm lỗi kinh điển khi dựng layout mới

| # | Nhóm | Nguyên nhân gốc | Phòng tránh |
|---|---|---|---|
| 1 | Lệnh CPU không hợp lệ (vd Thumb-2 trên ARMv4T GBA) | assembler sinh NOP `0xBF00`, lệnh 32-bit | NOP = `mov r8, r8`; validator quét opcode sau mỗi lần assemble |
| 2 | Tràn stack coroutine → treo | hàm VWF/blitter ăn > stack nhỏ của coroutine | pivot SP sang stack RAM riêng |
| 3 | Ghi đè VRAM BG / font tĩnh | hardcode BG, pool đè font/space/viền/charblock BG khác | bản đồ VRAM từng cảnh; pool cô lập |
| 4 | Chớp rác / lag VWF | quét chỉ bản nháp; quét lại mỗi ký tự | quét cả 2 + cache bitmask; VBlank khi đổi màn |
| 5 | Nén nhịp dòng cắt chân chữ / lem màu | `y_off + 12 > 16`; 2 dòng khác palette chung 1 tile (1 tile = 1 palette bank) | chọn nhịp thoả điều kiện; không cho 2 dòng khác màu chung tile |
| 6 | Bóng ma chữ cũ / khung thò đầu | game gốc giả định khung sau che khung trước | đổi kích thước khung nào → truy vết mọi cặp Open/Close/Clear của khung đè nó; kiểm mọi nhánh nhảy vào vùng hook |
| 7 | Hiệu ứng đổi màu bị xoá ngay | coroutine 60 fps vẽ lại | hook cuối coroutine + biến trạng thái; chép nóng palette để savestate cũ vẫn đúng |
| 8 | Con trỏ lệch dòng / OAM blink / sprite đè chữ | sót một chỗ tính stride; sửa 1 frame blink; quên ẩn sprite; init lại menu | bảng đối chiếu 4 cột: nhịp chữ, bước con trỏ mọi trạng thái, số mục/trang, toạ độ OAM mọi frame + sprite cần ẩn |
| 9 | Giới hạn token/terminator của engine | token tab 4-bit (`[x:18]` tràn thành 2); terminator thật ≠ `0x00`; gõ nhầm offset | hằng số tập trung; tab > giới hạn truyền toạ độ trực tiếp |
| 10 | Tương phản kém / nền 2 tông / bóng xám | nền sáng, nhầm bank màu, bóng OBJ xám | kiểm 3 màu mỗi màn; ép nền ô chữ = nền khung |
| 11 | Hình ↔ logic lệch; quy trình dữ liệu | làm tròn theo tile; trễ hiển thị 1 frame; giả định sai số slot gốc; đọc TSV có dấu ngoặc kép | ràng buộc bội số + script kiểm 0 lệch; luôn đối chiếu ROM sạch; `quoting=csv.QUOTE_NONE` |

## 8. Checklist 10 điểm sau mỗi lần đổi layout

1. **VRAM map**: pool VWF không chạm tile 0, font tĩnh, tile space, tile viền, charblock BG đang hiện.
2. **Double-buffer & VBlank**: quét cả bản nháp + VRAM (có cache); không frame rác khi mở/đóng.
3. **CPU + stack**: validator opcode; hàm nặng chạy trên stack riêng.
4. **Pixel math**: `y_off + glyph_h ≤ 16`; không 2 dòng khác palette chung tile; padding ≥ 4 px.
5. **Flush + vòng đời khung**: bấm B, đóng popup, chuyển qua lại mọi cặp khung chồng nhau: không sót viền/bóng chữ.
6. **Con trỏ, OAM blink, ẩn sprite**: mọi frame; bước con trỏ = bước dòng chữ; giữ vị trí khi chọn liên tiếp.
7. **Palette**: nền ô chữ = nền khung; bóng tối; tương phản đạt trên nền tranh/save/intro.
8. **Chuỗi xấu nhất**: tên dài nhất mọi loại, số 3–4 chữ số, nhân vật nhiều skill nhất, kho/trang bị đầy.
9. **Minigame/timing** (nếu có): 0 lệch pixel-frame, bù trễ, thông báo tách nguyên nhân.
10. **Regression**: build → `readback` 0 lệch → `graphics-check` 0 BLOCK → **agent playtest** các màn vừa sửa (ảnh mới) → `playtest`.
