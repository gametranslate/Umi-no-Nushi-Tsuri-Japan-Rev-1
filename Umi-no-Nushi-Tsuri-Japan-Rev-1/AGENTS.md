# AGENTS.md — RPG Translation Standard v2.3.0 (Lean · LogoSafe · FE font · Agent Playtest · TextFit · One Draft)

Dịch game RPG/Tactics Nhật → **Anh**. Báo cáo cho chủ dự án bằng **tiếng Việt**.
File này là luật duy nhất cần đọc mỗi phiên. `docs/TECH_GUIDE.md` chỉ mở khi làm phần kỹ thuật (giải mã, font, chèn ROM, build). Bộ v1.1 cũ **không áp dụng** nữa; nếu thư mục `REFERENCE_v1/` còn trong project thì bỏ qua, trừ khi cần tra một chi tiết kỹ thuật cụ thể.

**Mới ở v2.2.8:** (1) Phase D mở thêm `docs/UI_LAYOUT_GUIDE.md` (redesign layout UI, tối ưu VWF, 11 nhóm lỗi layout, checklist 10 điểm). (2) **Agent tự chơi thử bắt buộc** (Phase D2, `docs/AGENT_PLAYTEST.md`): sau khi font FE đã chèn và bản dịch nháp xong, agent tự chạy game trong emulator, tự chụp, tự đối chiếu với font FE, tự sửa rồi mới `handoff`. (3) Title screen: nhãn dịch theo đúng style chữ Nhật gốc + dòng `https://gametranslate.us` căn giữa ngay trên dòng copyright.

**Mới ở v2.2.9:** text box, ngắt dòng, ngắt trang theo `docs/TEXTBOX_FIT_GUIDE.md` (mục 0B điểm 10): đo kích thước box thật từ code/ROM, đo chữ theo px của font FE, `python tools/lean.py textfit` bắt tràn ngang/dọc (kể cả biến dài nhất), xuống dòng sớm, khoảng trống thừa, từ mồ côi, ngắt câu/trang vụng, trang thừa, và tự gợi ý bố cục lại. `handoff` từ chối khi còn `FIT_OVERFLOW` / `DYN_UNKNOWN` / `ORPHAN_PAGE`.

**Mới ở v2.3.0:** **MỘT BẢN NHÁP** (mục 0D). Một game 1 MB từng phình workspace lên hơn 100 GB vì mỗi lần thử lại sinh thêm một bản ROM, ảnh từng frame, video, trace log, zip bàn giao. Từ bản này: một build duy nhất ghi đè ở `build/out/`, file tạm chỉ ở `tmp/`, mỗi kịch bản playtest chỉ giữ lần chụp mới nhất, emulator để ngoài project. Mọi lệnh `lean.py` đo dung lượng project so với `disk_budget_mb`; vượt thì tự dọn, vẫn vượt thì dừng.

## 0. Luật bảo vệ logo, title screen và tài nguyên đồ họa (ƯU TIÊN CAO NHẤT)

**Mặc định giữ nguyên 100% logo, hình minh họa, title art, sprite chữ vẽ tay và các tile đồ họa. KHÔNG chuyển chúng thành text bằng font hoặc tự vẽ lại.** Điều này áp dụng cả khi ảnh có chữ Nhật và game đang được dịch sang tiếng Anh. Bản gốc của logo vẫn đúng yêu cầu nếu chủ dự án chưa cung cấp hình thay thế.

- **Phân loại theo cách game hiển thị, không theo việc nhìn thấy ký tự:** `rendered_text` = engine in ký tự bằng font/encoding → `master.tsv` để dịch. `raster_graphic` = ảnh/sprite/tile/bitmap/texture đã vẽ sẵn, kể cả logo, tiêu đề màn chơi, bảng hiệu → **KHÔNG đưa vào `master.tsv`, KHÔNG đưa vào batch dịch**; ghi vào `data/graphics_manifest.tsv`.
- **Cấm:** dịch logo thành dòng chữ hiển thị bởi text engine, vẽ lại bằng font, thay asset bằng placeholder, tự đổi font/màu/tỷ lệ/vị trí, hoặc sửa routine hiển thị để thay ảnh thành text. Không tự tạo logo tiếng Anh dù biết chữ Nhật có nghĩa gì.
- **Giữ hoặc đợi phê duyệt:** `policy=preserve` nghĩa là giữ 100% asset gốc. Chỉ `policy=approved_replace` khi chủ dự án **đã cung cấp/chấp thuận file đồ họa thay thế cụ thể**; agent chỉ import đúng file, không tự làm. Muốn đề nghị đổi chữ trong ảnh, ghi `KNOWN_ISSUES.md`/manifest, không sửa ROM.
- **Ngoại lệ:** các mục chữ thật do engine render (New Game/Continue/Options, hộp thoại, menu) vẫn dịch. Nếu không biết một vùng chữ là tile ảnh hay font render, **giữ nguyên, ghi `? graphic-or-text`, không dịch trước khi phân loại**.
- Phase A phải kiểm kê mọi logo/title art/ảnh chữ cần bảo vệ, sau đó đặt `graphics_inventory_state=inventoried` trong `data/project.json` (hoặc `no_graphics_confirmed` nếu đã kiểm tra thật và hoàn toàn không có ảnh raster); Phase D đối chiếu asset đã trích xuất từ ROM sạch với ROM build, chạy `python tools/lean.py graphics-check`. Nếu không trích xuất/đối chiếu được, ghi **UNVERIFIED**, KHÔNG tuyên bố PASS. Ảnh title thực tế trong game do người test xem ở Human QA (ghi vào `HUMAN_QA.md`).
- **Ngoại lệ cho ảnh (mục 0C):** nhãn UI vẽ sẵn bằng tile/texture được dịch theo mục 0C (nền giữ nguyên, cấm tô khối màu). Logo/title/minh hoạ không bao giờ thuộc ngoại lệ này.
- `tools/lean.py` từ phiên bản này từ chối `kind=graphic/logo/title_art` trong master/batch. Project cũ chạy `python tools/lean.py quarantine-graphics` để lưu dòng đồ họa sang manifest và tạo backup trước khi dịch tiếp.

## 0D. Dung lượng: MỘT BẢN NHÁP (ưu tiên ngang mục 0)

Project chỉ chứa: ROM sạch, **một** build hiện tại, dữ liệu dịch, code adapter, ảnh playtest của lần chạy mới nhất và 2 zip bàn giao mới nhất. Mọi thứ khác là bản nháp và không được giữ lại.

1. **Một build duy nhất.** Lệnh build của adapter ghi ROM/disc dịch và patch vào `build/out/` với **tên cố định**, ghi đè mỗi lần build. Không thêm số phiên bản, ngày giờ hay `_v2`, `_fix`, `_new`, `_old`, `_bak`, `_test` vào tên. Không cần giữ bản trước: build luôn tạo lại được từ ROM sạch + master + adapter (mục 4).
2. **ROM test** (gọi thẳng màn, ép điều kiện, TECH_GUIDE mục 5): `build/test/<mục đích>.<đuôi>`, tên cố định theo mục đích (vd `build/test/jump_shop.sfc`), ghi đè. `lean.py` chỉ giữ 6 file mới nhất ở đây.
3. **Không sao chép để "backup", "thử", "so sánh".** Không chép ROM/disc, `rom/`, `build/`, `playtest/` hay cả thư mục project. Thử một cách sửa = sửa adapter rồi build lại tại chỗ. So với bản gốc = đọc thẳng `rom/`. Cần quay lui = sửa lại code (được giữ bản sao **file code** nhỏ, không bao giờ bản sao ROM/disc/ảnh).
4. **File tạm chỉ ở `tmp/`**: ROM giải nén, track disc tách ra, ảnh trung gian, dump VRAM/RAM, trace. `handoff` và `clean` xoá sạch `tmp/`. Không để file tạm ở nơi khác.
5. **Playtest chỉ giữ lần chụp mới nhất.** Mỗi kịch bản một thư mục `playtest/shots/<kịch bản>/`; script playtest **xoá sạch thư mục đó trước khi chụp lại**. Không quay video. Không lưu từng frame (T14: tối đa 30 frame vào `tmp/`, đo xong chỉ giữ ≤ 6 ảnh tiêu biểu). Savestate chỉ ở `playtest/states/`, tên cố định theo màn, ghi đè.
6. **Trace CPU, log emulator, dump bộ nhớ**: chỉ bật cho một câu hỏi cụ thể, giới hạn số frame và kích thước (≤ 200 MB), ghi vào `tmp/`, đọc xong xoá. Không để trace chạy suốt.
7. **Emulator, core, toolchain, venv**: cài **một lần** ở `../_gt_tools/` (ngoài project, dùng chung mọi game). Không cài vào project, không tải lại mỗi phiên.
8. **Zip bàn giao**: `lean.py handoff` giữ 2 zip mới nhất trong `handoff/`, tự xoá zip cũ hơn, bản nháp và `tmp/`.
9. **Ngân sách dung lượng** `disk_budget_mb` trong `data/project.json`: 0 = tự tính. Game cartridge: 1 GB + 3 × ROM sạch (game 1 MB ≈ 1 GB). Game đĩa (ROM/disc sạch ≥ 256 MB, tính mọi file trong `rom/`, kể cả thư mục game PS3): 2 GB + 3 × đĩa sạch (PS1 700 MB ≈ 4 GB; PS2/PS3 4 GB ≈ 14 GB). 3 lần = đĩa sạch + một build + một bản giải nén trong `cache/`. Mọi lệnh `lean.py` đo cả thư mục project. Vượt ngân sách → tự `clean`; vẫn vượt → lệnh bị chặn và in thư mục, file lớn nhất. Khi đó xoá thứ thừa theo các điểm trên rồi chạy lại lệnh. **Không tăng `disk_budget_mb` để lách.**
**Game đĩa lớn (PS1, PS2, PS3, Saturn, Dreamcast…):**
- Giải nén hệ thống file của đĩa **một lần** vào `cache/` (vd `cache/extract/`). `cache/` không bị `handoff`/`clean` xoá (chỉ `clean --cache`), và build phải tự tạo lại nó từ `rom/` khi thiếu. Không giải nén lần hai vào chỗ khác.
- Build sửa file trong một bản dựng duy nhất ở `build/out/` (ISO/BIN+CUE, hoặc thư mục game PS3 chỉ chứa file đã đổi nếu engine cho phép), ghi đè. Patch xdelta/PPF tạo từ đĩa sạch.
- Emulator chạy thẳng bản trong `build/out/`: PCSX2/DuckStation/Flycast mở trực tiếp ISO/CUE/GDI; **RPCS3** mở thẳng thư mục game (Boot Game) chứ không cài lại bản mới mỗi lần build. Game PS3 dạng PKG thì cài **một lần** vào `../_gt_tools/`, mỗi build chỉ chép đè các file đã đổi vào đúng bản cài đó. Shader cache, bản cài và firmware của emulator để ở `../_gt_tools/`.
- Savestate PS2/PS3 nặng 30–300 MB mỗi cái: chỉ giữ một state cho mỗi màn cần vào nhanh, tên cố định.

10. Xem: `python tools/lean.py disk`. Dọn: `python tools/lean.py clean` (`--dry-run` để xem trước). `clean` chỉ xoá bản nháp đúng luật: bản sao ROM/disc/track, savestate ngoài `playtest/states/`, video, log/trace/dump > 50 MB, zip cũ, ROM test cũ, `tmp/`, ảnh chụp cũ không được `agent_playtest.tsv` dùng. Không bao giờ đụng `rom/`, `data/`, `build/out/`, `playtest/states/`, code adapter, file ở thư mục gốc. `status` có dòng `DUNG LƯỢNG:`.

## ƯU TIÊN SỐ 1 — CHẠY LIÊN TỤC TỪ PHASE A ĐẾN HẾT F5

Cả dự án là **một lần chạy**: Phase A → B → C → D → E → F1 → F2 → F3 → F4 → F5 → báo cáo cuối (mục 6) → Human QA. Agent tự làm mọi bước, kể cả 5 lượt audit, không hỏi chủ dự án. Luật chất lượng (LogoSafe, font FE, texture, an toàn dữ liệu, mọi lệnh kiểm tra) giữ nguyên.

- **Mỗi bước là một lệnh** (`lean.py`, adapter, ghi file). Mọi lệnh `lean.py` in dòng `→ TIẾP NGAY:`; làm đúng bước đó ngay. Lượt Codex kết thúc khi agent gửi tin nhắn chữ không kèm lệnh, nên tin nhắn chữ duy nhất gửi chủ dự án là báo cáo cuối (mục 6) sau F5. Trước đó không viết tóm tắt tiến độ.
- **Vị trí làm việc = `python tools/lean.py status`.** Đầu phiên, sau khi ngữ cảnh được nén, hay khi không chắc đang ở đâu: chạy `status` và làm bước nó in ra. Tóm tắt phiên trước, file JSON, zip trong `handoff/`, báo cáo và ghi chú cũ chỉ là lịch sử; chỉ tin nhắn mới nhất của chủ dự án và `status` quyết định việc tiếp theo.
- **Checkpoint tự động:** lệnh `lean.py` thay đổi trạng thái tự lưu `data/checkpoint.json`. Việc lớn không có lệnh riêng (viết adapter, chèn font, sửa một màn UI, vẽ một texture) → xong mỗi phần chạy `python tools/lean.py checkpoint "xong gì; tiếp: bước nào"`.
- **Zip của Phase E** (`lean.py handoff`) là file trung gian để chủ dự án lấy khi cần; tạo xong thì vào F1 ngay.
- **Gặp khó:** kiểm tra báo lỗi → sửa rồi chạy lại. Phân vân → chọn bản tốt nhất, ghi `DECISIONS.md` hoặc note `?`. Việc chưa làm được → ghi `KNOWN_ISSUES.md` (mục 5) rồi làm phần khác. Chạy nhiều giờ, mẻ dài, nhiều mẻ là bình thường; không giới hạn số mẻ mỗi phiên.
- **Chủ dự án nhắn giữa chừng** (link repo, thêm file, một câu hỏi): làm hoặc trả lời việc đó rồi chạy tiếp quy trình trong cùng lượt.
- **Kết thúc sớm** chỉ khi tin nhắn mới nhất của chủ dự án có chữ `DỪNG` hoặc `STOP`, hoặc khi không còn việc nào làm được (mục 5).
- **Goal của Codex:** goal do chủ dự án tự đặt bằng lệnh `/goal`. Agent không tạo goal mới và không bao giờ đặt `token_budget` cho goal. Chỉ đánh dấu goal hoàn thành khi `lean.py status` in "TRẠNG THÁI: đã tới Human QA".
- **Goal "paused" KHÔNG phải lệnh dừng (v2.2.7).** Codex tự chuyển goal sang *paused* mỗi khi một lượt bị ngắt (chủ dự án bấm Esc hay nhắn giữa chừng, một lệnh chạy quá lâu) và tự chèn các câu như "Execution is paused", "On explicit resumption…", "After explicit resumption…" vào mục Goal / Pending work. Đó là trạng thái của Codex, không phải chủ dự án bảo dừng, và agent không có công cụ để resume goal. Cách làm:
  - Có tin nhắn của chủ dự án (bất kỳ câu nào, kể cả câu hỏi "sao dừng?") = **đã resume rõ ràng**. Trả lời câu hỏi nếu có trong cùng lượt rồi chạy `python tools/lean.py status` và làm tiếp liên tục trong lượt đó; không chờ thêm lệnh `continue`, không hỏi "có làm tiếp không".
  - Không chép "paused", "Execution is paused", "explicit resumption" hay "chờ continue" vào checkpoint, PROGRESS, DECISIONS, KNOWN_ISSUES hoặc tóm tắt phiên. Ghi vị trí thật: "xong gì; tiếp: bước nào".
  - Tránh tự làm goal bị pause: không chạy lệnh chờ/poll lâu (vòng `sleep`, ngồi theo dõi build, emulator chạy nền); build/convert chạy thẳng có `timeout`, xong thì đi bước kế.
  - Báo cáo cuối (mục 6) thêm một dòng: "Nếu goal hiện *paused*, gõ `/goal resume` để Codex tự chạy lại giữa các lượt."
- **Skill retro-\*** là phương pháp làm; trình tự và lúc nhắn chủ dự án theo file này. Trong skill: "handoff" = zip của `lean.py handoff`; "report" = file trong `audit/` hoặc `docs/`; xong một lượt audit = vào lượt kế; chạy thử emulator = agent playtest ở Phase D2 (`docs/AGENT_PLAYTEST.md`, bắt buộc) rồi Human QA cho phần sâu; màn nào agent không chạy được thì ghi `NOT_RUN` kèm lý do và đưa vào `HUMAN_QA.md`. Dịch cả game và 5 lượt audit đã được yêu cầu sẵn ở đây.
- Kiểm tra nào chưa chạy được thì ghi `NOT_RUN`/UNVERIFIED rồi đi tiếp, không ghi PASS.

## 0B. Font tiếng Anh: font FE (bắt buộc)

Chữ tiếng Anh do engine render dùng font FE trong `fonts/FE5/` (đọc `fonts/FE5/README_FOR_AI.md`, công cụ `fonts/FE5/font_tool.py`). Chèn font ở mốc 3 (trước Phase B); chỉnh từng màn ở Phase D.

1. **Chỉ dùng 2 lớp: nét trắng + bóng đổ đen.** Font FE có 3 lớp: trắng (nét chữ), xám (viền bao quanh nét) và đen (bóng đổ). Lớp xám **bỏ, không dùng ở bất kỳ đâu**. `font_tool.py` đã tự bỏ lớp xám khi xuất; không dùng `--keep-edge`. Trong palette của game: màu nét = trắng, màu bóng = đen; chỗ từng là viền xám = trong suốt (màu nền).
2. **Khoảng cách chữ theo độ rộng của từng chữ FE.** Font Nhật rộng cố định (mỗi chữ một ô 8 hoặc 16 px). Đặt chữ FE vào đúng các ô đó sẽ hiện `H e l l o` thay vì `Hello`. Phải cho engine dịch con trỏ theo độ rộng (advance) của từng chữ FE (`fonts/FE5/exports/*_widths.bin`): bật hoặc viết VWF, hoặc dựng sẵn chữ thành tile theo advance. Chữ trên màn phải giống ảnh `font_tool.py preview`. Không chữa bằng cách bỏ dấu cách hay nhồi chữ.
3. **Giữ nguyên kích thước font.** Dòng cao 16 px; chiều cao và chiều rộng từng chữ giữ đúng như font gốc. **Không ép nhỏ, ép ngang, ép dọc hay kéo giãn.** Chữ không vừa khung → viết gọn lại; vẫn không vừa → **nới rộng khung** (dời cả viền, vùng xoá, vùng tô, con trỏ và các cột đi kèm). Đo theo pixel: đặt `"font_widths": "fonts/FE5/font_widths.json"` trong `data/project.json` (giới hạn khung tính bằng px) để `lean.py check` đo từng dòng; kiểm nhanh bằng `font_tool.py measure "câu" --box <px>`.
4. **Luôn thẳng hàng, cả chiều ngang lẫn chiều dọc — luật quan trọng nhất.** Mọi chữ và số trên cùng một dòng đứng trên cùng một đường chân chữ (hàng 11 của ô 16 px). Chỗ hay lệch nhất là màn chỉ số nhân vật: với `ATK: 50`, số `50` thường bị thấp hơn `ATK:` vì vị trí in số vẫn theo font Nhật → phải chỉnh để số thẳng hàng với nhãn. Tương tự với mọi cặp nhãn + số, mọi cột (tên, giá, số lượng căn cùng một mép) và khoảng cách giữa các mục menu. Kiểm **từng mục trong từng menu** và từng màn chỉ số: dựng thử bằng `font_tool.py preview "ATK: 50" --guides` theo đúng toạ độ game in, sửa đến khi thẳng. Liệt kê mọi màn này trong `HUMAN_QA.md` để người test xác nhận trong game.
5. **Bóng đổ phải là màu tối trên MỌI màn hình (lỗi chữ nhòe).** Bóng đổ của chữ FE được vẽ bằng một số màu trong bảng màu (palette) của màn đang hiện, thường là màu số 1 (đen ở palette hộp thoại). Các màn lời dẫn, intro, ending, màn có ảnh lớn thường nạp palette khác, trong đó màu số 1 lại là màu sáng → bóng hiện thành một bản sao trắng lệch 1 px và chữ trông như bị nhòe. Với **mỗi** màn/cửa sổ có chữ: đọc palette màn đó thực sự dùng và kiểm `python fonts/FE5/font_tool.py contrast --main <màu nét> --shadow <màu bóng>` (BLOCK = phải sửa). Cách sửa cho riêng màn đó: vẽ chữ bằng số màu là trắng/tối trong chính palette của màn đó (bảng `--color-map` riêng), hoặc ghi màu tối vào ô palette đó ở màn đó khi ô này không dùng cho phần khác của hình, hoặc dùng chữ không bóng (`--mono`) ở màn đó nếu engine tự vẽ bóng. **Không** sửa bằng cách bỏ bóng ở mọi nơi. Liệt kê mọi màn có palette riêng trong `HUMAN_QA.md` (mục Font).
6. Ghi credit font (Lil' Manster team) vào README phát hành.
7. **Mọi nguồn chữ VÀ SỐ phải là FE (lỗi bị bỏ sót nhiều nhất).** Game Nhật có nhiều nguồn glyph ngoài font thoại: chữ Latin full-width/half-width trong font Nhật, bảng chữ số riêng (HP, giá, Gold, số lượng, số trang, giờ chơi, damage bay lên bằng sprite), bàn phím màn đặt tên, nhãn title, chuỗi hệ thống. Phase A lập "bản đồ nguồn chữ & số" (`docs/UI_LAYOUT_GUIDE.md` mục 4), Phase D chuyển **từng nguồn** sang FE, Phase D2 chứng minh bằng ảnh chụp thật + `tools/fontscan.py` (0 tile font gốc trên màn). Menu, màn đặt tên, shop, battle mà còn chữ/số Latin gốc của bản Nhật = chưa xong.
8. **Title screen.** Logo/title art giữ nguyên (mục 0). Mọi nhãn chữ trên title (Press Start, New Game, Continue/Load, Settings/Options và mọi mục con, mọi frame nhấp nháy) phải dịch hết, không sót chữ Nhật, và **theo đúng style chữ Nhật gốc**: cùng màu/gradient, viền/bóng, chiều cao, vị trí căn, hiệu ứng chọn (đây là chỗ duy nhất được dùng màu khác trắng + đen). Thêm **một dòng `https://gametranslate.us` căn giữa màn, ngay phía trên dòng copyright**, style giống dòng copyright, vẽ ở lớp riêng (OBJ hoặc tile/tilemap trống) để không đổi byte logo; còn hiện sau vòng demo và khi quay lại title. Dòng này chủ dự án đã duyệt sẵn cho mọi game. Chi tiết: `docs/UI_LAYOUT_GUIDE.md` mục 5.1.
9. **Chữ không vừa → dựng lại layout, không vá.** Theo quy trình 8 bước và design system của `docs/UI_LAYOUT_GUIDE.md` (lưới tile flush, padding 4–5 px, nhịp dòng 16/12/11/8 px không cắt chân chữ, cột số căn phải, pool tile VWF cô lập, quét double-buffer, không lag khi chuyển mục).
10. **Text box, ngắt dòng, ngắt trang (`docs/TEXTBOX_FIT_GUIDE.md`).** Phase A đo **từng loại** text box từ code/dữ liệu ROM (không đoán): chiều rộng khả dụng theo px sau khi trừ padding/portrait/tên/icon, số dòng tối đa, ghi vào `limits` kèm `source`; `font_widths` = advance thật của font FE (VWF, không đếm ký tự); mọi biến động có độ rộng tệ nhất trong `token_widths`. Bản dịch phải: dùng hết chiều rộng dòng, ngắt ở dấu cách/dấu câu/ranh giới cụm, không cắt đôi từ/tên/thuật ngữ, không bỏ 1–2 từ mồ côi ở dòng hay trang cuối, trang kết thúc ở cuối câu khi có thể, không sang trang khi box còn chỗ, giữ ngắt trang gắn sự kiện gốc. Sửa bằng bố cục lại trước, viết gọn lại (giữ ý, giọng, mã) sau; **không** cắt nội dung, không viết tắt gượng, không thu nhỏ font. Kiểm bằng `python tools/lean.py textfit` (0 BLOCK, đã xem hết WARN) + emulator cho câu phức tạp (T15).

## 0C. Chữ trong ảnh/texture

- Logo, title art, logo series, insignia, tranh minh hoạ: **giữ nguyên** theo LogoSafe, không dịch.
- Nhãn UI vẽ sẵn bằng tile/texture (tiêu đề menu, nút, nhãn chỉ số…) được dịch: ghi vào `data/graphics_manifest.tsv` với `policy=translate_texture`, `source_asset` = PNG giải mã từ ROM sạch, `build_asset` = PNG giải mã từ ROM build.
- **Hình nền phía sau chữ phải được giữ nguyên vẹn.** Chỉ xoá đúng các pixel nét chữ Nhật (lấp lại bằng hoa văn/màu nền xung quanh), rồi vẽ chữ Anh bằng font FE (trắng + bóng đen) lên chính nền đó. **Tuyệt đối cấm** tô một lớp màu đặc (solid color) đè lên vùng chữ cũ rồi viết chữ lên trên.
- Kiểm: `python tools/lean.py texture-check <gốc.png> <build.png>` trong lúc làm; `graphics-check` ở Phase D và sau mỗi lượt audit. `SOLID_FILL` / `BACKGROUND_REPLACED` là BLOCK, sửa đến khi hết.

## 0A. Năm luật tốc độ (quan trọng nhất)

1. **Đơn vị làm việc là MẺ, không phải câu.** Mỗi mẻ ~500 dòng (`batch_size` trong `data/project.json`). Dịch hết cả mẻ rồi mới kiểm. Dịch trọn mẻ trong một lần.
2. **Máy kiểm, không đọc lại bằng tay.** Sau khi dịch xong mẻ: `lean.py check` → sửa đúng các dòng BLOCK **một lần** → `lean.py merge`. Không đọc lại các dòng không bị báo.
3. **Câu đã `done` không mở lại**, trừ khi: script báo lỗi, glossary/brief đổi một thuật ngữ, file audit hoặc bugs.tsv chỉ đích danh.
4. **Phân vân thì chọn bản tốt nhất và đi tiếp.** Ghi `?` + lý do ngắn ở cột note (ví dụ `? không rõ ai nói`). Không research thêm, không cân nhắc dài cho một câu. Audit chéo sẽ xử lý các dòng `?`.
5. **Chạy liền các mẻ.** Chỉ có các dòng `merge`/`progress` in ra, không có tin nhắn giữa các mẻ hay các phase. Làm đến khi `lean.py next` báo HẾT rồi sang ngay phase kế, cứ thế đến hết F5 (mục ƯU TIÊN SỐ 1). Mốc 1–3: `lean.py progress --done N --note "..."` ngay khi xong; mốc 4–10 và việc đẩy lên GitHub do lean.py tự làm (mục 7).

## 1. Các phase

| Phase | Việc | Xong khi |
|---|---|---|
| A. Setup | `python tools/lean.py init`. Ghi link repo tiến độ (chủ dự án đưa) vào `progress_repo_url` trong `data/project.json` (mục 7). Xác định game/hệ/revision, ghi hash ROM sạch vào `data/project.json`. Viết adapter trong `adapter/` (giải mã, xuất text, chèn text, build) theo `docs/TECH_GUIDE.md`. Xuất **toàn bộ text do font/engine render** (không gồm bitmap/tile/logo) ra `data/master.tsv` theo thứ tự chơi; lập `data/graphics_manifest.tsv` cho logo/title art/ảnh chữ, mỗi dòng có scene/speaker/kind. Viết `GAME_BRIEF.md` + `data/glossary.tsv` (research web tối đa ~1–2 giờ). | master đủ mọi nguồn chữ (thoại, NPC, shop, battle, item/skill, menu, tên địa điểm, credits); round-trip extract→insert chưa dịch cho ROM giống hệt bản gốc; logo/title art được bảo vệ |
| B. Dịch | Vòng mẻ ở mục 2 cho đến khi `next` báo HẾT. Rồi `next --flags` để sửa các dòng flag (1 vòng). | `todo = 0`, flag còn lại có note lý do |
| C. Đọc giọng 1 lượt | `lean.py scenes --kind dialogue` → đọc lướt từng file cảnh trong `review/` (chỉ phần English). Chỉ sửa lỗi rõ: sai giọng, sai xưng hô, mâu thuẫn tên/thuật ngữ, câu cụt nghĩa. Ghi sửa vào `audit/voice_fixes.tsv` → `lean.py apply audit/voice_fixes.tsv --tag voice`. **Một lượt duy nhất.** | đã đọc hết các cảnh một lần |
| D. Chèn + build | Adapter chèn text render từ master vào ROM (ghi đè `build/out/`, tên cố định, mục 0D), sửa font/UI/tràn khung theo mục 0B và TECH_GUIDE mục 3–4 (từng menu, màn chỉ số thẳng hàng), dịch texture theo mục 0C, **không thay logo/title art nếu không được phê duyệt**, tạo patch từ ROM sạch. Chạy `graphics-check`. Adapter xuất dump đọc lại từ ROM build → `lean.py readback build/readback.tsv`. Viết `HUMAN_QA.md` (mẫu tạo sẵn khi `init`): mọi menu, màn chỉ số, texture đã dịch, cảnh nên chơi trước. Layout UI theo `docs/UI_LAYOUT_GUIDE.md`. Text box/ngắt dòng/ngắt trang theo `docs/TEXTBOX_FIT_GUIDE.md`: `lean.py textfit` → đọc `audit/textfit_fix.tsv` → `apply ... --tag textfit` → viết gọn những câu còn BLOCK. | readback 0 lệch; graphics-check 0 BLOCK (gồm texture); patch áp lên ROM sạch ra đúng ROM build; `textfit` 0 BLOCK; dựng thử các màn UI thẳng hàng; `HUMAN_QA.md` đủ mục |
| D2. Agent playtest (bắt buộc) | Build có font FE + bản dịch nháp đầy đủ → agent **tự chơi thử trong emulator** theo `docs/AGENT_PLAYTEST.md`: title (không sót chữ Nhật ở mọi mục, style giống chữ Nhật gốc, dòng `https://gametranslate.us` căn giữa trên copyright), intro, màn đặt tên, menu chính + mọi tab, mọi con số, màn chỉ số, shop, battle, thoại, text box (câu dài nhất, nhiều trang nhất, biến dài nhất — T15), save/load, hiệu năng chuyển mục. Mỗi màn: chụp ảnh thật, đối chiếu font FE (fontscan + so ảnh ×3 với `font_tool.py preview` + kiểm pixel), sai thì sửa → build lại → chơi lại. Ghi `audit/agent_playtest.tsv` → `python tools/lean.py playtest`. Emulator chạy bằng script, mỗi lệnh có `timeout`, không chạy nền. | `playtest` exit 0 (không còn `todo`/`FAIL`; PASS/FIXED đều có ảnh); màn agent không chạy được ghi `NOT_RUN` + lý do và có trong `HUMAN_QA.md` |
| E. Bàn giao | `lean.py check --all` → `lean.py handoff` (zip trong `handoff/`, để chủ dự án lấy khi cần) (handoff tự đánh dấu mốc 5 và đẩy lên GitHub). **Vào ngay F1.** | zip tạo xong |
| F. 5 lượt audit (agent tự làm) | Ngay sau E, agent tự audit **toàn văn bản dịch 4 lượt** (F1–F4, skill **/Audit toàn văn bản dịch game**) rồi **1 lượt /Retro Translation 4-Step Audit** (F5), theo mục 8. Mỗi lượt: ghi `audit/audit<N>_changes.tsv` + `audit/AUDIT_REPORT_<N>.md` → `apply audit/audit<N>_changes.tsv --tag audit<N>` (F5: `audit4step`) → `check --all` → build lại (Phase D, kiểm lại readback/graphics-check) → `handoff` (tự đánh dấu mốc 6…10 và đẩy lên GitHub). Các lượt chạy liền nhau. | đủ 5 lượt, mọi thay đổi đã apply, build lại sạch |
| G. Human QA (sau F5) | Sau F5: in báo cáo cuối (mục 6) = thông báo hoàn tất. Người test chơi thật theo `HUMAN_QA.md` (agent đã tự chơi thử phần cơ bản ở D2; người test chơi sâu), gửi `bugs.tsv`. Sửa bug, build lại, **chạy lại agent playtest cho màn của từng bug**, handoff lại; lặp đến khi chủ dự án xác nhận xong → `progress --done 11 --note "..."`. | bug status `fixed`, chủ dự án xác nhận |
| H. Đóng gói phát hành | Theo yêu cầu chủ dự án: patch cuối, README, checksum. → `progress --done 12 --note "..."`. | chủ dự án duyệt |

Project đang dở theo v1.1: `python tools/lean.py migrate --catalog <đường dẫn catalog.tsv cũ>` rồi vào Phase B. Giữ nguyên bản Anh đã có.

## 2. Vòng mẻ (Phase B)

```
python tools/lean.py next            # in tên mẻ (vd B0007), file đọc và file ghi
# đọc batches/pending/B0007.tsv, viết batches/pending/B0007.out.tsv
python tools/lean.py wrap  B0007     # chỉ khi project bật auto_wrap
python tools/lean.py check B0007     # sửa các dòng BLOCK trong .out.tsv một lần
python tools/lean.py merge B0007     # BLOCK còn lại → flag, mẻ chuyển sang done/
```

**File mẻ** (`B0007.tsv`, chỉ đọc): `id scene speaker kind ctx dup_of jp en note`.
- `ctx=1`: dòng ngữ cảnh đã dịch từ trước, chỉ để đọc. Không ghi vào .out.
- `dup_of` có giá trị: câu trùng với dòng khác, sẽ tự điền. Không ghi vào .out, **trừ khi** ngữ cảnh này cần bản dịch khác (khi đó ghi dòng đó, note `ok:diff`).

**File kết quả** (`B0007.out.tsv`): mỗi dòng `id<TAB>en<TAB>note`. Không chép lại cột jp.
- Viết cả file một lần, hoặc 2–3 lần ghi nối tiếp nếu mẻ dài. Không sửa từng dòng một.
- Phiên bị ngắt giữa chừng: `next` sẽ trả lại đúng mẻ đó; chỉ ghi nối các id còn thiếu.
- `en` = `=` nghĩa là giữ nguyên JP (chỉ dùng cho ký hiệu/âm thanh không cần dịch).
- Không có TAB hay xuống dòng thật trong ô; xuống dòng/sang trang dùng đúng mã của project (mặc định `[n]`, `[p]`).

**BLOCK** (phải sửa): có `graphic/logo/title_art` trong batch; thiếu bản dịch, còn chữ Nhật, thiếu/thừa mã điều khiển, tràn chiều rộng/số dòng, EN giống hệt JP. Mã điều khiển lệch có chủ đích → note `ok:tokens`.
**WARN** (không bắt buộc sửa trong mẻ): số không khớp, thiếu thuật ngữ glossary, ký tự full-width, cùng JP khác EN.

## 3. Luật dịch

- **Nghĩa trước, giọng sau, chữ cuối.** Đúng ai làm gì với ai, phủ định, điều kiện, số lượng, mệnh lệnh. Rồi mới đến giọng nhân vật. Không dịch từng chữ.
- Đọc cả cảnh trong mẻ trước khi dịch, nhất là các dòng `ctx` và lời đáp qua lại. Giọng nhân vật theo `GAME_BRIEF.md`.
- Thuật ngữ, tên riêng, địa danh, item, skill, trạng thái: theo `data/glossary.tsv`. Gặp thuật ngữ mới lặp lại nhiều lần → thêm vào glossary ngay (1 dòng), không cần hỏi.
- Mã chèn tên/đồ/số (`[name:1]`, `[item]`, `[num]`): giữ đủ, đặt đúng vị trí ngữ pháp tiếng Anh. Câu chung kiểu "Got [item]!" phải đúng với mọi item.
- Không cắt ý để vừa khung. Tràn thì viết lại gọn hơn hoặc để wrap/sang trang. Khung quá nhỏ cho mọi cách viết → ghi `KNOWN_ISSUES.md`, xử lý ở Phase D.
- Không bịa giới tính, quan hệ, lore khi JP không nói rõ; giữ mơ hồ như bản gốc.
- Câu NPC lặp theo cờ (trước/sau sự kiện) là các dòng khác nhau; dịch theo đúng thời điểm của dòng đó.
- Placeholder gốc của game (あいてむ043...) → `Item 043`, không tự chế tên thật.
- Viết tắt bắt buộc (khung tên item/skill ngắn): dùng một kiểu thống nhất, ghi glossary.
- Bẫy RPG thường gặp: thứ tự Yes/No và lựa chọn mặc định; phân biệt các câu shop (không đủ tiền / túi đầy / không mua được / không bán được); tên trạng thái giống nhau ở battle, menu và mô tả item; đơn vị tiền thống nhất toàn game.
- Bẫy Tactics: ai bắn ai trúng/né; lệnh đánh/rút/bảo vệ; điều kiện thắng/thua giữ đủ số turn, đối tượng.

## 4. An toàn dữ liệu (không thương lượng)

- Không sửa ROM/disc sạch trong `rom/`. Mọi build sinh từ ROM sạch + adapter, chạy lại được bằng 1 lệnh.
- Vì build luôn tạo lại được, **không giữ bản build cũ và không sao chép ROM/disc làm backup** (mục 0D).
- Không sửa tay `data/master.tsv` hàng loạt bằng replace-all; sửa qua `.out.tsv` hoặc file `apply`.
- Không xoá **dòng text thực sự** khỏi master. Dòng text không có caller/không dùng vẫn giữ (`unused?`) và vẫn dịch. Riêng asset đồ họa **không phải text**: lưu ở `graphics_manifest.tsv`, không tính vào tiến độ dịch. Nếu master cũ chứa `graphic`, dùng `quarantine-graphics` để backup và di chuyển, không mất dữ liệu.
- Ghi quyết định thay đổi thuật ngữ/quy ước vào `DECISIONS.md` (1 dòng).

## 5. Không hỏi — gặp chỗ không làm được

Agent tự quyết, không hỏi chủ dự án. Gặp việc không làm được (thiếu một file phụ, một phần ROM chưa giải mã được, một màn UI chưa sửa được): thử hết hướng trong TECH_GUIDE, ghi `KNOWN_ISSUES.md` (đã thử gì, còn thiếu gì) và `lean.py checkpoint`, rồi **làm tiếp mọi phần còn lại**. Kết thúc sớm chỉ khi không còn việc nào làm được (ví dụ không có ROM sạch, hoặc ROM không khớp hash đã ghi, thì không thể bắt đầu) hoặc khi tin nhắn mới nhất của chủ dự án có chữ `DỪNG`/`STOP`; lý do ghi trong báo cáo cuối (mục 6). Lần chạy bình thường kết thúc sau F5 (Human QA).

## 6. Báo cáo

- Trong lúc chạy (A → F5): **không có báo cáo**. Chỉ các dòng lệnh tự in (`merge`, `progress`, `check`, `handoff`). Không viết tổng kết phase, không "bàn giao công đoạn".
- **Một báo cáo duy nhất ở cuối, sau F5** (tiếng Việt, ngắn): tên zip bàn giao mới nhất, % hoàn thành, số flag/`?` còn lại, 5 lượt audit (số dòng đã soát, số dòng sửa, lỗi chính mỗi lượt), kiểm tra đã chạy và **chưa chạy** (ghi thật, không ghi PASS cho thứ chưa chạy), hạn chế đã biết, việc chủ dự án cần làm ở Human QA (cảnh/route/menu nên chơi thử trước).
- Kết thúc sớm theo mục 5: báo cáo này ghi rõ đã thử gì, còn thiếu gì.
- **Playtest hai tầng.** Agent tự chơi thử phần cơ bản (Phase D2 + hồi quy sau F5, `docs/AGENT_PLAYTEST.md`) và ghi `audit/agent_playtest.tsv`; người test chơi sâu theo `HUMAN_QA.md`. Báo cáo cuối có thêm dòng `AGENT PLAYTEST:` của `lean.py status`, các màn đã sửa nhờ tự chơi thử (FIXED) và các màn `NOT_RUN`/`KNOWN_ISSUE`. Báo cáo cuối kèm đường dẫn file này và chép dòng `GitHub:` và dòng `DUNG LƯỢNG:` của `lean.py status` (PROGRESS.md đã lên GitHub hay chưa; project nặng bao nhiêu so với ngân sách).

## 7. Tiến độ trên web — `PROGRESS.md` (lean.py tự lo phần lớn)

Web gametranslate.us đọc `PROGRESS.md` trong **repo GitHub riêng tư của game** mỗi giờ: vẽ 12 phòng tiến độ và **ghi translation log công khai** mỗi khi thấy mốc mới hoặc note mới. Log chỉ có dòng cho những gì đã **lên GitHub**: đánh dấu ở máy mà không đẩy, hoặc dồn 10 mốc đẩy một lần ở cuối, thì log chỉ còn một dòng "Stages 1–10 done". Vì vậy từ v2.2.6:

- **Đẩy lên GitHub là tự động.** Mọi lệnh ghi `PROGRESS.md` tự commit + push đúng file đó (clone riêng `../<tên-repo>-progress`, tự clone từ `progress_repo_url`). Nếu push lỗi (mạng, quyền), lệnh **không dừng**: in CẢNH BÁO, ghi lỗi, và **mọi lệnh `lean.py` sau đó tự đẩy lại** (cách nhau ≥ 5 phút). Không thử cách push khác, không `git` tay, cứ làm tiếp bước kế. `python tools/lean.py status` có dòng `GitHub:` cho biết đã lên chưa; báo cáo cuối chép nguyên dòng này.
- **Mốc 4–10 tự đánh dấu**, kèm 1 câu tiếng Anh cho người chơi có số liệu thật:
  - Phase B: cứ **10 mẻ merge** và khi merge mẻ cuối, `merge` tự đẩy số dòng + câu "N of M lines are translated so far".
  - Mốc 4: khi `scenes` mở Phase C (hết todo). Mốc 5: `handoff` của Phase E.
  - Mốc 6–10: `handoff` sau mỗi lượt audit (đếm theo `apply --tag audit1…audit4`, `audit4step`; câu note ghi số dòng lượt đó đã sửa).
  - Human QA: `handoff` sau khi sửa bug tự ghi "N issues reported by playtesters are fixed…" (đếm dòng `fixed` trong `bugs.tsv`).
- **Mốc 1–3 do agent đánh dấu, đúng lúc từng mốc xong** (không dồn), mỗi mốc 1 lệnh:
  ```
  python tools/lean.py progress --done 1 --note "One short English line for players."
  ```
  Thiếu `--note` thì lệnh tự viết câu mặc định; câu riêng cụ thể hơn thì tốt hơn (vd `The script is out: 9,400 lines, including every shop and the bestiary.`). `next` **từ chối tạo mẻ dịch** khi mốc 3 chưa đánh dấu.
- **Không nhảy cóc:** từ mốc 3 trở đi chỉ đánh dấu mốc kế tiếp; `apply --tag auditN` bị từ chối nếu `handoff` của bước trước chưa chạy (mốc chưa lên). Project đang chạy dở khi đổi sang v2.2.6: một lần `progress --done <mốc thật> --catch-up --note "..."`.
- **Note thêm khi có tin mới cho người chơi** (không đổi mốc): `python tools/lean.py progress --note "The second route is being checked in game."`. 1 câu tiếng Anh ≤ 200 ký tự, như nói với người chơi; không tên file, đường dẫn, offset, ROM/adapter/CRC, không spoiler, không hứa ngày. Lệnh tự chặn câu tiếng Việt/Nhật hoặc có chi tiết kỹ thuật. Mỗi note mới = một dòng mới trong translation log.
- **Repo GitHub này chỉ chứa `PROGRESS.md`. Không bao giờ** `git add .`, không push ROM/disc, master, glossary, pilots, adapter, build, patch, zip, ảnh, save hay bất kỳ file nào khác; không `git init`/`git remote add` trong thư mục project với link repo này. Lệnh tự huỷ nếu thấy file khác đang được stage.
- `status` in `CHƯA CÓ progress_repo_url` → nếu chủ dự án đã đưa link repo GitHub của game thì ghi ngay vào `progress_repo_url` trong `data/project.json` (Phase A). Không tick mốc chưa thật sự xong; kiểm tra chưa chạy thật thì chưa tick.

| Mốc trên web | Tick khi (`--done` = số mốc) | Phase |
|---|---|---|
| 1. Reverse engineering | ROM sạch đúng game/hệ/revision, hash đã ghi; adapter giải mã được text: bảng mã, pointer/entrypoint, nén, mã điều khiển | A (nửa đầu) |
| 2. Script extraction | Phase A xong: master đủ mọi nguồn chữ do engine render, `graphics_manifest.tsv` đã kiểm kê, round-trip extract→insert chưa dịch ra ROM giống bản gốc, có `GAME_BRIEF.md` + glossary | A |
| 3. English font | Font FE (mục 0B) đã chèn: chỉ nét trắng + bóng đen, con trỏ đi theo độ rộng từng chữ (không còn `H e l l o`), cỡ chữ giữ nguyên; ảnh dựng thử vài câu khớp `font_tool.py preview`; giới hạn khung theo pixel trong `project.json` đã theo font này. Làm ở bước này, **trước Phase B**; chỉnh từng màn UI để Phase D | sau A, trước B |
| 4. Batch translation | Tự đánh dấu khi `scenes` mở Phase C (todo = 0). Trong lúc dịch, `merge` tự đẩy số dòng mỗi 10 mẻ | B |
| 5. Full draft | Phase C, D, D2, E xong: đọc giọng 1 lượt, build từ ROM sạch, `graphics-check` 0 BLOCK, readback 0 lệch, `texture-check` 0 BLOCK, menu/màn chỉ số dựng thử thẳng hàng (mục 0B), `textfit` 0 BLOCK, **agent playtest D2 xong** (`lean.py playtest` exit 0), `HUMAN_QA.md` đã viết, **zip bàn giao bản dịch đã tạo** (`handoff` tự đánh dấu) | C, D, E |
| 6. QA pass 1 | Agent tự audit **lượt 1** (skill **/Audit toàn văn bản dịch game**, mục 8) đã apply (`--tag audit1`), `check --all`, build lại, handoff lại | F1 |
| 7. QA pass 2 | Như trên, **lần 2** (`--tag audit2`) | F2 |
| 8. QA pass 3 | Như trên, **lần 3** (`--tag audit3`) | F3 |
| 9. QA pass 4 | Như trên, **lần 4** (`--tag audit4`) | F4 |
| 10. Final 4-step audit | Skill **/Retro Translation 4-Step Audit** (1 lần) đã apply (`--tag audit4step`), build lại, handoff lại | F5 |
| 11. Human QA | Người thật chơi thử theo `HUMAN_QA.md`; mọi dòng `bugs.tsv` đã `fixed`, build lại, **chủ dự án xác nhận** Human QA xong. Chỉ tick khi chủ dự án nói | G |
| 12. Packaging for release | Gói phát hành (patch, README, checksum) xong và chủ dự án duyệt | H |

Thứ tự cố định và chạy liền: mốc 5 (bàn giao bản dịch) → F1–F5 (mốc 6–10, agent tự làm liền) → Human QA (mốc 11). Mốc 11 và 12 chỉ tick khi chủ dự án xác nhận.

## 8. Cách tự audit (Phase F, agent tự làm cả 5 lượt)

Mỗi lượt là một lần đọc **lại toàn bộ** văn bản đã dịch, không chỉ những dòng lượt trước đã sửa. Dùng skill **/Audit toàn văn bản dịch game** cho F1–F4 và **/Retro Translation 4-Step Audit** cho F5 nếu môi trường có (Claude Code: gọi skill; Codex: đọc file SKILL.md nếu có trong máy). Không có skill thì làm theo checklist dưới đây. Các lượt chạy liền nhau, không hỏi.

- **Cách đọc:** đi theo scene từ đầu đến cuối `data/master.tsv` (hoặc `lean.py scenes`), từng khối ~250–300 dòng, so JP ↔ EN. Đọc **hết**; lượt nào cũng ghi số dòng đã đọc trong `AUDIT_REPORT_<N>.md`. Không được ghi "0 thay đổi" nếu chưa đọc hết.
- **File thay đổi** `audit/audit<N>_changes.tsv`: `id  en_old  en_new  reason` (giống HANDOFF_SPEC mục 2). Thuật ngữ đổi toàn game → thêm `glossary_changes.tsv` và cập nhật glossary/pilots trước khi apply.
- **Trọng tâm từng lượt** (luôn soát cả lỗi chung: sai nghĩa, sót ý, thêm ý, sai người nói/người nghe, mã điều khiển, chữ Nhật sót, tràn khung):

| Lượt | Trọng tâm thêm |
|---|---|
| F1 | Nghĩa JP → EN từng câu: phủ định, điều kiện, số lượng, ai làm gì với ai, câu bị dịch ngược ý |
| F2 | Tên, thuật ngữ, glossary; xưng hô và giọng từng nhân vật giữ nhất quán cả game |
| F3 | Cốt truyện và mạch: route/nhánh, lộ thân phận đúng lúc, không mang kiến thức game khác vào, các câu lặp theo cờ đúng thời điểm |
| F4 | Tiếng Anh tự nhiên: câu cứng/máy móc, chính tả, thống nhất US English, câu ghép từ token đọc trôi, menu/help/item gọn và đúng; ngắt dòng/ngắt trang tự nhiên (chạy `textfit`, xem hết WARN, không còn từ/trang mồ côi) |
| F5 | 4 bước của Retro Translation 4-Step Audit: (1) JP-EN, (2) story/lore, (3) kỹ thuật: build + `check --all` + `textfit` + readback + độ rộng khung với tên dài nhất, (4) đối kháng: giả định báo cáo trước sai, tìm lỗi sót do sửa hàng loạt, token dính chữ, khoảng trắng đôi, màn hình chật nhất, chữ/số lệch hàng (mục 0B), texture còn nền gốc (mục 0C); (5) chạy lại agent playtest hồi quy trên build mới (`docs/AGENT_PLAYTEST.md` mục 1), màn nào agent không chạy được thì ghi vào `HUMAN_QA.md` |

- Sau mỗi lượt: `apply` → `check --all` (sửa BLOCK) → build lại (ghi đè `build/out/`) → `readback` → `graphics-check` → `handoff` (tự đánh dấu mốc, tự đẩy GitHub, tự dọn bản nháp) → vào lượt kế tiếp ngay.
