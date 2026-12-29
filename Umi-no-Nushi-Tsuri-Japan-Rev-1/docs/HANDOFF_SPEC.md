# HANDOFF_SPEC — zip bàn giao và vòng audit chéo

## 1. Zip do `lean.py handoff` tạo (`handoff/handoff_<project>_<ngày>.zip`)

| File | Nội dung |
|---|---|
| `handoff_info.json` | game/hệ/revision, % hoàn thành, số issue theo loại, CRC32/SHA-1 ROM sạch + ROM build + patch |
| `data/master.tsv` | toàn bộ **text engine** (không có logo/bitmap): id, scene, speaker, kind, jp, en, status, note |
| `data/graphics_manifest.tsv` | danh sách logo/ảnh chữ cần giữ, đường dẫn asset, policy và trạng thái xác minh |
| `audit/graphics_issues.tsv` | kết quả `graphics-check`; thiếu so sánh = UNVERIFIED, không phải PASS |
| `data/glossary.tsv` | thuật ngữ jp, en, kind, note |
| `data/project.json` | cấu hình: mã điều khiển, giới hạn khung |
| `data/progress.json` | tiến độ |
| `GAME_BRIEF.md` | cốt truyện, tông, nhân vật, giọng |
| `DECISIONS.md`, `KNOWN_ISSUES.md` | quyết định, hạn chế đã biết |
| `audit/issues_all.tsv` | kết quả `check --all` lúc đóng gói |
| `build/readback_issues.tsv` | kết quả đọc lại ROM (nếu đã chạy) |
| `bugs.tsv` | lỗi playtest và trạng thái sửa |
| `HUMAN_QA.md` | danh sách chơi thử cho người test (agent viết sau khi tự chơi thử D2) |
| `audit/textfit.tsv` | (v2.2.9) kết quả `lean.py textfit`: tràn, ngắt dòng/trang, mồ côi; gợi ý ở `audit/textfit_fix.tsv` |
| `audit/agent_playtest.tsv` | kết quả agent tự chơi thử (v2.2.8): check_id, màn, status PASS/FIXED/FAIL/KNOWN_ISSUE/NOT_RUN/N/A, ảnh, fix_note. Ảnh `playtest/shots/` không vào zip (có thể lớn) |
| `data/checkpoint.json` | checkpoint tự lưu: lệnh cuối, ghi chú bước kế |
| `audit/texture_issues.tsv` | kết quả `texture-check` (nền texture giữ nguyên, không tô khối màu) |
| patch | IPS/BPS/xdelta/PPF |
| `adapter/` | code giải mã/chèn/build (bỏ file ROM và file > 5 MB) |

Không có ROM trong zip. Zip phải < 30 MiB.

v2.3.0: `handoff` chỉ giữ **2 zip mới nhất** trong `handoff/` (zip vừa tạo + 1 zip trước), tự xoá zip cũ hơn, bản nháp và `tmp/` (AGENTS.md mục 0D). Mỗi zip đã chứa đủ mọi thứ để dựng lại build từ ROM sạch.

## 2. Audit chéo (Claude) trả về

- `audit_changes.tsv`: `id  en_old  en_new  reason`. `en_old` dùng để chống ghi đè nhầm; dòng nào master đã khác `en_old` sẽ bị bỏ qua và báo xung đột.
- `AUDIT_REPORT.md`: tóm tắt tiếng Việt: số dòng đã soát, loại lỗi, các vấn đề hệ thống (thuật ngữ, giọng, mã chèn), đề xuất cập nhật glossary/brief.
- **Không sửa logo hoặc ảnh chữ trong audit_changes.tsv**. Nếu phát hiện logo hiện thành chữ text, báo lỗi asset/title trong `AUDIT_REPORT.md`; chỉ thay khi đã có file ảnh được chủ dự án duyệt.
- Có thể kèm `glossary_changes.tsv` (jp, en, kind, note) nếu cần đổi thuật ngữ toàn game.

Codex áp dụng:
```
python tools/lean.py apply audit/audit_changes.tsv --tag audit
python tools/lean.py check --all
```
Rồi build lại (Phase D) và handoff lại.

## 3. Lỗi playtest của người test (`bugs.tsv`, theo `HUMAN_QA.md`)

`bug_id  build_crc32  where  what  text_id  screenshot  savestate  status  fix_note`

- `where`: map/scene/menu, ví dụ `Shop Edo / Buy`.
- `what`: tràn chữ, lệch khung, rác hình, freeze, crash...
- `text_id`: nếu biết (để trống cũng được).
- Codex sửa xong ghi `status=fixed`, `fix_note` 1 dòng (nguyên nhân + cách sửa), build lại.

## 4. Tiến độ web (`PROGRESS.md`) và 5 lượt audit (agent tự làm)

- Zip bàn giao (mốc 5) là file trung gian. Agent tạo zip rồi làm ngay 5 lượt audit: 4 lượt **/Audit toàn văn bản dịch game** (mốc 6–9) và 1 lượt **/Retro Translation 4-Step Audit** (mốc 10), cách làm ở `AGENTS.md` mục 8.
- Mỗi lượt agent tự ghi `audit/audit<N>_changes.tsv` (cùng định dạng mục 2) + `audit/AUDIT_REPORT_<N>.md`, apply với `--tag audit1` … `audit4`, `audit4step`, build lại, handoff lại (handoff tự đánh dấu mốc 6…10 trên web và đẩy PROGRESS.md lên GitHub). Zip bàn giao mới nhất chứa cả các file audit này.
- Sau F5 agent gửi 1 báo cáo cuối; bước kế là **Human QA** (`bugs.tsv`, mục 3, mốc 11). Đóng gói phát hành là mốc 12.
- Chủ dự án vẫn có thể gửi thêm `audit_changes.tsv` từ audit chéo bên ngoài bất cứ lúc nào; agent apply như mục 2.
- `PROGRESS.md` là file duy nhất được đưa lên repo GitHub tiến độ của game. Không đưa zip bàn giao, ROM, master, adapter hay patch lên repo đó. Bảng đầy đủ: `AGENTS.md` mục 7.
