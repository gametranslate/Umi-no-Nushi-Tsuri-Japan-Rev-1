# Umi no Nushi Tsuri (SNES) – English patch v1.1

English translation of *Umi no Nushi Tsuri* (Super Famicom, Japan, Rev 1). This repo holds the patch and the source used to make it. It contains no game ROM: you need your own clean copy of the Japanese game.

[Hướng dẫn tiếng Việt](#hướng-dẫn-tiếng-việt)

## How to patch the game

**You need**

| File | Size | CRC32 |
|---|---|---|
| Clean Japanese ROM, Rev 1, no copier header (`.sfc`) | 2,097,152 bytes | `C985F568` |
| One patch file from [`patch/`](patch/): `.bps` (recommended) or `.ips` | | |

**Steps**

1. Make a backup copy of your Japanese ROM.
2. Open a patcher that supports BPS, such as [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/) or Floating IPS (Flips).
3. Choose the Japanese ROM as the ROM file.
4. Choose `Umi no Nushi Tsuri (English) v1.1.bps` as the patch file.
5. Apply the patch and save the new `.sfc` file.
6. Check the result: 3,145,728 bytes, CRC32 `87B9C47A`.
7. Open the new file in your emulator and start a new game.

Use the `.ips` file only if your patcher can't open `.bps`. The [GameTranslate patcher](https://gametranslate.us/tools/rom-patcher/) takes the `.ips` file. Both files give the same game, but IPS can't tell you when the ROM is wrong.

**If something goes wrong**

- *The patcher says the ROM doesn't match:* the ROM is another revision, already patched, or has a 512-byte header (2,097,664 bytes). Use a clean Rev 1 ROM and remove the header.
- *Garbled text or graphics:* check that the patched ROM's CRC32 is `87B9C47A`. If it isn't, patch a clean ROM again.
- *Updating from v1.0:* patch the original Japanese ROM again, not the v1.0 ROM. In-game saves and v1.0 save states keep working.
- *Saves from the Japanese version:* they load, but names and messages typed in Japanese show wrong letters. A new game is best.

Tested in Snes9x and bsnes; Mesen 2.2.1 was only checked up to the name entry screen. Not tested on real hardware. Open problems are listed in [KNOWN_ISSUES.md](Umi-no-Nushi-Tsuri-Japan-Rev-1/KNOWN_ISSUES.md).

## Hướng dẫn tiếng Việt

1. Chuẩn bị ROM Nhật sạch, bản Rev 1, không header: 2.097.152 byte, CRC32 `C985F568`. Sao lưu lại một bản.
2. Mở [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/) hoặc Floating IPS (Flips).
3. Chọn ROM Nhật ở ô ROM, chọn file `.bps` trong thư mục [`patch/`](patch/) ở ô patch.
4. Bấm áp patch và lưu file `.sfc` mới.
5. Kiểm tra file mới: 3.145.728 byte, CRC32 `87B9C47A`. Sai CRC nghĩa là ROM gốc không đúng, hãy vá lại từ ROM sạch.
6. Mở file mới bằng giả lập và chơi file mới.

Chỉ dùng file `.ips` khi công cụ không mở được `.bps`. Nếu đang chơi v1.0, hãy vá lại từ ROM Nhật gốc, đừng vá chồng lên ROM v1.0.

## Source

| Folder | What is in it |
|---|---|
| `patch/` | v1.1 patch files and `make_patches.py`, which makes them from a clean and a patched ROM |
| `Umi-no-Nushi-Tsuri-Japan-Rev-1/adapter/` | Build scripts and 65816/SPC700 code (`engine.asm`, `speed.asm`, `sound.asm`, `spcfix.py`) |
| `Umi-no-Nushi-Tsuri-Japan-Rev-1/data/` | Full Japanese–English script (`master.tsv`), glossary, guide data |
| `Umi-no-Nushi-Tsuri-Japan-Rev-1/audit/` | Translation audit reports and changes |
| `Umi-no-Nushi-Tsuri-Japan-Rev-1/tools/`, `docs/`, `fonts/` | Translation kit and English font |
| `_gt_tools/` | Small analysis scripts, and our changes to Snes9x for testing |
| `umi_guide/`, `video/` | Source of the website guide and the video |
| `PROGRESS.md` | Read by gametranslate.us; do not move or edit by hand |

### Rebuild (Linux or WSL)

1. Build [asar](https://github.com/RPGHacker/asar) 1.91 so that the program is at `_gt_tools/asar/build/asar/bin/asar`.
2. Run:

```
pip install pillow numpy
python3 CAI_DAT.py "Umi no Nushi Tsuri (Japan) (Rev 1).sfc"
cd Umi-no-Nushi-Tsuri-Japan-Rev-1
python3 adapter/finish.py
```

The result is in `build/out/` and should have CRC32 `87B9C47A`. The rebuild has not been tested from a fresh clone of this repo. The `.ips` made by `build.py` still skips zero bytes past 2 MB (see KNOWN_ISSUES.md), so use `patch/make_patches.py` to make the files you give to players.

Playtest scripts also need Snes9x 1.63 (libretro) with `_gt_tools/snes9x_gt.patch` applied and the two files in `_gt_tools/snes9x_gt/` added, built at `_gt_tools/snes9x/libretro/snes9x_libretro.so`.

Not in this repo: ROMs, save states, playtest screenshots, the ROM disassembly, and the full asar and Snes9x source.
