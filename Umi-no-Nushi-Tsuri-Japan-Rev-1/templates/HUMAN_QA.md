# HUMAN QA — danh sách chơi thử cho người test

> Agent đã tự chơi thử phần cơ bản ở Phase D2 (`audit/agent_playtest.tsv`, ảnh trong `playtest/shots/`). Người test chơi sâu hơn và xác nhận lại; các dòng agent ghi `NOT_RUN`/`KNOWN_ISSUE` được chép vào mục 0 dưới đây để xem trước.

Agent viết file này ở Phase D và cập nhật sau mỗi lượt audit. Người test chơi ROM build, ghi lỗi vào `bugs.tsv`
(`where` = đúng tên mục dưới đây). Ảnh chụp màn hình đặt cạnh `bugs.tsv`.

Build: `<tên file ROM build>`  ·  CRC32: `<...>`  ·  Patch: `<tên patch>`

## 0. Các màn agent chưa tự chơi thử được (NOT_RUN / KNOWN_ISSUE)
<!-- agent chép từ audit/agent_playtest.tsv: check_id, màn, lý do -->

## 1. Boot và title
- [ ] Game khởi động, logo/title art y hệt bản gốc (không bị thay, lệch màu, mất tile)
- [ ] Mọi nhãn/mục con của title đã sang tiếng Anh, không sót chữ Nhật; style giống chữ Nhật gốc (màu, viền, cỡ, hiệu ứng chọn)
- [ ] Dòng `https://gametranslate.us` căn giữa, ngay trên dòng copyright, không đè logo; vẫn còn sau vòng demo
- [ ] Intro/opening: không còn chữ Nhật, chữ không nhòe

## 2. Font FE (mọi màn có chữ)
- [ ] Chữ liền nhau như "Hello", không thành "H e l l o"
- [ ] Không có viền xám quanh chữ: chỉ nét trắng + bóng đen
- [ ] Chữ không bị ép nhỏ/ép dẹt/kéo dài; dòng dài nhất vẫn nằm trong khung
- [ ] Chữ hoa, chữ thường, chữ có đuôi (g j p q y) không bị cắt
- [ ] Menu, màn đặt tên, shop, battle: chữ VÀ SỐ đều là font FE, không còn chữ/số Latin gốc của bản Nhật
- [ ] Thoại/mô tả: không tràn box, không cắt chữ, không 1–2 từ mồ côi ở dòng/trang cuối, trang không dừng giữa câu vô cớ; thử tên nhân vật dài nhất
- [ ] Chữ không bị nhòe ở các màn có palette riêng (lời dẫn, intro, ending, credits, màn ảnh lớn): bóng chữ là màu tối, không thành bản sao trắng lệch 1 px
<!-- agent liệt kê từng màn có palette riêng -->

## 3. Menu và màn chỉ số — kiểm TỪNG mục (thẳng hàng ngang và dọc)
<!-- agent liệt kê đủ mọi menu/tab/màn chỉ số của game, mỗi mục một dòng -->
- [ ] `<Menu chính>`: từng mục thẳng cột, khoảng cách đều
- [ ] `<Màn chỉ số nhân vật>`: số cùng dòng chân chữ với nhãn (`ATK: 50` — số 50 không thấp hơn `ATK:`), cột số căn phải thẳng
- [ ] `<Item / Skill / Shop>`: tên dài nhất, giá, số lượng thẳng cột
- [ ] `<Save / Load>`: câu hỏi, Yes/No căn giữa

## 4. Chữ trong ảnh/texture đã dịch (policy translate_texture)
<!-- agent liệt kê từng asset: asset_id, ở đâu -->
- [ ] `<asset_id>` tại `<màn>`: nền/hoa văn phía sau chữ còn nguyên, không có mảng màu đặc đè lên

## 5. Thoại và cảnh cần chơi trước
<!-- agent ghi: cảnh mở đầu, cảnh có câu dài nhất, route/nhánh, cảnh có tên tự đặt, các dòng còn note `?` -->
- [ ] `<cảnh>`: lý do nên xem

## 6. Trận đánh, shop, sự kiện đặc biệt
- [ ] `<...>`
