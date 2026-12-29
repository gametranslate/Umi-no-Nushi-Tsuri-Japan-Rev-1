# KNOWN ISSUES

- Save của bản Nhật mở được, nhưng tên nhân vật và lời nhắn trên bảng đen gõ bằng kana sẽ hiện sai chữ; nên bắt đầu file mới.
- Tên cá dài trên bản đồ sổ câu bị viết tắt (vd "B. Trevally"); trang cá vẫn ghi đủ tên.
- Hình cá đếm số trong khung lưới và Fish Shop có thân dạng vảy trắng/xanh thay vì xám đặc: màu xám cũ nay là màu bóng chữ, bảng màu khung không còn ô trống.
- NOT_RUN: chưa phá đảo tự nhiên từ đầu đến cuối. Cả 5 cảnh kết (4 nhân vật + cảnh kết chung) đã chạy và chụp trong emulator, nhưng vào bằng cách đặt cờ RAM, chưa phải bằng đường chơi thật.
- NOT_RUN: chưa thử trên máy thật.
- Còn khoảng 0,3–1 giây chờ khi đổi nhạc (vào game, quăng câu, mở sổ câu): giới hạn đường truyền sang chip âm thanh. Đã nhanh hơn bản gốc 35–65%.
- Savestate tạo từ bản trước vẫn chạy, nhưng còn giữ ảnh cũ và phần nạp nhạc chậm tới khi khởi động lại máy; save trong game (Jizo) dùng bình thường.
- Hoa văn hình núi trên mái nhà trọ, tờ thư pháp và tranh cá treo tường giữ nguyên: là hình trang trí, không đọc được thành chữ.
- v1.1: sửa treo máy khi load savestate trên bsnes (RetroArch). Bản Nhật gốc cũng bị. Savestate tạo từ v1.0 dùng tiếp được.
- State lưu đúng lúc đang nạp nhạc (màn hình chuyển cảnh) có thể làm sai vài byte mẫu âm thanh (tiếng rè nhỏ) tới lần nạp sau; không treo.
- Đường tải nhanh (DMA kênh 1, chép khối SPC) đã chạy trên snes9x, bsnes, mednafen (libretro). NOT_RUN: máy thật, Mesen.

## Chờ sửa ở bản kế tiếp (sửa cùng một lần)

- [CHỜ KHÁCH] Hình vân gỗ ở màn chọn nhân vật và các menu khác bị nát, xảy ra cả khi không load savestate (khách báo, bsnes trên RetroArch, v1.1). Trong ảnh khách, chữ, khung và nhân vật đúng; chỉ tile vân gỗ sai (VRAM byte 0x7000 trở đi, nguồn D6:E000, khóa C8:C15C). Chưa tái hiện được trên bsnes, snes9x2010, Mesen 2.2.1; chưa rõ nguyên nhân. Đang chờ savestate của khách.
- [ĐÃ CÓ CÁCH SỬA, CHƯA PHÁT HÀNH] File .ips của v1.0 và v1.1 không ghi khoảng 392.000 byte 0 ở phần ROM nới từ 2 MB lên 3 MB. Patcher không tự xóa trắng phần nới sẽ để rác ở đó, làm nát chữ (giả lập trên Mesen). Nguyên nhân: hàm `ips()` trong `adapter/build.py` coi phần nới là đã bằng 0 nên bỏ qua. Cách sửa: ghi đủ mọi byte từ 2 MB trở đi, và phát hành thêm .bps để patcher tự kiểm ROM gốc. Bản mẫu và script: `patch/` (ra đúng ROM 87B9C47A).
