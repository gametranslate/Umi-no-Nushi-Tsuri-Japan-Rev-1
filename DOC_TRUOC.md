# Umi no Nushi Tsuri (SNES) – source đầy đủ của bản v1.0

Build này: CRC32 `87B9C47A`. ROM gốc: Rev 1, CRC32 `C985F568`.

## File hay cần

| Cần gì | Ở đâu (trong `Umi-no-Nushi-Tsuri-Japan-Rev-1/`) |
|---|---|
| Toàn bộ bản dịch Nhật – Anh, 1.244 mục | `data/master.tsv` |
| Glossary | `data/glossary.tsv` |
| Bản Anh theo từng mẻ | `data/en/*.txt` |
| Giọng nhân vật, tóm tắt game | `GAME_BRIEF.md` |
| Quyết định kỹ thuật và dịch thuật | `DECISIONS.md` |
| Lỗi đã biết, việc cần chơi thử | `KNOWN_ISSUES.md`, `HUMAN_QA.md` |
| Báo cáo audit và từng câu đã sửa | `audit/` |
| Code vá game (65816) | `adapter/engine.asm`, `speed.asm`, `sound.asm` |
| Script build, vẽ khung, font, ảnh | `adapter/build.py`, `ui.py`, `gfx.py`, `tbl.py`, `signs.py` |
| Font FE | `fonts/FE5/` |
| Luật của kit dịch | `AGENTS.md`, `docs/`, `tools/lean.py` |
| Số liệu guide đọc từ ROM | `data/guide/` |

## Các thư mục khác

- `_gt_tools/`: asar, snes9x có gắn hook kiểm thử (phần sửa nằm trong `snes9x_gt.patch`, `gt.cpp`, `gt.h`), bản dịch ngược `dis.txt`.
- `umi_guide/`: source trang guide, bài patch, bundle. Chữ của guide nằm trong `content.py`.
- `video/`: lời thoại `script.py`, giọng đọc `voice/`, bản đồ, `compose.py` để ghép hình.

## Build lại (Linux hoặc WSL)

```
pip install pillow numpy
python3 CAI_DAT.py "Umi no Nushi Tsuri (Japan) (Rev 1).sfc"
cd Umi-no-Nushi-Tsuri-Japan-Rev-1
python3 adapter/finish.py
```

Kết quả ở `build/out/`, CRC32 phải ra `87B9C47A`. Sửa câu: ghi `ID|câu mới` vào một file rồi chạy `python3 adapter/edits.py FILE`, sau đó chạy lại `finish.py`.

## Không có trong gói

- **ROM Nhật và ROM đã vá:** đã có sẵn trong thư mục game. Gói này không kèm ROM để tránh lộ khi gửi cho người khác.
- **Video thành phẩm:** nằm trong `umi_guide_bundle.zip`. Clip gốc (742 MB) không lưu; quay lại bằng `python3 adapter/clips.py <tên clip>`.
- **Model giọng đọc Kokoro** (338 MB, file `kokoro-v1.0.onnx` và `voices-v1.0.bin`): chỉ cần khi đổi lời thoại, đặt vào thư mục `tts/`.
- **Bộ mẫu ONI:** `post.py`, `build.py` và `pack.py` cần `oni_guide_bundle.zip` giải nén vào thư mục `oni/`.
