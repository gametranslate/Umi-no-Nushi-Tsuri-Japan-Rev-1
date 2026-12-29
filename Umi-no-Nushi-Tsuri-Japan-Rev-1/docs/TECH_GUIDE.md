# TECH_GUIDE — phần kỹ thuật (chỉ mở khi làm Phase A và D)

Rút gọn từ handoff gốc v2.0 (mục 6, 10, 11, 12, 13). Mỗi game một adapter riêng; không mượn địa chỉ, bảng mã, layout của game khác chỉ vì cùng hãng hay cùng thể loại.

## 1. Hợp đồng adapter (`adapter/`)

Adapter là code riêng của game, tối thiểu 3 lệnh, chạy lại được bất cứ lúc nào:

| Lệnh | Đầu vào | Đầu ra |
|---|---|---|
| extract | ROM sạch | `data/master.tsv` (lần đầu) — id, scene, speaker, kind, jp; en trống, status `todo` |
| build | ROM sạch + `data/master.tsv` (+ font/asset) | `build/out/<tên cố định>.sfc` (hoặc tương ứng) + patch IPS/BPS/xdelta/PPF tạo **từ ROM sạch**, **ghi đè** mỗi lần (v2.3.0: một bản nháp, AGENTS.md mục 0D); file trung gian của build ghi vào `tmp/` và build tự tạo lại chúng từ `rom/` khi thiếu (`tmp/` bị xoá ở mỗi handoff) |
| readback | ROM build | `build/readback.tsv`: `id<TAB>text` giải mã ngược từ ROM, cùng dạng mã điều khiển như master |

**Quy ước master:**
- `id` ổn định, không đổi giữa các lần extract (ví dụ `EV0123_04`, `ITEM_017_NAME`, `MENU_SHOP_BUY`).
- Thứ tự dòng = thứ tự chơi gần đúng nhất (theo chương/map/event), để mẻ dịch liền mạch theo cảnh.
- `scene` = khối hội thoại/map/event (dòng cùng scene được giữ trong cùng một mẻ).
- `speaker` = id nhân vật nếu xác định được từ opcode/portrait; không chắc thì để trống.
- `kind`: `dialogue`, `npc`, `narration`, `choice`, `item`, `item_desc`, `skill`, `skill_desc`, `enemy`, `status`, `menu`, `shop`, `battle`, `location`, `credits`, `unused?`... Mỗi kind có giới hạn riêng trong `data/project.json` → `limits`.
- Mã điều khiển xuất ra dạng chữ khớp `control_token_regex` (mặc định `[...]`, `<...>`, `{...}`); xuống dòng/sang trang dùng `line_break` / `page_break`. Không để byte thô trong master.
- Kiểm round-trip trước khi dịch: extract → build với en = jp → ROM giống hệt (hoặc chỉ khác ở vùng relocation đã biết).

## 2. Giải mã (W01)

- Không mặc định Shift-JIS/ASCII. Kiểm: bảng ký tự riêng, dictionary/DTE, kanji mã hoá theo glyph, số full-width, control code in-band, nén (LZ/RLE/Huffman...).
- Tìm mọi reader: thoại typewriter, hiện tức thì, font 8×16 field, menu, battle bubble, cửa sổ địa điểm, name entry, credits.
- Pointer: bảng pointer, pointer inline trong event script, entrypoint giữa chuỗi (mid-record). Lập bảng mọi entrypoint.
- **BẢO VỆ ĐỒ HỌA:** ảnh chữ raster (logo, title art, chữ vẽ thành tile, bảng hiệu trong map) **không phải text**; tuyệt đối **không** tạo dòng `kind=graphic` trong master, không viết bản dịch vào cột `en`, không tự render thay bằng font. Đưa vào `data/graphics_manifest.tsv` để theo dõi riêng; sau khi kiểm kê đặt `graphics_inventory_state=inventoried` trong `data/project.json`. Chỉ dùng `no_graphics_confirmed` nếu chắc chắn game hoàn toàn không dùng bitmap/logo raster. Các nhãn do engine in bằng font mới đưa vào master để dịch. Nếu chưa rõ cơ chế, giữ nguyên hình.
- Phân biệt `title/logo image` với menu chữ thật dưới logo (New Game/Continue/Options). Chỉ dịch các dòng menu chữ thật. Dữ liệu OCR/screenshot/bitmap không được tự động chèn vào engine text.
- Project cũ có dòng `graphic/logo/title_art` trong master: `python tools/lean.py quarantine-graphics` (tạo backup, lưu bản dịch cũ vào manifest để tra cứu, xóa các dòng ảnh khỏi batch text), rồi xác minh lại ROM build; lệnh này **không tự sửa ROM/adapter**.

## 3. Chèn text (W08)

- Được dời text sang vùng trống, nhưng **mọi** entrypoint/alias/mid-record target phải trỏ đúng. Không chỉ repoint đầu record.
- Text inline trong event script: chuyển bằng far call/redirect, giữ nguyên opcode và byte kết thúc quanh nó.
- Các giới hạn độc lập, phải kiểm riêng: độ rộng pixel, byte buffer/staging, NUL, stack/heap, cache, vùng xoá (clear rect), vùng tô/highlight, vị trí con trỏ. Mở rộng một chỗ phải sửa mọi caller/stride/allocator liên quan.
- Mã chèn động (tên nhân vật/đồ/địa điểm/số) có thể lấy từ bảng dùng **encoding khác** với hộp thoại. Đổi font/encoding nguồn nào thì lần mọi chỗ chèn nguồn đó: thoại, menu, save, cửa sổ địa điểm, battle log.
- Tên lưu trong save có ô rất ngắn (vd 4 ký tự). Kiểm schema save trước khi đổi; ghi hạn chế vào `KNOWN_ISSUES.md`.
- Không chạy lại script one-off cũ lên dữ liệu đã sửa. Build luôn từ ROM sạch.

## 4. Font, textbox, UI (W03, W07)

> Text box, ngắt dòng, ngắt trang (đo box, `font_widths`, biến động, `textfit`): **`docs/TEXTBOX_FIT_GUIDE.md`**.
> Dựng lại layout (lưới, nhịp dòng, pool tile VWF, double-buffer, lag menu, 11 nhóm lỗi): **`docs/UI_LAYOUT_GUIDE.md`**. Ví dụ thật (GBA): `docs/case_studies/`.

- **Bản đồ nguồn chữ & số** (Phase A, cập nhật ở D): liệt kê mọi routine/bảng glyph — font thoại, chữ Latin full-width trong font Nhật, mọi bảng chữ số (HP, giá, Gold, damage sprite, giờ chơi), bàn phím đặt tên, nhãn title, chuỗi hệ thống — và chuyển **từng nguồn** sang FE. Trích các bộ glyph gốc từ ROM sạch thành `playtest/ref/*.bin` để `tools/fontscan.py` dò sót.

- **Font tiếng Anh = font FE** (`fonts/FE5/`), theo AGENTS.md mục 0B: chỉ nét trắng + bóng đen (bỏ lớp xám), con trỏ đi theo advance từng chữ (VWF hoặc tile dựng sẵn theo advance), không scale/ép font, không vừa thì nới khung, mọi chữ/số thẳng hàng theo baseline. Xuất tile: `python fonts/FE5/font_tool.py export -o font.bin --format <định dạng game> --chars "<thứ tự ký tự của game>" --color-map <trong suốt>,<trong suốt>,<trắng>,<đen> --widths widths.bin` (xem README_FOR_AI §7).
- **Palette từng màn (lỗi chữ nhòe):** bóng chữ FE dùng một số màu của palette màn đang hiện. Màn lời dẫn/intro/ending/ảnh lớn có palette khác thì số màu đó có thể là màu sáng → chữ nhòe (bóng trắng lệch 1 px). Dump palette (CGRAM/BGP/OBP/palette RAM) ở từng màn có chữ, kiểm `font_tool.py contrast`, sửa riêng màn đó (color-map riêng, ghi màu tối vào ô palette không dùng, hoặc `--mono`).
- Màn chỉ số (nhãn + số): vị trí in số thường còn theo font Nhật nên số FE bị thấp 1–3 px; sửa toạ độ/ô in số để cùng baseline với nhãn. Dựng thử bằng `font_tool.py preview "ATK: 50" --guides`.
- Chữ trong texture (AGENTS.md mục 0C): giữ nguyên nền, chỉ thay pixel nét chữ; cấm tô khối màu; kiểm `lean.py texture-check`.
- Đo theo pixel. Có VWF thì xuất bảng `font_widths` (JSON ký tự → px) cho `lean.py` kiểm độ rộng thật.
- VWF: bearing, advance, space; thử chữ có descender, tên dài nhất, số, nhiều màu, trang kế. Chữ VWF cạnh chữ số font gốc thì căn baseline theo pixel.
- Textbox: dùng bề ngang hợp lý, căn chữ theo lòng khung, lề đều. Chỉ nới khung vừa đủ.
- Tile dùng chung: một tile kanji có thể dùng ở nhiều màn hoặc được ghép thành nhãn khác. Vẽ lại tile phải tìm mọi chỗ dùng. Theo dõi số tile trống.
- Dời vị trí chữ phải dời cả nhóm: vị trí in, vùng xoá, vùng tô, con trỏ, viền khung.
- Khung bong bóng/tiêu đề cố định theo độ dài chữ Nhật: vẽ lại theo độ dài chữ Anh thật.
- Rác/khối đen/mất nét: kiểm scroll, viewport/clip, stride, tile cuối, clear/upload đủ allocation, cache, palette, VRAM budget. Không chữa bằng cách thêm dấu cách hay cắt chữ.
- Chủ dự án rất chú ý bố cục lệch: chữ, khung, cột số phải thẳng hàng, cân đối, lề đều.
- **Logo/title art/ảnh minh họa giữ nguyên**. Không tự tạo prompt để vẽ lại, không dịch logo thành plain text. Chỉ khi chủ dự án cung cấp/chấp thuận file đồ họa cụ thể thì agent import **đúng file đó** và ghi `policy=approved_replace` trong manifest. Không có file → `policy=preserve`.
- Với `policy=preserve`, adapter nên xuất ảnh/tile/sprite đã giải mã từ ROM sạch và ROM build ra file độc lập (`source_asset`, `build_asset`), byte/pixel phải trùng khi `graphics-check`. Với `approved_replace`, `build_asset` phải trùng file `approved_asset` được duyệt. Nếu kiểm tra trực tiếp không khả thi, ghi rõ **UNVERIFIED**, không đánh dấu PASS.
- Quá trình build không được làm mất đường gọi logo (palette, tilemap, VRAM uploads, pointer, timing). Người test so title gốc và title build ở Human QA (ghi trong `HUMAN_QA.md`).

## 5. Tự kiểm trước bàn giao (Phase D)

Chủ dự án tự chơi thử để bắt lỗi hiển thị/freeze/crash. Agent chỉ cần tự kiểm phần máy làm được:
1. `lean.py readback` 0 lệch, 0 thiếu (chỉ text engine; không xác nhận logo).
2. `lean.py check --all` không còn BLOCK (hoặc BLOCK còn lại đã ghi trong KNOWN_ISSUES).
3. Patch áp lên ROM sạch (đúng CRC) ra đúng ROM build.
4. `lean.py graphics-check` xác minh logo/ảnh chữ theo `data/graphics_manifest.tsv`; nếu thiếu dữ liệu ghi **UNVERIFIED** và chưa bàn giao. Ảnh còn đúng trong game do người test xem ở Human QA (ghi trong `HUMAN_QA.md`), vì hash không kiểm được pointer/palette/hiển thị.
5. **Agent tự chơi thử (Phase D2, bắt buộc)** theo `docs/AGENT_PLAYTEST.md`: emulator chạy bằng script có `timeout`, chụp ảnh thật từng màn (title, intro, đặt tên, menu + mọi tab, con số, màn chỉ số, shop, battle, thoại, save/load), đối chiếu font FE bằng `tools/fontscan.py` + so ảnh ×3 với `font_tool.py preview`, sửa đến khi `lean.py playtest` exit 0. Sau đó viết `HUMAN_QA.md` cho người test chơi sâu: boot → title → new game → câu thoại đầu → từng menu → màn chỉ số → shop/battle, mọi texture đã dịch, các cảnh nên chơi trước.

Giúp người test vào nhanh các màn khó tới (ghi rõ là ROM test, không phát hành; lưu ở `build/test/<mục đích>.<đuôi>`, tên cố định, ghi đè): nạp state, ROM test gọi thẳng màn, ép điều kiện, trỏ một câu dễ gọi sang câu cần xem, giữ nguyên kích thước ROM khi tạo bản test.

## 6. Gói phát hành (khi chủ dự án yêu cầu)

- Patch tạo từ ROM sạch, kèm CRC32/SHA-1 ROM sạch và ROM kết quả.
- README hướng dẫn áp patch; không phân phối ROM.
- Basename ROM giao cho emulator giữ cố định giữa các bản (để save không bị đứt); version ghi trong tên patch/thư mục.
