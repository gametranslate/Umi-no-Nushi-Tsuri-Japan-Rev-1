# RPG Translation Standard v2.3.0 (Lean · LogoSafe · FE font · Agent Playtest · TextFit · One Draft) — hướng dẫn cho chủ dự án

## Mới ở v2.3.0: một bản nháp, có ngân sách dung lượng

Lý do: dịch một game 1 MB mà workspace lên hơn 100 GB. Agent cứ mỗi lần thử lại là sinh thêm một bản ROM/disc, một thư mục ảnh, video, trace log, zip bàn giao, và không xoá bản nào.

Luật mới (`AGENTS.md` mục 0D), đứng ngang luật bảo vệ logo:
- **Một build duy nhất** ở `build/out/`, tên cố định, ghi đè mỗi lần build. Không còn `game_v1 … game_v300`, `_fix`, `_old`, `_bak`. Build luôn tạo lại được từ ROM sạch nên không cần giữ bản cũ.
- ROM test (nhảy thẳng vào màn) ở `build/test/`, tên cố định theo mục đích; chỉ giữ 6 file mới nhất.
- **Cấm sao chép** ROM/disc, `rom/`, `build/`, `playtest/` hay cả project để "backup" hay "thử".
- File tạm (track disc tách ra, ảnh trung gian, dump bộ nhớ, trace) chỉ ở `tmp/`; tự xoá ở mỗi lần bàn giao.
- Playtest: mỗi màn chỉ giữ ảnh lần chụp mới nhất; không quay video, không lưu từng frame; trace/log giới hạn 200 MB và xoá ngay sau khi đọc.
- Emulator, core, toolchain cài **một lần** ở `../_gt_tools/`, ngoài project, dùng chung mọi game.
- Game đĩa lớn: giải nén đĩa **một lần** vào `cache/` (không bị xoá khi bàn giao). Emulator mở thẳng bản build trong `build/out/`; RPCS3 mở thẳng thư mục game, không cài lại mỗi lần build.
- Zip bàn giao: chỉ giữ 2 zip mới nhất.
- **Ngân sách dung lượng**: game cartridge 1 GB + 3 × ROM sạch (game 1 MB ≈ 1 GB). Game đĩa (≥ 256 MB) 2 GB + 3 × đĩa sạch: PS1 700 MB ≈ 4 GB, PS2/PS3 4 GB ≈ 14 GB. "3 ×" là đủ chỗ cho đĩa sạch + một bản build + một bản giải nén đĩa trong `cache/`. Đổi được bằng `disk_budget_mb` trong `data/project.json`. Mọi lệnh `lean.py` đo cả project. Vượt thì tự dọn bản nháp; dọn xong vẫn vượt thì **dừng lệnh** và in thư mục/file lớn nhất, agent phải xoá thứ thừa rồi mới làm tiếp. Agent không được tăng ngân sách để lách.
- `python tools/lean.py status` có dòng `DUNG LƯỢNG:`; báo cáo cuối chép dòng này.

Lệnh mới:
- `python tools/lean.py disk`: project nặng bao nhiêu, thư mục nào nặng, bản nháp nào xoá được, 8 file lớn nhất.
- `python tools/lean.py clean --dry-run`: xem sẽ xoá gì, chưa xoá.
- `python tools/lean.py clean`: xoá bản nháp. Chỉ xoá: bản sao ROM/disc/track ngoài `rom/` và `build/out/`, savestate ngoài `playtest/states/`, video, log/trace/dump > 50 MB, zip cũ, ROM test cũ, `tmp/`, ảnh chụp cũ không dùng. **Không bao giờ** đụng `rom/`, `data/`, `build/out/`, `playtest/states/`, code adapter, file nằm ở thư mục gốc.

**Dọn project đang phình (vd 100 GB):**
1. Chép đè `AGENTS.md`, `docs/`, `tools/`, `templates/`, `tests/` vào project (không đè `data/`, `rom/`, `adapter/`).
2. Tự chạy `python tools/lean.py clean --dry-run` để xem trước, rồi `python tools/lean.py clean`.
3. Chạy `python tools/lean.py disk`. Thứ còn nặng mà không phải bản nháp (thường là emulator cài trong project, thư mục ảnh lạ, bản sao cả project) sẽ hiện trong danh sách file lớn nhất; xoá tay hoặc để agent xoá ở bước sau.
4. Gửi agent:
> Cập nhật lên kit v2.3.0: đọc AGENTS.md mục 0D (một bản nháp). Sửa adapter để build ghi đè `build/out/` với tên cố định, ROM test vào `build/test/`, file tạm vào `tmp/`; sửa script playtest để xoá thư mục ảnh của kịch bản trước khi chụp; chuyển emulator/công cụ ra `../_gt_tools/`. Chạy `python tools/lean.py disk`, xoá mọi thứ thừa nó liệt kê đến khi dưới ngân sách, rồi làm tiếp từ chỗ dở theo `lean.py status`, không hỏi.


## Khác gì v1.1
| v1.1 | v2 |
|---|---|
| Đơn vị là từng câu, mỗi câu 20 cột + gói ngữ cảnh riêng | Đơn vị là mẻ ~500 dòng theo cảnh; mỗi câu chỉ cần `id, en, note` |
| 4 lượt đọc tay cho mọi câu | Dịch + đọc cả cảnh 1 lượt; script kiểm mã điều khiển, chữ Nhật sót, tràn khung, số, thuật ngữ; 1 lượt đọc giọng cuối game; audit chéo bởi Claude |
| 28 bảng TSV, 120 tính năng UNVERIFIED, 7 bảng research | 1 master.tsv + 1 glossary.tsv + 1 GAME_BRIEF.md |
| Không có định nghĩa "xong", luật toàn "không được..." | Mỗi phase có điều kiện xong rõ; câu `done` không mở lại |
| Phân vân → research/QA thêm | Phân vân → chọn bản tốt nhất, note `?`, đi tiếp |
| Câu trùng dịch lại từng lần | Câu trùng dịch 1 lần, tự điền phần còn lại |

Những gì giữ nguyên: ROM sạch bất biến, build từ script, adapter riêng mỗi game, giữ mã điều khiển, không cắt ý để vừa khung, giữ giọng nhân vật, không bịa lore, báo thật phần chưa kiểm.

## Quan trọng: bảo vệ logo / title art

- **Không dịch logo ảnh thành text**. Giữ nguyên logo gốc, kể cả khi logo chứa chữ Nhật. Không tự vẽ hoặc tạo logo English nếu chưa được chủ dự án cung cấp file thay thế.
- Ảnh/logo/tile chữ ghi riêng trong `data/graphics_manifest.tsv`, tuyệt đối không vào `data/master.tsv` hay batch dịch. Menu do font engine render thì vẫn dịch.
- ROM cũ bị lẫn dòng `kind=graphic`: sao lưu, chạy `python tools/lean.py quarantine-graphics`, rồi sửa **adapter đã từng chèn plain text đè lên logo** nếu có; kit không thể tự khôi phục lỗi đã build trong ROM.
- Trong `data/project.json` đặt `graphics_inventory_state=inventoried` sau khi ghi đủ manifest; nếu game thật sự không có ảnh raster thì `no_graphics_confirmed`. Mặc định `unverified` sẽ chặn handoff. Trước bàn giao phải chạy `python tools/lean.py graphics-check` (ảnh logo trong game do người test xem ở Human QA); thiếu file xác minh → UNVERIFIED, không được tự nhận đạt.

## Chạy liên tục bằng Goal của Codex

Bật một lần trên máy: trong Codex gõ (hoặc nhờ Codex chạy) `codex features enable goals`, hoặc thêm vào `~/.codex/config.toml`:

```toml
[features]
goals = true
```

Mở lại Codex. Mỗi game dán một lần:

> /goal Đưa dự án tới Human QA theo AGENTS.md: dịch hết mọi mẻ, làm Phase C–E (gồm D2: tự chơi thử trong emulator theo docs/AGENT_PLAYTEST.md) và 5 lượt audit F1–F5, xác nhận bằng `python tools/lean.py status` in "TRẠNG THÁI: đã tới Human QA"; giữ mọi luật LogoSafe, font FE, texture và mọi lệnh kiểm tra; không hỏi; tự chơi thử phần cơ bản, tự đối chiếu font FE và tự sửa trước handoff; việc chưa làm được thì ghi KNOWN_ISSUES.md rồi làm phần khác.

Goal phải do chính bạn gõ `/goal …`, không kèm giới hạn token. Gõ `/goal` để xem goal đang chạy.

**Goal bị "paused" (v2.2.7).** Mỗi khi bạn bấm Esc, nhắn tin lúc model đang chạy, hoặc một lệnh chạy quá lâu, Codex tự chuyển goal sang *paused* và ngừng tự chạy giữa các lượt. Model không tự resume được (công cụ của nó chỉ đánh dấu goal xong hoặc bị chặn). Cách xử lý:
- Gõ `/goal resume` (hoặc bấm Resume). Goal chạy lại và Codex tự đi tiếp giữa các lượt.
- Từ v2.2.7, mọi tin nhắn của bạn cũng được model coi là lệnh chạy tiếp: nó làm tiếp trong lượt đó, không đòi thêm `continue`. Nhưng muốn Codex tự chạy qua đêm thì vẫn cần `/goal resume`.
- `python tools/lean.py status` có dòng `GOAL:` nhắc model điều này mỗi lần nó xem vị trí.

## Mới ở v2.2.9 (text box · ngắt dòng · ngắt trang)

`docs/TEXTBOX_FIT_GUIDE.md` + lệnh `python tools/lean.py textfit`:
- Agent đo **kích thước thật** từng loại text box từ code/ROM (chiều rộng khả dụng theo px sau khi trừ padding/portrait/tên/icon, số dòng tối đa), ghi vào `data/project.json` kèm nguồn đo. Đo chữ theo px của font FE, không đếm ký tự.
- `textfit` xét **cả đoạn** và bắt: tràn ngang/dọc (kể cả khi biến như tên nhân vật/item/số dài nhất), xuống dòng sớm, khoảng trống thừa, 1–2 từ mồ côi ở dòng/trang cuối, ngắt câu hoặc ngắt trang vụng, trang thừa. Nó tự gợi ý bố cục lại (chỉ dời chỗ xuống dòng/sang trang, không đổi chữ) vào `audit/textfit_fix.tsv`; câu vẫn không vừa thì agent viết gọn lại, giữ ý và giọng nhân vật, không cắt nội dung, không viết tắt, không thu nhỏ font.
- Ngắt trang gắn sự kiện gốc (đổi portrait, chờ, hiệu ứng) được giữ nguyên.
- `handoff` từ chối khi còn tràn chữ, biến chưa đo, hoặc trang mồ côi. Câu phức tạp được agent xem trực tiếp trên emulator (mục T15 của playtest).

## Mới ở v2.2.8 (layout UI · agent tự playtest · title chuẩn)

**1. Hướng dẫn redesign layout UI** — `docs/UI_LAYOUT_GUIDE.md` (agent mở ở Phase D): khi nào phải dựng lại layout, quy trình 8 bước/màn, design system (lưới tile flush, padding 4–5 px, nhịp dòng 16/12/11/8 px không cắt chân chữ, cột số căn phải, màu nền/bóng), **bản đồ nguồn chữ & số** (nguồn hay bị sót font gốc), mẫu layout từng loại màn (title, intro, save, đặt tên, thoại, menu, shop, battle, minigame), 6 lớp tối ưu VWF (hết lag 200×, hết chớp rác, hết chồng tile, chống treo do tràn stack), 11 nhóm lỗi kinh điển và checklist 10 điểm. Ví dụ thật từ Magical Houshin (GBA) nằm trong `docs/case_studies/`.

**2. Agent tự chơi thử (bắt buộc, Phase D2)** — `docs/AGENT_PLAYTEST.md`. Sau khi font FE đã chèn và bản dịch nháp xong, agent tự chạy game bằng emulator có script, tự chụp màn hình, tự so với font FE và tự sửa, **trước** khi giao bạn:
- Title: không sót chữ Nhật ở mọi mục (Start/New Game/Continue/Load/Settings…), nhãn dịch theo đúng style chữ Nhật gốc (màu, viền, cỡ, hiệu ứng); có dòng `https://gametranslate.us` căn giữa ngay trên dòng copyright.
- Intro không sót chữ Nhật.
- Menu, màn đặt tên, **mọi con số**, shop, battle: đều là font FE chứ không phải chữ/số Latin gốc của bản Nhật. Agent đối chiếu 3 lớp: `tools/fontscan.py` (dò tile font gốc còn trên màn), so ảnh chụp phóng ×3 với `font_tool.py preview`, kiểm pixel (lớp xám, bóng, baseline, khoảng cách).
- Kết quả ghi `audit/agent_playtest.tsv` (mỗi mục có ảnh chụp thật); `python tools/lean.py playtest` kiểm; `handoff` từ chối nếu còn mục `FAIL`; `status` có dòng `AGENT PLAYTEST:`.
- Sau F5 và sau mỗi đợt sửa `bugs.tsv`, agent chơi lại các màn liên quan. Bạn vẫn chơi Human QA như cũ nhưng không còn phải bắt lại các lỗi cơ bản.
- Máy chạy Codex cần có emulator chạy được bằng script (mGBA + Lua cho GBA/GB, BizHawk cho SNES/GBA/PSX, hoặc core libretro chạy bằng Python). Không có thì agent ghi `NOT_RUN` + lý do và báo trong báo cáo cuối. Có thể để savestate/save thật trong `playtest/states/` để agent vào nhanh shop/battle.

**Áp dụng cho project đang dở:** chép đè `AGENTS.md`, `docs/`, `tools/`, `templates/`, `tests/` (không đè `data/`, `rom/`, `adapter/`), rồi gửi agent:
> Cập nhật lên kit v2.2.9: đọc lại AGENTS.md (mục 0B điểm 7–10, Phase D2), docs/UI_LAYOUT_GUIDE.md, docs/TEXTBOX_FIT_GUIDE.md và docs/AGENT_PLAYTEST.md; đo lại text box vào data/project.json, chạy `python tools/lean.py textfit` và sửa; chạy `python tools/lean.py playtest` để tạo audit/agent_playtest.tsv, tự chơi thử theo đó, sửa hết rồi làm tiếp từ chỗ dở theo `lean.py status`, không hỏi.

## Mới ở v2.2 (font FE · không hỏi · checkpoint · playtest chuyển sang Human QA)

**1. Font FE cho mọi chữ tiếng Anh** (`fonts/FE5/`, luật đầy đủ ở `AGENTS.md` mục 0B):
- Chỉ dùng 2 lớp: nét trắng và bóng đổ đen. Lớp xám bao quanh viền chữ bỏ, không dùng. Công cụ đã tự bỏ lớp xám khi xuất font.
- Khoảng cách chữ theo độ rộng từng chữ FE (VWF), không theo ô cố định của font Nhật, để chữ hiện `Hello` chứ không phải `H e l l o`.
- Giữ nguyên chiều cao và độ rộng của font: không ép nhỏ, ép ngang, ép dọc. Chữ không vừa thì viết gọn hoặc nới rộng khung.
- Chống chữ nhòe: bóng chữ dùng một số màu trong palette của màn đang hiện. Ở màn lời dẫn/intro/ending số màu đó có thể là màu sáng, bóng thành bản sao trắng lệch 1 px. Agent kiểm palette từng màn có chữ (lệnh `font_tool.py contrast`) và sửa riêng màn đó.
- Luật quan trọng nhất: luôn thẳng hàng cả ngang lẫn dọc. Ví dụ `ATK: 50`: số 50 phải cùng hàng với `ATK:` (font FE hay bị lệch số xuống dưới). Agent kiểm từng mục trong từng menu và màn chỉ số.

**2. Chữ trong ảnh/texture** (`AGENTS.md` mục 0C): nhãn menu vẽ sẵn bằng ảnh được dịch thì hình nền phía sau phải giữ nguyên vẹn. Tuyệt đối cấm tô một lớp màu đặc đè lên rồi viết chữ. Lệnh `python tools/lean.py texture-check <gốc.png> <build.png>` tự chặn lỗi này. Logo, title art, minh hoạ vẫn giữ nguyên như cũ.

**3. Không hỏi, chạy đến Human QA, tự lưu checkpoint:** quy tắc này đứng trên mọi quy tắc khác của handoff. Agent không hỏi lại bạn, làm theo quy trình liền một mạch đến hết lượt audit cuối, tới Human QA. Mọi lệnh của `lean.py` tự lưu `data/checkpoint.json`; mất kết nối thì phiên sau chạy `lean.py status` và làm tiếp đúng chỗ đó. Agent chỉ nhắn bạn một lần: khi dự án đã tới bước Human QA.

**4. Playtest (đã đổi ở v2.2.8, xem mục "Mới ở v2.2.8"):** ~~agent không chơi thử~~ → agent tự chơi thử phần cơ bản, người test chơi sâu. Ở Phase D agent viết `HUMAN_QA.md`: danh sách từng menu, màn chỉ số, texture đã dịch, title và các cảnh nên chơi trước. Bạn (hoặc người test) chơi theo danh sách đó và ghi lỗi vào `bugs.tsv`.

**Áp dụng cho project đang dở:** chép đè `AGENTS.md`, `docs/`, `tools/`, `templates/`, `tests/` và thư mục mới `fonts/` vào project (không đè `data/`, `rom/`, `adapter/`, `SRW_LIBRARY/`). Rồi gửi agent:
> Cập nhật lên kit v2.2: đọc lại AGENTS.md (mục 0B font FE, 0C texture, ƯU TIÊN SỐ 1), chuyển chữ tiếng Anh sang font FE nếu chưa dùng, rồi làm tiếp từ chỗ dở theo `lean.py status`, chạy một mạch đến Human QA, không hỏi.

## Cài vào project
1. Giải nén vào **thư mục gốc** của project game (cùng chỗ Codex mở). `AGENTS.md` phải nằm ở gốc để Codex tự nạp.
2. Project cũ theo v1.1: đổi tên thư mục kit cũ thành `REFERENCE_v1/` (hoặc xoá), thay `AGENTS.md` cũ bằng file mới.
3. Chép ROM Nhật sạch vào `rom/`.

## Câu lệnh giao cho Codex

Từ v2.1.2 agent **chạy một mạch** từ Phase A đến hết 5 lượt audit (F5), tự audit, và chỉ nhắn bạn **một** báo cáo cuối khi tới **Human QA**.

**Game mới:**
> Bắt đầu dịch [GAME] [HỆ] [REVISION] theo AGENTS.md. ROM sạch ở rom/. Repo tiến độ: https://github.com/gametranslate/<Tên-Repo> (chỉ đẩy PROGRESS.md). Chạy một mạch từ Phase A đến hết F5 (5 lượt audit), không hỏi, tới Human QA. Chữ tiếng Anh dùng font FE (fonts/FE5) theo mục 0B.

**Project đang dở:**
> Chuyển project sang AGENTS.md v2: `python tools/lean.py migrate --catalog <đường dẫn catalog.tsv cũ>`, rồi làm tiếp từ Phase B đến hết F5 theo AGENTS.md, chạy một mạch tới Human QA.

**Tiếp tục sau khi bị ngắt** (hết ngữ cảnh, hết lượt, tắt máy):
> Tiếp tục theo AGENTS.md: chạy `python tools/lean.py status` rồi làm đúng bước nó in ra, chạy một mạch đến hết F5.

**Nếu agent nhắn tiến độ giữa chừng:**
> Làm tiếp theo AGENTS.md mục ƯU TIÊN SỐ 1: chạy `python tools/lean.py status` và làm bước nó in ra, liên tục đến hết F5.

**Sau khi bạn chơi thử (Human QA):**
> Sửa hết bugs.tsv theo AGENTS.md Phase G, build lại, handoff lại. (Khi bạn xác nhận xong: `python tools/lean.py progress --done 11 --note "Playtesting is finished."`.)

## Mẹo cho Codex
- Nếu bản Codex của bạn có chỉnh mức suy nghĩ (reasoning effort): để **medium** khi dịch (Phase B, C), **high** khi giải mã/hack ROM (Phase A, D). Mức cao khi dịch chính là nguyên nhân "dịch 10 câu rồi nghĩ".
- Mẻ chạy ổn thì tăng `batch_size` trong `data/project.json` lên 800–1000.
- Muốn xem tiến độ bất cứ lúc nào: `python tools/lean.py status`.
- Muốn xem project nặng bao nhiêu: `python tools/lean.py disk`.

## Vòng làm việc
1. Codex chạy một mạch Phase A → F5 (tự tạo zip trong `handoff/` và tự làm 5 lượt audit), chỉ nhắn bạn một lần khi tới Human QA.
2. Bạn chơi thử ROM build theo `HUMAN_QA.md`, ghi lỗi hiển thị/freeze/crash vào `bugs.tsv` (mẫu có sẵn).
3. Đưa `bugs.tsv` cho Codex (Phase G). Lặp lại đến khi sạch.

## Tiến độ trên web gametranslate.us (v2.1.1)

Mỗi game đang dịch có 1 repo GitHub **riêng tư** chỉ chứa đúng 1 file `PROGRESS.md`. Web đọc file này mỗi giờ, vẽ 12 phòng tiến độ và ghi translation log (mỗi mốc mới hoặc note mới đã lên GitHub = một dòng log). Codex viết file bằng `python tools/lean.py progress` và **chỉ đẩy file đó** lên GitHub. Bảng "đến bước nào thì đánh dấu mốc nào" nằm ở `AGENTS.md` mục 7.

**Chuẩn bị 1 lần cho mỗi game:**
1. Tạo repo riêng tư trên GitHub, ví dụ `gametranslate/El-Dorado-Gate-Volume-7` (để trống, không cần file nào).
2. Trong Game requests (WordPress) › Edit game › ô GitHub repository: điền tên repo đó.
3. Đưa link repo cho Codex trong câu lệnh bắt đầu (Codex ghi vào `progress_repo_url` trong `data/project.json`). Máy chạy Codex cần đăng nhập được GitHub (git push). Không có thì lean.py ghi lỗi và tự thử lại ở các lệnh sau; nếu cả dự án không push được, bạn tự Upload `PROGRESS.md` lên repo (ghi đè file cũ).

**12 mốc và ai làm:**

| Mốc | Xong khi | Ai |
|---|---|---|
| 1–4 | Giải mã → xuất script → font tiếng Anh → dịch hết các mẻ | Agent, tự chạy |
| 5 | Bàn giao bản dịch (zip trong `handoff/`), vào F1 ngay | Agent, tự chạy |
| 6–9 | 4 lượt **/Audit toàn văn bản dịch game** (agent tự audit, tự apply, build lại) | Agent, tự chạy |
| 10 | 1 lượt **/Retro Translation 4-Step Audit** | Agent, tự chạy → **gửi báo cáo cuối** |
| 11 | Human QA: bạn chơi thử theo `HUMAN_QA.md` (agent đã tự chơi thử phần cơ bản ở D2), agent sửa hết `bugs.tsv`, bạn xác nhận | Bạn + agent |
| 12 | Đóng gói phát hành | Agent, bạn duyệt |

Từ v2.2.6, `lean.py` **tự đẩy** `PROGRESS.md` lên GitHub ở mỗi lần ghi, tự đánh dấu mốc 4–10 (kèm 1 câu có số liệu cho người chơi) và cứ 10 mẻ dịch lại đẩy số dòng. Agent chỉ tự đánh dấu mốc 1–3 (`next` không cho dịch nếu chưa đánh dấu). Push lỗi thì các lệnh sau tự đẩy lại; `python tools/lean.py status` có dòng `GitHub:` cho bạn xem đã lên chưa. Bạn không cần nhắc.

**Muốn sửa dòng ghi chú hiện trên web** (tiếng Anh, 1 câu, công khai):
> `python tools/lean.py progress --note "The second route is being checked in game."` (tự đẩy lên GitHub)

Lưu ý: repo GitHub của game **chỉ nhận `PROGRESS.md`**. Không đưa ROM, master, glossary, adapter, patch hay file nào khác lên đó.
