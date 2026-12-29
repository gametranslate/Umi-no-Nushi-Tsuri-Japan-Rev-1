#!/usr/bin/env python3
"""Kit v2.2: texture-check (background kept, no solid box), translate_texture in graphics-check, silent checkpoints,
FE5 font tool (grey edge dropped, measure). Run: python3 tests/test_v22.py"""
import io, json, random, subprocess, sys, tempfile, contextlib
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT / 'tools'))
import lean  # noqa: E402
from PIL import Image  # noqa: E402


def run(root, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc = lean.main(['--root', str(root), *args])
    return rc, buf.getvalue()


def textured(w=64, h=24, seed=1):
    """A busy background (gradient + noise), like a menu header texture."""
    r = random.Random(seed)
    im = Image.new('RGB', (w, h))
    for y in range(h):
        for x in range(w):
            im.putpixel((x, y), (40 + x * 2 % 120 + r.randint(0, 20), 60 + y * 3, 120 + r.randint(0, 40)))
    return im


def main():
    tmp = Path(tempfile.mkdtemp())
    root = tmp / 'proj'
    root.mkdir()
    (root / 'AGENTS.md').write_text('x', encoding='utf-8')
    assert run(root, 'init')[0] == 0

    orig = textured()
    # letters redrawn on the kept background (thin white strokes + dark shadow)
    good = orig.copy()
    for x in range(6, 40, 6):
        for y in range(6, 16):
            good.putpixel((x, y), (255, 255, 247)); good.putpixel((x + 1, y + 1), (33, 33, 33))
    # the forbidden way: a solid box over the old text, letters on top
    bad = orig.copy()
    for y in range(4, 20):
        for x in range(4, 60):
            bad.putpixel((x, y), (20, 20, 60))
    for x in range(8, 40, 6):
        for y in range(8, 14):
            bad.putpixel((x, y), (255, 255, 247))
    (root / 'gfx').mkdir()
    orig.save(root / 'gfx/hdr_src.png'); good.save(root / 'gfx/hdr_good.png'); bad.save(root / 'gfx/hdr_bad.png')

    rc, out = run(root, 'texture-check', str(root / 'gfx/hdr_src.png'), str(root / 'gfx/hdr_good.png'))
    assert rc == 0, out
    rc, out = run(root, 'texture-check', str(root / 'gfx/hdr_src.png'), str(root / 'gfx/hdr_bad.png'))
    assert rc == 1 and 'SOLID_FILL' in out, out

    # graphics-check with translate_texture: good passes, solid box blocks, a logo can never be translated
    cfg = json.loads((root / 'data/project.json').read_text(encoding='utf-8'))
    cfg['graphics_inventory_state'] = 'inventoried'
    (root / 'data/project.json').write_text(json.dumps(cfg), encoding='utf-8')
    cols = lean.GRAPHIC_COLS

    def manifest(rows):
        lean.write_tsv(root / 'data/graphics_manifest.tsv', rows, cols)

    row = {c: '' for c in cols}
    row.update(asset_id='MENU_HDR', asset_kind='ui_label', source_asset='gfx/hdr_src.png', build_asset='gfx/hdr_good.png', policy='translate_texture')
    manifest([row])
    rc, out = run(root, 'graphics-check')
    assert rc == 0, out
    manifest([dict(row, build_asset='gfx/hdr_bad.png')])
    rc, out = run(root, 'graphics-check')
    assert rc == 1 and 'SOLID_FILL' in out, out
    manifest([dict(row, asset_kind='title_logo')])
    rc, out = run(root, 'graphics-check')
    assert rc == 1 and 'LOGO_NOT_TRANSLATABLE' in out, out

    # silent checkpoint after state-changing commands, shown by status
    cp = root / 'data/checkpoint.json'
    assert cp.is_file()
    rc, out = run(root, 'checkpoint', 'Phase D: menu widths done, next: stat screen alignment')
    c = json.loads(cp.read_text(encoding='utf-8'))
    assert c['note'].startswith('Phase D') and c['last']['cmd'].startswith('checkpoint'), c
    rc, out = run(root, 'status')
    assert 'checkpoint' in out and 'stat screen' in out, out

    # FE5 font tool: grey edge (palette 1) never in an export; measure flags a line wider than the box
    ft = KIT / 'fonts' / 'FE5' / 'font_tool.py'
    o = tmp / 'f.bin'
    subprocess.run([sys.executable, '-I', str(ft), 'export', '-o', str(o), '--format', '8bpp', '--codes', '0x20-0x7E'], check=True, capture_output=True)
    assert 1 not in set(o.read_bytes()), 'grey edge pixels exported'
    r = subprocess.run([sys.executable, '-I', str(ft), 'measure', 'Hello', '--box', '10'], capture_output=True, text=True)
    assert r.returncode == 1 and 'OVER' in r.stdout, r.stdout
    r = subprocess.run([sys.executable, '-I', str(ft), 'measure', 'Hi', '--box', '40'], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
    r = subprocess.run([sys.executable, '-I', str(ft), 'contrast', '--main', '#FFFFF7', '--shadow', '#E8E8F0'], capture_output=True, text=True)
    assert r.returncode == 1 and 'BLOCK' in r.stdout, r.stdout   # light shadow = blurry text
    r = subprocess.run([sys.executable, '-I', str(ft), 'contrast', '--main', '#FFFFF7', '--shadow', '#212121'], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
    print('test_v22: OK (texture-check, translate_texture, checkpoint, FE5 font: no grey edge, measure)')


if __name__ == '__main__':
    main()
