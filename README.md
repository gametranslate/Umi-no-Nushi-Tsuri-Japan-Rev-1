# Umi no Nushi Tsuri (SNES) – English patch v1.1

English translation of *Umi no Nushi Tsuri* (Super Famicom, Japan, Rev 1). This repo holds the patch and the source used to make it. It contains no game ROM: you need your own clean copy of the Japanese game.

[Instruções em português (Brasil)](#instruções-em-português-brasil)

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

## Instruções em português (Brasil)

1. Separe uma ROM japonesa limpa, versão Rev 1, sem header: 2.097.152 bytes, CRC32 `C985F568`. Guarde uma cópia de segurança.
2. Abra o [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/) ou o Floating IPS (Flips).
3. Selecione a ROM japonesa como arquivo de ROM e o arquivo `.bps` da pasta [`patch/`](patch/) como patch.
4. Aplique o patch e salve o novo arquivo `.sfc`.
5. Confira o novo arquivo: 3.145.728 bytes, CRC32 `87B9C47A`. Se o CRC32 for diferente, aplique o patch novamente em uma ROM limpa.
6. Abra o novo arquivo no emulador e comece um jogo novo.

Use o arquivo `.ips` somente se o seu programa não abrir `.bps`. Se você já joga a v1.0, aplique o patch na ROM japonesa original, e não na ROM da v1.0.

O patch traduz o jogo para o inglês, não para o português.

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
