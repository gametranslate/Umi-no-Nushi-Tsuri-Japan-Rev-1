# AGENT_PLAYTEST — agent tự chơi thử, tự đối chiếu, tự sửa (bắt buộc từ v2.2.8)

Lý do: bản dịch nào cũng phải sửa đi sửa lại cùng một nhóm lỗi — chữ Nhật sót ở title/intro, menu/màn đặt tên/con số vẫn là font Latin gốc của bản Nhật thay vì font FE, shop/battle sót font. Các lỗi này **nhìn là thấy**, nên agent phải tự chạy game, tự chụp màn, tự so với font FE và tự sửa **trước** khi giao cho người test. Human QA (người thật) vẫn giữ nguyên, nhưng chỉ để bắt lỗi sâu, không phải để bắt lại các lỗi cơ bản này.

## 1. Khi nào chạy

| Lúc | Phạm vi | Bắt buộc |
|---|---|---|
| Ngay sau mốc 3 (font FE vừa chèn) | Smoke: boot → title → câu thoại đầu → mở menu chính. Chỉ để chắc font FE hiện đúng (không `H e l l o`, không lớp xám) trước khi dịch hàng loạt | Nên làm |
| **Phase D2** — build có **bản dịch nháp đầy đủ + font FE** (sau readback + graphics-check, trước `handoff` mốc 5) | **Toàn bộ** `audit/agent_playtest.tsv` | **Bắt buộc** |
| Sau build F5 | Hồi quy nhanh: T01–T03, T06, T07, T10 + mọi màn UI đã đổi trong F1–F5 | Bắt buộc |
| Phase G, sau mỗi đợt sửa `bugs.tsv` | Màn của từng bug + T13 | Bắt buộc |

## 2. Công cụ: emulator chạy bằng script

Agent viết `adapter/playtest.*` (script riêng của game) chạy **1 kịch bản / 1 lệnh**, luôn có `timeout` (≤ 120 s), không mở cửa sổ chờ, không chạy nền, không vòng `sleep`/poll (tránh làm goal của Codex bị ngắt):

```
timeout 120 <emulator/script> --rom build/<rom> --scenario title --out playtest/shots/title/
```

Mỗi kịch bản xuất vào `playtest/shots/<kịch bản>/`. **Script xoá sạch thư mục đó trước khi chụp** (v2.3.0, AGENTS.md mục 0D): chỉ ảnh của lần chạy mới nhất được giữ, không tạo `title_v2/`, `title_fix3/`… Không quay video, không lưu mọi frame. Dump VRAM/RAM, trace và frame trung gian ghi vào `tmp/`, dùng xong xoá. Savestate chỉ ở `playtest/states/`, tên cố định theo màn, ghi đè.

- `*.png` ảnh chụp màn hình thật (đặt tên theo bước: `01_title.png`, `02_title_newgame_sel.png`…).
- Khi làm được: dump VRAM char data + danh sách tile id đang dùng (tilemap BG + OAM) + palette, cho `tools/fontscan.py`.

Gợi ý theo hệ máy (dùng cái nào chạy được trên máy; ghi lựa chọn vào `DECISIONS.md`):

| Hệ | Gợi ý | Ghi chú |
|---|---|---|
| GBA / GB / GBC | mGBA ≥ 0.10 + Lua (`emu:screenshot`, `emu:addKey/clearKey`, `emu:loadStateFile`, đọc `emu.memory.vram`/`oam`/`palette`) | chạy bằng `--script`; không có frontend headless thì dùng libretro core |
| SNES / NES / GBA / PSX / MD | BizHawk (EmuHawk `--lua=`): `joypad.set`, `client.screenshot`, `savestate.load`, `memory.read_*` domain VRAM/OAM/CGRAM | Windows; Linux qua mono |
| Mọi hệ có core libretro | Python + core libretro (vd gói `libretro.py`) chạy headless, bấm phím theo frame, lấy framebuffer | tiện nhất cho môi trường không màn hình |
| PS2 / PS3 | PCSX2 (mở thẳng ISO trong `build/out/`), RPCS3 (Boot Game thẳng thư mục game) | không cài/chép lại game mỗi lần build; savestate 1 cái/màn (AGENTS.md mục 0D) |
| PC-98 / khác | emulator có debugger/script tương ứng | ghi rõ trong `DECISIONS.md` |

Đường đi tới màn khó: bấm phím theo kịch bản từ boot, hoặc tạo savestate một lần rồi `loadState`; ROM test gọi thẳng màn (ghi rõ là ROM test, không phát hành, cùng kích thước). Chủ dự án có thể để savestate/save thật trong `playtest/states/` — dùng nếu có.

Không chạy được emulator trong môi trường (thiếu binary, không cài được): ghi `NOT_RUN` + lý do cụ thể từng dòng, `KNOWN_ISSUES.md`, và báo trong báo cáo cuối. **Không** ghi PASS dựa trên ảnh `font_tool.py preview` — PASS chỉ dựa trên ảnh chụp thật từ emulator.

## 3. Kịch bản bắt buộc (khớp `audit/agent_playtest.tsv`)

**T01–T03 Title**
- Đi qua **mọi** mục và mục con của title: Press Start, New Game, Continue/Load, Settings/Options (vào trong), Sound/Extra/Link… và cả frame nhấp nháy/được chọn. Chụp từng trạng thái. 0 chữ Nhật.
- Chụp **title ROM sạch** cùng thời điểm, ghép cạnh title build (`playtest/shots/title/compare_*.png`). Nhãn dịch phải cùng **style chữ Nhật gốc**: màu/gradient, viền/bóng, chiều cao, vị trí, hiệu ứng chọn (UI_LAYOUT_GUIDE mục 5.1). Logo/nền y hệt.
- Dòng `https://gametranslate.us`: có mặt, căn giữa màn (đo: |lề trái − lề phải| ≤ 1 px), ngay trên dòng copyright, không đè logo/copyright/nút. Kiểm cả sau vòng demo/attract và khi quay về title.

**T04 Intro** — xem hết intro/opening/lời dẫn/màn logo công ty có chữ (bấm qua từng trang). 0 chữ Nhật; chữ căn giữa; bóng chữ tối (không nhòe).

**T05 Đặt tên** — mở màn đặt tên, chụp mọi trang bàn phím (hoa/thường/số/ký hiệu), gõ thử tên dài nhất cho phép + tên mặc định, chụp con trỏ ở vài vị trí. Mọi glyph là FE.

**T06–T08 Menu, chữ số, màn chỉ số** — mở menu chính và **từng** tab/submenu (item, skill, equip, status, formation, config, save…). Chụp ảnh từng màn. Đối chiếu font theo mục 4. Đặc biệt: mọi con số (HP/MP/LV/EXP/Gold/giá/số lượng/số trang/giờ chơi) phải là chữ số FE và cùng baseline với nhãn.

**T09 Shop** — vào shop đầu tiên: danh sách mua, hỏi số lượng, xác nhận, không đủ tiền, bán, túi đầy (nếu ép được). Chụp từng bước.

**T10 Battle** — vào trận đầu (hoặc savestate trận): menu lệnh, chọn mục tiêu, skill/item + mô tả, số damage/heal bay lên, log, màn thắng (EXP/Gold/drop). Chụp từng bước.

**T11 Thoại** — câu thoại đầu game + câu dài nhất của chương đầu: tên người nói, wrap, sang trang.

**T12 Save/Load** — lưu rồi tải: slot, tên vùng, giờ chơi, Yes/No, thông báo.

**T13 Quét chữ Nhật/font gốc toàn bộ** — sau khi chụp xong, xem lại **mọi** ảnh đã chụp; chạy `fontscan` cho mọi màn đã dump. Còn sót = FAIL, kèm danh sách màn.

**T15 Text box** — với mỗi loại box: câu dài nhất (theo `audit/textfit.tsv`/`font_tool.py measure-tsv`), câu nhiều trang nhất, câu có biến dài nhất (đặt tên người chơi tối đa ký tự bằng chữ rộng `W`/`M`), câu có portrait, popup shop/battle. Chụp **từng trang**. Không tràn, không cắt chữ, không 1–2 từ mồ côi, trang không dừng giữa câu vô cớ (docs/TEXTBOX_FIT_GUIDE.md).

**T14 Hiệu năng menu** — bấm lên/xuống/đổi tab/đổi nhân vật liên tục 2–3 giây (input theo frame), chụp chuỗi frame (tối đa 30 frame, vào `tmp/`; đo xong chỉ giữ ≤ 6 ảnh tiêu biểu trong `playtest/shots/T14/`): không lag (so số frame từ lúc bấm tới lúc con trỏ đổi), không chớp rác 1 frame, không chữ cũ còn sót, con trỏ đúng dòng.

SRW: thêm S01–S04 (pilot/unit/weapon status, Spirit, UI map, màn đánh hoạt hình) — xem `docs/SRW_GUIDE.md` mục 3.

## 4. Cách tự đối chiếu font FE (làm cả 3 lớp)

**Lớp A — dấu vân tay tile (máy, khách quan).**
1. Adapter trích từ **ROM sạch** mọi bộ glyph gốc thành file tile: font chính (kana/kanji), chữ Latin full-width/half-width của font Nhật, **mọi bảng chữ số riêng** (số HP, số giá, số damage OBJ, số giờ chơi), bàn phím đặt tên. Lưu `playtest/ref/*.bin`.
2. Xuất tile FE đã chèn (`font_tool.py export`) làm danh sách loại trừ.
3. Mỗi màn: dump VRAM + tile id đang dùng → chạy
   ```
   python tools/fontscan.py --ref playtest/ref/jp_font.bin --ref-label jp_font \
       --ref playtest/ref/jp_digits.bin --ref-label jp_digits --screen-fmt gba4 \
       --screen playtest/shots/shop/vram.bin --ids playtest/shots/shop/ids.txt \
       --exclude playtest/ref/fe_tiles.bin --bg 0 --out playtest/shots/shop/fontscan.tsv
   ```
   Exit 0 = không còn tile font gốc. Exit 1 = có (in `screen_tile` để lần ra routine). Nền ô chữ không phải màu 0 thì thêm `--bg 0,1`.

**Lớp B — so bằng mắt (agent xem ảnh).** Cắt vùng chữ trong ảnh chụp, phóng ×3 (nearest), đặt cạnh `python fonts/FE5/font_tool.py preview "<đúng chuỗi đó>" --scale 3`. Hình từng chữ phải trùng. Chữ dễ phân biệt FE với Latin gốc: `a g y 1 4 7 0 M W`. Nhớ xem **cả chữ số**.

**Lớp C — kiểm pixel.**
- Không có pixel màu xám ôm sát nét trắng (lớp xám FE đã bị bỏ).
- Bóng là màu tối trên palette của **chính màn đó**.
- Khoảng cách: không có nhịp cố định 8/16 px giữa các chữ hẹp (i, l) và rộng (m, w) → nếu có = chưa VWF.
- Baseline: đáy chữ không đuôi của nhãn và số cùng một hàng pixel.

Một màn chỉ PASS khi cả 3 lớp đạt (lớp A làm được thì bắt buộc; không dump được VRAM thì ghi vào fix_note "fontscan NOT_RUN: lý do" và dựa vào B + C).

## 5. Vòng sửa

```
chụp → phát hiện lỗi → ghi FAIL (what + ảnh) → sửa adapter/asset → build lại từ ROM sạch
→ readback + graphics-check → chạy lại đúng kịch bản → ảnh mới → FIXED + fix_note
```
- `fix_note` = nguyên nhân + cách sửa, 1 dòng (vd `số giá in bằng routine itoa riêng dùng bảng số gốc; đổi bảng sang chữ số FE 7px`).
- Lỗi cùng gốc (vd routine số) → sửa gốc rồi kiểm lại **mọi** màn dùng routine đó.
- Không sửa được sau khi thử hết hướng trong TECH_GUIDE/UI_LAYOUT_GUIDE: `KNOWN_ISSUE` + ghi `KNOWN_ISSUES.md` (đã thử gì) + đưa vào `HUMAN_QA.md`.
- Lỗi agent tự tìm **không** ghi vào `bugs.tsv` (file đó chỉ dành cho người test).

## 6. Ghi kết quả

`audit/agent_playtest.tsv`: `check_id  area  what  status  screenshot  fix_note`
- `status`: `todo` → `PASS` / `FIXED` / `FAIL` / `KNOWN_ISSUE` / `NOT_RUN` / `N/A`.
- `screenshot`: đường dẫn tương đối từ gốc project, nhiều ảnh cách bằng `;`. PASS/FIXED bắt buộc có ảnh tồn tại.
- `N/A` (game không có màn đó) và `NOT_RUN` phải ghi lý do ở `fix_note`.
- Thêm dòng tuỳ ý cho màn riêng của game (`G01`, `G02`…).

```
python tools/lean.py playtest     # in mục còn todo/FAIL và dòng ghi sai; exit 0 khi xong
```
`handoff` **từ chối** khi còn dòng `FAIL`; còn `todo` thì in CẢNH BÁO (mốc 5 không hợp lệ). `status` có dòng `AGENT PLAYTEST:`.

## 7. Không được

- Ghi PASS khi chưa chụp ảnh thật, hoặc dựa trên ảnh dựng bằng `font_tool.py`.
- Chỉ kiểm chữ mà bỏ qua chữ số; chỉ kiểm màn đầu mà bỏ qua tab/submenu.
- Chạy emulator nền, vòng chờ/poll, hoặc lệnh không có `timeout`.
- Giữ ảnh của các lần chạy cũ, quay video, lưu từng frame, chép ROM/build cho mỗi lần thử, cài emulator vào trong project (AGENTS.md mục 0D).
- Sửa logo/title art để "cho vừa" dòng URL — URL vẽ ở lớp riêng (UI_LAYOUT_GUIDE 5.1).
- Đẩy ảnh chụp/savestate lên repo GitHub tiến độ (repo đó chỉ nhận `PROGRESS.md`).
