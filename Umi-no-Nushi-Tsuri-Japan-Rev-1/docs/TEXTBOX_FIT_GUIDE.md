# TEXTBOX_FIT_GUIDE — kích thước text box, ngắt dòng, ngắt trang (v2.2.9)

Mở ở **Phase A** (đo text box), **Phase C/D** (chạy `textfit`, sửa), **F4/F5** (soát lại) và Phase G (bug tràn chữ).
Luật gốc: `AGENTS.md` mục 0B điểm 10. Lệnh: `python tools/lean.py textfit [--kind K] [--id X]`.

---

## 1. Xác định kích thước thật của từng loại text box (Phase A)

Làm cho **mỗi** loại box có chữ: thoại thường, thoại có portrait, lời dẫn/narration, hộp hệ thống, mô tả item/skill, help bar, câu hỏi Yes/No, popup shop/battle, log trận…

1. **Lấy số từ code hoặc dữ liệu ROM, không đoán**: hàm vẽ cửa sổ (toạ độ, rộng, cao theo tile), hàm in chữ (x bắt đầu, x giới hạn/word-wrap của engine, số dòng trước khi chờ nút), bảng cấu hình window. Ghi địa chỉ vào `limits.<kind>.source` trong `data/project.json`. Không có `source` → `textfit` báo `BOX_UNVERIFIED`.
2. **Chiều rộng khả dụng (px)** = bề rộng khung − padding trái − padding phải − phần dành riêng (portrait, icon, mũi tên "▼" chờ bấm, cột số…). Khai trong `limits.<kind>`:
   ```json
   "dialogue": {"box_w": 232, "pad_l": 8, "pad_r": 6, "reserve_px": 0, "max_lines": 3,
                "first_line_reserve": 0, "auto_wrap": true, "pages": true,
                "keep_page_breaks": false, "source": "win 0x08019D94: 29x6 tile, print x=8, 3 dòng/trang"}
   ```
   `max_line` (nếu ghi) thắng `box_w`. Tên người nói gộp vào dòng đầu (`Tên: …`) → `first_line_reserve` = độ rộng tên dài nhất + `": "`.
3. **Số dòng tối đa / trang** (`max_lines`) theo code (số dòng trước mã chờ nút), không theo ảnh chụp.
4. **Bảng độ rộng font**: font FE là VWF → bắt buộc `font_widths` (JSON ký tự → px advance thật, gồm dấu cách và khoảng cách chữ engine cộng thêm). Tạo bằng `fonts/FE5/font_tool.py widths-json`, rồi **so với cách engine thực sự cộng advance** (có engine cộng +1 px, có engine kern riêng). Không có `font_widths` → `textfit` BLOCK `NO_FONT_WIDTHS`. Không dùng giới hạn số ký tự cố định.
5. **Biến động** (tên nhân vật, item, số, tên do người chơi đặt): khai `dynamic_token_regex` (vd `\[name:\d+\]|\[item\]|\[num:\d+\]`) và `token_widths` = độ rộng **tệ nhất** của từng biến (tên dài nhất trong master, số nhiều chữ số nhất, tên người chơi tối đa ký tự × glyph rộng nhất `W`/`M`). Biến chưa có độ rộng → BLOCK `DYN_UNKNOWN`.
6. Kiểm 1 lần bằng emulator: in thử một chuỗi đúng `max_line` px và một chuỗi vượt 1 px ở mỗi loại box (ROM test) → xác nhận số đo khớp màn hình thật (`docs/AGENT_PLAYTEST.md`).

## 2. Ngắt dòng (line wrapping)

- Dùng hết chiều rộng: dòng chưa phải cuối trang mà từ đầu dòng sau vẫn nhét vừa → `PREMATURE_BREAK` (trừ khi dòng kết thúc câu và cố ý xuống dòng để giữ nhịp).
- Ngắt tại dấu cách / dấu câu / ranh giới cụm từ. Không ngắt sau mạo từ, giới từ, liên từ, tính từ sở hữu, danh xưng (`the`, `of`, `to`, `my`, `Lord`…) hay giữa số và đơn vị → `AWKWARD_BREAK`.
- Không cắt đôi từ, tên riêng, thuật ngữ (không gạch nối giữa từ).
- Dòng cuối chỉ 1–2 từ trong khi các dòng trước dàn lại được → `ORPHAN_WORDS`.
- Không dấu cách đôi, dấu cách đầu/cuối dòng, dòng trống giữa đoạn → `EXCESS_WHITESPACE`.

## 3. Ngắt trang (pagination)

- Xét **cả đoạn hội thoại** (mọi trang của một dòng master) cùng lúc, không xử lý từng dòng/trang riêng lẻ — `textfit` làm đúng việc này (quy hoạch động cho cả đoạn).
- Trang kết thúc ở cuối câu hoặc cuối cụm ý; trang dừng giữa câu → `AWKWARD_PAGE_BREAK`.
- **Tuyệt đối không** sang trang chỉ để hiện 1–2 từ còn sót → `ORPHAN_PAGE` (**BLOCK**, `handoff` từ chối).
- Trang chưa đầy mà đã sang trang (không vì sự kiện) → `UNNECESSARY_PAGE`; bố cục lại được ít trang hơn → `EXTRA_PAGE`.
- **Giữ ngắt trang gốc gắn với sự kiện/nhịp**: ngắt trang sát mã điều khiển (đổi portrait, chờ, rung, âm thanh, `[face:..]`…) là ngắt "cứng", `textfit` không dời; muốn giữ mọi ngắt trang của một dòng thì ghi `ok:page` vào `note`; cả một loại box thì `keep_page_breaks: true`.

## 4. Bảo toàn chất lượng bản dịch khi sửa

Thứ tự sửa, dừng ở bước đầu tiên đủ:
1. **Bố cục lại** (chỉ dời dấu cách/`[n]`/`[p]`): `textfit` tự gợi ý vào `audit/textfit_fix.tsv`, cùng chữ, cùng mã, cùng thứ tự. Đọc lại từng gợi ý, bỏ dòng không hợp, rồi `python tools/lean.py apply audit/textfit_fix.tsv --tag textfit`.
2. **Viết lại gọn hơn** nếu vẫn tràn/vẫn mồ côi: giữ nguyên nghĩa, sắc thái, giọng nhân vật, thông tin. Không cắt bỏ nội dung, không viết tắt thiếu tự nhiên (`w/`, `b/c`, `ppl`), không đổi tên riêng/thuật ngữ trong glossary.
3. **Không bao giờ** thu nhỏ/ép font, bớt padding hay sửa engine cho riêng một câu.
- Giữ đủ mọi control code, biến, tên, hiệu ứng, thời gian chờ, trigger sự kiện (`check` vẫn BLOCK `TOKENS` nếu thiếu/thừa).
- Sau khi sửa: `check --all` → `textfit` → build → readback.

## 5. Kiểm tra tự động + xác minh thực tế

`lean.py textfit` đo theo `font_widths` + `token_widths` (độ rộng tệ nhất của biến) + giới hạn từng `kind`, ghi `audit/textfit.tsv` và gợi ý `audit/textfit_fix.tsv`:

| Mã | Mức | Nghĩa |
|---|---|---|
| `FIT_OVERFLOW` | BLOCK | tràn ngang (px, tính cả biến dài nhất) hoặc tràn dọc (số dòng > `max_lines`) |
| `DYN_UNKNOWN` | BLOCK | biến động chưa có độ rộng tệ nhất |
| `ORPHAN_PAGE` | BLOCK | trang cuối chỉ còn 1–2 từ / < 25% dòng |
| `NO_FONT_WIDTHS` | BLOCK | chưa có bảng độ rộng font thật |
| `PREMATURE_BREAK` | WARN | xuống dòng sớm khi còn chỗ |
| `EXCESS_WHITESPACE` | WARN | dấu cách thừa / dòng trống |
| `ORPHAN_WORDS` | WARN | dòng cuối trang chỉ 1–2 từ |
| `AWKWARD_BREAK` | WARN | ngắt sau mạo từ/giới từ/danh xưng/số, cắt đôi từ |
| `AWKWARD_PAGE_BREAK` | WARN | trang dừng giữa câu (ngắt mềm) |
| `UNNECESSARY_PAGE` / `EXTRA_PAGE` | WARN | sang trang khi chưa đầy / có thể ít trang hơn |
| `BOX_UNVERIFIED` | WARN | `limits` chưa ghi nguồn đo |

- `handoff` từ chối khi còn `FIT_OVERFLOW`, `DYN_UNKNOWN`, `ORPHAN_PAGE`. WARN phải xem hết; giữ lại thì ghi lý do vào `note` (`ok:page`, hoặc chú thích ngắn).
- Engine tự word-wrap (không dùng `[n]` trong master) → khai `auto_wrap` đúng như engine, và **mô phỏng đúng thuật toán của engine** trong adapter nếu khác greedy; ghi vào `DECISIONS.md`.
- **Trường hợp phức tạp xem trên emulator** (mục T15 của `audit/agent_playtest.tsv`): câu dài nhất mỗi loại box, câu nhiều trang nhất, câu có biến dài nhất (đặt tên người chơi tối đa ký tự), câu có portrait, câu trong shop/battle. Chụp ảnh từng trang.

## 6. Tiêu chí nghiệm thu

Bản dịch đạt khi:
- Không tràn text box (ngang và dọc), kể cả khi biến nhận giá trị dài nhất.
- Không mất hoặc cắt chữ; không mất control code/biến/trigger.
- Không để thừa khoảng trống, dòng trống hay trang thừa.
- Không còn 1–2 từ mồ côi ở dòng cuối hoặc trang cuối.
- Ngắt dòng và ngắt trang tự nhiên, trang kết thúc ở cuối câu/cụm ý khi có thể; ngắt trang gắn sự kiện gốc được giữ.
- Nội dung, sắc thái và giọng nhân vật giữ nguyên; không viết tắt thiếu tự nhiên; không thu nhỏ font.
- `lean.py textfit` 0 BLOCK, WARN đã xem hết; các trường hợp phức tạp đã chụp trên emulator (T15 = PASS/FIXED).
