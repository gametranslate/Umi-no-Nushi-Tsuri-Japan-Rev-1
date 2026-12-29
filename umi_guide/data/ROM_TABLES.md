# Bảng dữ liệu trong ROM (Japan Rev 1, CRC32 C985F568)

| Bảng | Địa chỉ | Định dạng |
|---|---|---|
| Cá | 87:C219−19h, 33 byte × 113 | +00 cỡ thường, +02 cỡ tối đa (word) · +08/+09 độ sâu · +0B bit3 đêm, bit4 ngày, bit5 gai · +10 sức kéo · +14 độ căng khởi đầu (số bit) · +17 nhóm mồi (word) |
| Điểm câu | 87:9800+200h×(khu−1): loài · 87:A600: X · 87:B400: Y | 256 word mỗi khu; loài = số thứ tự + 1 |
| Cần câu | 86:899E−8, 12 byte | +02 tầm dây · +03/+04 loài hợp · +07 cỡ cá (0–3) · +0A giá |
| Lưỡi câu | 86:8542−7, 13 byte | +00 cỡ · +01 loài hợp · +06 số lưỡi · +09 giá |
| Mồi giả | 86:8794−10, 12 byte | +01 cỡ · +02 loài hợp · +06 nhóm mồi · +08 giá |
| Mồi | 86:8024−12, 14 byte | +08 nhóm mồi · +0A giá |
| Đồ ăn | 86:8C05−4, 8 byte | +00 stamina · +01 khát · +06 giá |
| Con vật | 86:9074−73, 75 byte × 35 | +00 HP · +01 tỉ lệ chạy thoát /256 · +04 độ thân · +05 EXP · +06/+07 ăn cá/đồ ăn · +08 kiểu đánh · +09 lưới 8×8 yếu điểm (xếp theo cột) |
| EXP nâng stamina | 83:D5E4 | word |

Luật đọc trong mã: độ căng $0F7E và so khớp đồ câu 84:9600–9943; khát 80:B27F và 80:B336; bạch tuộc 85:C2D2–C7D0; Jizo 83:A0D7 và 81:E80D; số con vật theo độ thân 80:E185; tên bí mật 81:98EB.
Nhân vật và cửa: chạy trong giả lập snes9x (`npc_text_*.json`: ô đứng, toạ độ, mã câu thoại).
