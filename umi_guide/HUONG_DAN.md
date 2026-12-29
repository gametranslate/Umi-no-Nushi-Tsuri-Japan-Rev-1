# Umi no Nushi Tsuri – Bộ hoàn chỉnh: Guide + bài Patch + YouTube (23/12/2026)

## Trong bộ này có gì

| Thư mục | Nội dung | Hướng dẫn chi tiết |
|---|---|---|
| `1_guide/` | 5 trang guide, thẻ cho trang Guides, 48 ảnh map/con vật, 5 ảnh og + ảnh bìa, `preview/` để xem thử offline | `1_guide/HUONG_DAN_DANG_BAI.md` |
| `2_patch_post/` | Bài patch `post.html`, ảnh, file patch zip v1.0 | `2_patch_post/HUONG_DAN_DANG_POST.md` |
| `4_youtube/` | Video 21 phút 48 giây, thumbnail bạn gửi (thu về 1280×720), phụ đề `.srt` | Mục YouTube bên dưới |
| `data/` | Số liệu đọc từ ROM và nguồn tham khảo | `data/ROM_TABLES.md`, `data/sources.md` |

Không có trang Missables như bộ ONI: game này không có gì mất vĩnh viễn. Thay vào đó là Fish List và Animal Guide.

## Thứ tự đăng

**Cách nhanh:** nén cả thư mục `umi_guide_complete` thành zip (hoặc dùng luôn file zip đã gửi), vào Posts › Import bundle, bấm Upload and check, đọc lại rồi bấm Publish everything.

**Đăng tay:**
1. Up ảnh trong `1_guide/maps/`, `1_guide/og/` và `2_patch_post/media/`. HTML đang trỏ `/wp-content/uploads/2026/12/`; nếu up sang tháng 1 thì Ctrl+H đổi thành `/2027/01/`.
2. Đăng bài patch, slug `umi-no-nushi-tsuri-english-patch`.
3. Đăng 5 trang guide, trang cha trước.
4. Chèn `hub-card.html` vào trang Guides, cạnh các thẻ đang có.

## YouTube (GT Posts Kit 2.61.0 trở lên)

- `youtube-video.mp4` (1080p, 295 MB) và `youtube-thumbnail.png` đã nằm sẵn trong `4_youtube/`. Tiêu đề, mô tả (có mốc chương) và tag nằm trong `bundle.json`.
- Đọc lại Description ở màn kiểm tra trước khi publish.
- Sau khi đăng: **Open the comment** → ⋮ → Pin.
- Phụ đề đã hiện sẵn trong hình. `subtitles-en.srt` để up thêm vào YouTube Studio nếu muốn khán giả bật tự dịch.
- Giọng đọc là giọng máy (Kokoro).

## Khác với bộ mẫu ONI

- Đầu file `post.html` của ONI dính một đoạn chú thích bị hỏng, làm trình duyệt bỏ qua màu và khung của cả bài nếu dán nguyên file. Bài này đã bỏ đoạn đó. Nên kiểm tra lại bài ONI trên site.
- Mục "Controls added by the patch" đổi thành "Controls worth knowing" vì bản dịch không thêm nút mới.
- Icon đầu trang guide là con cá thay cho bản đồ kho báu.

## Độ tin cậy

- **Đọc từ ROM:** 1.792 điểm câu, cỡ cá, giờ cắn câu, mồi, cần, lưỡi câu, giá, hàng tiệm, chỉ số và vùng yếu điểm của 35 con vật, luật nâng cấp thuyền, đồng hồ khát, độ căng dây.
- **Chạy thử trong giả lập:** tên bí mật Funetaro, lời giải phòng bạch tuộc (chạy đủ các bước từ đầu tới cuối), cửa ra vào, vị trí nhân vật.
- **Theo người chơi Nhật (có gắn nhãn Public guides):** điều kiện mở phần kết là đủ 108 loài rồi save và load lại.
- GameFAQs chỉ có trang thông tin phát hành, không có guide cho game này.

## Đã kiểm tra

- 5 trang guide và bài patch ở 1000–1100 px và 375 px: không lỗi JavaScript, không ảnh hỏng, không link chết trong trang, không tràn ngang. Tick giữ nguyên sau khi tải lại và dùng chung giữa các trang.
- Patch trong zip vá lên ROM gốc ra đúng CRC32 `18EAF46A`.
- **Chưa làm:** đăng thử lên site thật, xem thẻ trong trang Guides hiện tại, chơi tự nhiên từ đầu đến cuối, máy thật, Mesen/bsnes.
