#!/usr/bin/env python3
"""fontscan.py - v2.2.8: tìm glyph của FONT GỐC (chữ Nhật, chữ Latin/số của bản Nhật) còn sót trên màn hình build.

So khớp từng tile 8x8 theo HÌNH (mask pixel khác nền), không theo màu, nên không phụ thuộc palette.
Stdlib only. Dùng trong agent playtest (docs/AGENT_PLAYTEST.md, mục 4).

  # 1) adapter dump từ ROM SẠCH các tile font gốc (kana/kanji, A-Z a-z full/half-width, bảng chữ số riêng...)
  # 2) adapter dump tile đang hiển thị của một màn (VRAM char data + danh sách tile id đang dùng ở tilemap/OAM)
  python tools/fontscan.py --ref ref_jp_font.bin --ref-fmt gba4 --ref-label jp_font \
                           --ref ref_digits.bin --ref-fmt gba4 --ref-label jp_digits \
                           --screen shot_vram.bin --screen-fmt gba4 --ids shot_ids.txt \
                           --exclude fe_font_tiles.bin --exclude-fmt gba4 --bg 0 --out playtest/fontscan_title.tsv

Định dạng tile: 1bpp (8 B), 2bpp_planar (16 B: GB/GBC/SNES 2bpp), snes4 (32 B), gba4 (32 B, NDS 4bpp),
gba8 (64 B), nes2 (16 B: 8 B plane0 + 8 B plane1).
Mã thoát: 0 = không còn tile font gốc; 1 = có (xem bảng); 2 = lỗi tham số/file.
Hạn chế: chỉ bắt glyph đặt nguyên ô (cách font Nhật ô cố định hay làm). Chữ gốc đã bị VWF dịch pixel thì dùng
so sánh bằng mắt (ảnh chụp ×3 cạnh `font_tool.py preview`).
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path

SIZES = {'1bpp': 8, '2bpp_planar': 16, 'nes2': 16, 'snes4': 32, 'gba4': 32, 'gba8': 64}


def tile_pixels(b: bytes, fmt: str) -> list[int]:
    px = []
    for y in range(8):
        for x in range(8):
            bit = 7 - x
            if fmt == '1bpp':
                v = (b[y] >> bit) & 1
            elif fmt == '2bpp_planar':
                v = ((b[2 * y] >> bit) & 1) | (((b[2 * y + 1] >> bit) & 1) << 1)
            elif fmt == 'nes2':
                v = ((b[y] >> bit) & 1) | (((b[8 + y] >> bit) & 1) << 1)
            elif fmt == 'snes4':
                v = (((b[2 * y] >> bit) & 1) | (((b[2 * y + 1] >> bit) & 1) << 1) |
                     (((b[16 + 2 * y] >> bit) & 1) << 2) | (((b[16 + 2 * y + 1] >> bit) & 1) << 3))
            elif fmt == 'gba4':
                byte = b[y * 4 + x // 2]
                v = (byte >> 4) if x & 1 else (byte & 0xF)
            elif fmt == 'gba8':
                v = b[y * 8 + x]
            else:
                raise ValueError(fmt)
            px.append(v)
    return px


def masks(data: bytes, fmt: str, bg: set[int]) -> list[int]:
    n = SIZES[fmt]
    out = []
    for i in range(0, len(data) - n + 1, n):
        m = 0
        for k, v in enumerate(tile_pixels(data[i:i + n], fmt)):
            if v not in bg:
                m |= 1 << k
        out.append(m)
    return out


def parse_ids(text: str) -> list[int]:
    ids = []
    for tok in text.replace(',', ' ').split():
        ids.append(int(tok, 16) if tok.lower().startswith('0x') else int(tok))
    return ids


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='Tìm tile font gốc còn sót trên màn build (so mask hình 8x8).')
    ap.add_argument('--ref', action='append', required=True, help='file tile font gốc trích từ ROM sạch (lặp được)')
    ap.add_argument('--ref-fmt', action='append', default=[], help='định dạng cho từng --ref (mặc định = --screen-fmt)')
    ap.add_argument('--ref-label', action='append', default=[], help='nhãn cho từng --ref (vd jp_font, jp_digits)')
    ap.add_argument('--screen', required=True, help='tile đang hiển thị (dump VRAM char data)')
    ap.add_argument('--screen-fmt', required=True, choices=sorted(SIZES))
    ap.add_argument('--ids', help='file danh sách tile id đang dùng trên màn (tilemap/OAM); bỏ trống = mọi tile trong --screen')
    ap.add_argument('--exclude', action='append', default=[], help='tile FE/hợp lệ, không tính là font gốc')
    ap.add_argument('--exclude-fmt', action='append', default=[])
    ap.add_argument('--bg', default='0', help='chỉ số màu coi là nền, vd 0 hoặc 0,1 (mặc định 0)')
    ap.add_argument('--min-pixels', type=int, default=6, help='bỏ tile ít hơn N pixel (dấu chấm, khoảng trắng)')
    ap.add_argument('--out', help='ghi bảng TSV kết quả')
    a = ap.parse_args(argv)
    try:
        bg = {int(x, 0) for x in a.bg.split(',') if x.strip()}
        ref = {}
        for i, f in enumerate(a.ref):
            fmt = a.ref_fmt[i] if i < len(a.ref_fmt) else a.screen_fmt
            label = a.ref_label[i] if i < len(a.ref_label) else Path(f).stem
            for j, m in enumerate(masks(Path(f).read_bytes(), fmt, bg)):
                if bin(m).count('1') >= a.min_pixels and m != (1 << 64) - 1:
                    ref.setdefault(m, (label, j))
        for i, f in enumerate(a.exclude):
            fmt = a.exclude_fmt[i] if i < len(a.exclude_fmt) else a.screen_fmt
            for m in masks(Path(f).read_bytes(), fmt, bg):
                ref.pop(m, None)
        scr = masks(Path(a.screen).read_bytes(), a.screen_fmt, bg)
        ids = parse_ids(Path(a.ids).read_text(encoding='utf-8')) if a.ids else list(range(len(scr)))
    except (OSError, ValueError, KeyError) as e:
        print(f'LỖI: {e}', file=sys.stderr)
        return 2
    hits = []
    for t in sorted(set(ids)):
        if 0 <= t < len(scr) and scr[t] in ref:
            label, j = ref[scr[t]]
            hits.append((t, label, j))
    print(f'fontscan: {len(ref)} mẫu font gốc, {len(set(ids))} tile trên màn, {len(hits)} tile trùng font gốc')
    for t, label, j in hits[:40]:
        print(f'  ORIGINAL_FONT_LEFTOVER  screen_tile={t} (0x{t:X})  ~ {label}#{j}')
    if a.out:
        p = Path(a.out); p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text('screen_tile\tref\tref_index\n' + ''.join(f'{t}\t{l}\t{j}\n' for t, l, j in hits), encoding='utf-8')
    return 1 if hits else 0


if __name__ == '__main__':
    sys.exit(main())
