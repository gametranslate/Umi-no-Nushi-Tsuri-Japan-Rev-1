# HUMAN QA — danh sách chơi thử cho người test

> Agent đã tự chơi thử phần cơ bản ở Phase D2 (`audit/agent_playtest.tsv`, ảnh trong `playtest/shots/`). Người test chơi sâu hơn, ghi lỗi vào `bugs.tsv` (`where` = đúng tên mục dưới đây).

Build: `Umi no Nushi Tsuri (English).sfc`  ·  CRC32: `87B9C47A`  ·  Patch: `Umi no Nushi Tsuri (English).ips` (áp lên bản Japan Rev 1, CRC32 C985F568)

## 0. Các màn agent chưa tự chơi thử được (NOT_RUN / KNOWN_ISSUE)
- [ ] Bắt chúa tể biển rồi về nhà bằng đường chơi thật (4 cảnh kết riêng + cảnh kết chung ở nhà Hiroki: agent đã xem bằng cờ RAM, chữ và khung đúng)
- [ ] Chơi tự nhiên từ đầu: cá cắn câu thật, bán cá, ngủ nhà trọ, đi thuyền ra khơi, mua thuyền
- [ ] Máy thật/flashcart (ROM 3 MB LoROM, FastROM, SRAM 8 KB)

## 1. Boot và title
- [ ] Logo/title art y hệt bản gốc
- [ ] Nhãn "Start" cùng kiểu nét trắng với chữ はじめる
- [ ] Dòng `https://gametranslate.us` căn giữa ngay trên copyright, còn sau vòng demo
- [ ] Lời dẫn đầu game: không còn chữ Nhật, chữ không nhòe

## 2. Font FE (mọi màn có chữ)
- [ ] Chữ liền nhau như "Hello", không viền xám, không bị ép/kéo
- [ ] Đuôi chữ g j p q y không bị cắt
- [ ] Menu, đặt tên, shop, battle: chữ VÀ SỐ đều là FE
- [ ] Thoại không tràn khung; thử tên 8 chữ W
- [ ] Màn có palette riêng: lời dẫn (nền tối), cá treo trên dây (nền trời), chọn file (nền gỗ), bảng xếp hạng

## 3. Menu và màn chỉ số — kiểm TỪNG mục
- [ ] Chọn file: 4 ô (trống và đã lưu), Start / Erase a record, Yes / No
- [ ] Đặt tên: bàn phím, xoá, End
- [ ] Khung trạng thái: Stamina / Money / Species, số căn phải
- [ ] Menu: Fish, Bait, Tackle, Eat, Items, Net (Creel, Cooler)
- [ ] Bait, Lures, Flies, Rods, Sinkers, Hooks, Floats, Baskets, Rigs, Food, Items
- [ ] Lưới/thùng cá: Holds 10/20/40, số từng cỡ, Total
- [ ] Sổ câu: mục lục 7 vùng, bản đồ (tên cá, mũi tên), trang cá (Caught/Record/Rate/Habits/Dishes), dấu BIG
- [ ] Bảng xếp hạng 7 giải/kỷ lục
- [ ] Bảng đen gia đình: gõ chữ hoa/thường/số, xuống dòng, xoá

## 4. Chữ trong ảnh/texture đã dịch
- [ ] `title_start` tại title
- [ ] `icon_stereo`, `icon_mono` tại Items
- [ ] `stamp_big` tại trang cá trong sổ câu
- [ ] Biển Inn, Bait, Fish và cờ ICE ở bến; đầu báo FISHING NEWS; dấu YUU trên phong bì

## 5. Thoại và cảnh cần chơi trước
- [ ] Mở đầu với Hiroki
- [ ] Báo つり新聞 (từng số), 5 bức thư, bản đồ hải tặc
- [ ] Bắt cá: cá con, cá lớn, kỷ lục mới, cá sổng, đứt dây
- [ ] Bắt cá cờ xanh (chúa tể của em trai) rồi về nhà

## 6. Trận đánh, shop, sự kiện đặc biệt
- [ ] Trận với thú/quái: Fight, Eat, Feed, Flee; cho ăn để làm bạn
- [ ] Tackle shop, Fish Shop, Inn: mua, bán, thiếu tiền, đầy túi
- [ ] Động hải tặc: đọc thần chú

## 7. Tốc độ và hiển thị (bản 23/12)
- [ ] Hộp thoại: chữ phủ kín khung, bấm một lần hiện hai dòng mới, không trang nào chỉ còn 1–2 chữ
- [ ] Tốc độ gõ chữ vừa ý khi không tua nhanh; giữ A hiện gần như ngay
- [ ] Ra vào nhà, đổi khu vực, quăng câu, mở sổ câu: nhanh, không chớp rác
- [ ] Nghe nhạc và tiếng động sau mỗi lần đổi khu vực, quăng câu, bắt cá: không mất tiếng, không rè
- [ ] Bấm nhanh qua lại trong mọi menu: không chồng chữ, không sót chữ cũ

## 8. Khung đã nới/dời theo góp ý 23/12
- [ ] Màn chọn hồ sơ: Start, Erase a record, chọn người, hỏi xoá Yes/No
- [ ] Màn đặt tên: đi hết 4 mép bảng chữ, xoá, End
- [ ] Yes/No: nộp cá dự giải, thuyền, nhà trọ, Fish Shop, Give; và các câu hỏi trong cảnh truyện (chưa chụp được cảnh truyện)
- [ ] Gặp thú: Menu cao bằng khung trạng thái, Eat rồi quay lại không hở nền
- [ ] Tackle shop: Items và Lunch, con trỏ thẳng hình
- [ ] Thoại sau khi lấp đầy khung (bản này): không chữ nào bị cắt giữa từ, không trang nào chỉ có 1–2 chữ

## 9. Bản v1.0 (23/12, sau 5 lượt audit)
- [ ] Đặt tên em trai là `Funetaro`: có 1000 yên và gần đủ cần câu
- [ ] Tiệm cá: khung Yes/No bên phải, thẳng hàng; khung Give thẳng mép phải với khung danh sách
- [ ] Phòng bạch tuộc: làm theo lời giải trong guide
- [ ] Đủ 108 loài, save rồi load lại: cảnh sinh em bé có tự mở không (guide đang ghi theo người chơi Nhật)
