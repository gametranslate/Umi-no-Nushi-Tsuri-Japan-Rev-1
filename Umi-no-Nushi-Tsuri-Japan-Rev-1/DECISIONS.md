# DECISIONS

| Ngày | Quyết định | Thay cho |
|---|---|---|
| 2026-12-22 | Emulator thử: core snes9x (libretro) chạy headless bằng Python, `adapter/playtest.py`, để ngoài project ở `../_gt_tools/` | EmuHawk |
| 2026-12-22 | ROM nới 2 MB → 3 MB: engine VWF ở bank B5 (bank trống của bản gốc), font C0–C3, text C4–C6, ảnh/tile đã dịch từ C7 | nhét chữ Anh vào chỗ text Nhật |
| 2026-12-22 | Màn giấy, sổ câu, bảng đen: chữ một màu, không bóng. Các màn này trừ màu cả lớp chữ nên bóng sẽ hiện thành vệt sáng | nét + bóng |
| 2026-12-22 | Palette màn "cá treo trên dây" (87:FE78): đổi màu 2 (ô không dùng) sang gần đen để bóng chữ tối | bóng trùng màu trời |
| 2026-12-22 | Hình cá đếm số trong lưới (-20, -50…): thân cá thành màu đen vì dùng chung màu bóng chữ | thân cá xám |
| 2026-12-22 | Chữ số trong menu giữ ô 8 px như bản gốc; độ rộng thật của số FE là 7 px nên chỉ dư 1 px, cột số luôn thẳng | số VWF |
| 2026-12-22 | Tên cá trên bản đồ sổ câu cao 8 px nên dùng chữ 5×7 riêng, ghép theo độ rộng từng chữ; font FE cao 16 px không vừa | FE |
| 2026-12-22 | Tên người chơi tối đa 8 chữ (bộ nhớ gốc 8 ô); tên mặc định của bố là Katsuhiro (9 chữ) vẫn vừa | - |
| 2026-12-22 | Bỏ trợ từ/đơn vị không có trong tiếng Anh: 才, 位, 尾, 様. Bảng xếp hạng chỉ hiện số thứ tự | dịch từng chữ |
| 2026-12-22 | 沿岸 Inshore, 沖島 Near Isle, 離島 Far Isle, 外洋 Open Sea, 磯 Rocky Shore (nhãn đầu khung ghi Shore vì ô 48 px) | - |
| 2026-12-22 | Logo つり新聞, logo title, tem thư, tranh minh hoạ giữ nguyên (LogoSafe); chỉ dịch nhãn はじめる, ステレオ/モノラル, con dấu 大物 | - |
| 2026-12-22 | Dòng https://gametranslate.us nằm ở lớp BG2 (bản gốc tắt lớp này ở title), không đổi tile logo/nền | vẽ vào nền |
| 2026-12-22 | Hình cá đếm số: thân cá vẽ bằng vảy trắng/xanh (`ui.scales`), giữ mắt cá | thân cá đen |
| 2026-12-22 | T393 dùng chung cho lưỡi câu và mồi giả nên viết "You put on the …" | "Hook is now …" |
| 2026-12-22 | Ảnh UI để kiểm lỗi: `adapter/gallery.py` + `adapter/gallery_html.py`; đổi tileset thì chạy `adapter/mkstates.py` trước khi chụp | - |
| 2026-12-23 | Hộp thoại: lấp đầy dòng (dòng đầu 192 px, sau đó 184 px vì ô cuối là ▼); câu có tên/số do engine xuống dòng lúc chạy theo tên thật | chia đều các dòng |
| 2026-12-23 | Mỗi lần bấm cuộn hai dòng mới (bản gốc: một dòng) | cuộn từng dòng |
| 2026-12-23 | Gõ chữ 2 chữ/frame, giữ A/B 8 chữ/frame (trước: 1 chữ/2 frame) | - |
| 2026-12-23 | Tải nhanh (`adapter/speed.asm`): 141 khối ảnh/bản đồ hay dùng có sẵn bản đã giải nén ở bank C9–DE, còn lại dùng bộ giải nén viết lại; kiểm bằng `adapter/lztest.py` | giải nén gốc |
| 2026-12-23 | Nạp nhạc/tiếng nhanh (`adapter/sound.asm`): lệnh $9A của trình điều khiển SPC thành chép khối; savestate bản cũ tự dùng đường gốc (cờ $1EFE); kiểm bằng `adapter/sndtest.py` | - |
| 2026-12-23 | Chủ dự án yêu cầu dịch nhãn còn sót: つり新聞 → FISHING NEWS, 遊 → YUU, 宿 → Inn, 釣 → Bait (mặt biển 12 px không đủ cho Tackle), 魚 → Fish, 氷 → ICE. Thay quyết định LogoSafe ngày 22/12 cho riêng các nhãn này; logo title vẫn giữ | giữ nguyên |
| 2026-12-23 | Không có video, không có lời thoại thu âm (126 mẫu âm thanh xem bằng phổ: nhạc cụ, sóng, chim, tiếng động); mở đầu/demo không có chữ → không cần phụ đề | - |
| 2026-12-23 | Màn chọn hồ sơ: khung dưới rộng đủ 32 ô (yêu cầu chủ dự án); chữ bắt đầu cùng cột với chữ trong khung nhân vật | khung 26 ô |
| 2026-12-23 | Màn đặt tên: ô chữ 24×24 px, chữ vẽ sẵn (`ui.py`), lề 4 phía bằng nhau | chữ dồn lên trên |
| 2026-12-23 | Yes/No có 4 chỗ (bảng YNWin ở B5:BFE0): thoại thường = trên khung thoại; Give = góc phải trên (ẩn khung Give lúc hỏi); Fish Shop = trên khung giá; tiệm đồ câu = chỗ cũ vì bên dưới là danh sách hàng. Cờ ở $1EFC | một chỗ |
| 2026-12-23 | Menu gặp thú, Give cao bằng khung trạng thái; Food/Items trong tiệm rộng bằng khung Tackle | - |
| 2026-12-23 | Hộp thoại: mỗi dòng lấy hết số từ còn vừa (bỏ cách chia đều); câu nào lẻ 1–2 chữ ở trang cuối thì viết lại câu. Kiểm bằng `adapter/boxfit.py` (đo) và `adapter/dlgtrace.py` (engine thật, mọi câu) | chia đều để tránh lẻ chữ |
| 2026-12-23 | Số và đơn vị (100 yen, 5.3 m) không bị tách dòng: mã 0x60 là khoảng trắng không ngắt | - |
| 2026-12-23 | Sửa engine: từ đứng ngay sau tên/số chèn vào không còn bị cắt giữa từ ở mép khung (`WordWrap`) | - |
| 2026-12-26 | v1.1: vòng chờ lệnh của trình điều khiển SPC viết lại, phía CPU tự khớp lại số đếm khi SPC đi trước (`adapter/spcfix.py`, build.py gọi sau asar). bsnes lưu state giữa lệnh `bbc $F4.7,-` nên load xong SPC nhận một lệnh ma, CPU chờ mãi | - |
- Tên bí mật: bản Nhật đặt tên em trai là ふね太郎 thì được sẵn đồ + 1000 yên (81:98EB). Bàn phím Anh không gõ được chữ Nhật, nên đổi tên so sánh thành `Funetaro` (đúng 8 chữ).
- 2026-12-23: khung Give = cột 19..28 (mép phải bằng khung danh sách, chỗ của Yes/No khi hỏi tặng); Yes/No tiệm cá = cột 23..28, hàng 2..10 (cao bằng khung Home), theo ảnh chủ dự án đánh dấu.
- 2026-12-23: v1.0 đóng gói từ build 18EAF46A. Guide, bài patch, video dựng bằng `adapter/site/` và `adapter/video/`; số liệu guide đọc bằng `adapter/guide_data.py`, `foegrid.py`, `octopus.py`, `npctalk.py`, `doors.py`. Mốc 11, 12 chờ chủ dự án xác nhận.
