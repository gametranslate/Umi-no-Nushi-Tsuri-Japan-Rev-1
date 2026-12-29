#!/usr/bin/env python3
"""Kit v2.2.8: agent self-playtest record (lean.py playtest, handoff gate) + fontscan + docs."""
import contextlib, io, shutil, subprocess, sys, tempfile
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT / 'tools'))
import lean  # noqa: E402

def run(root, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc = lean.main(['--root', str(root), *args])
    return rc, buf.getvalue()

root = Path(tempfile.mkdtemp(prefix='v228_'))
(root / 'AGENTS.md').write_text('x', encoding='utf-8')
shutil.copytree(KIT / 'tools', root / 'tools'); shutil.copytree(KIT / 'templates', root / 'templates')
rc, out = run(root, 'init'); assert rc == 0, out
pt = root / 'audit' / 'agent_playtest.tsv'
assert pt.is_file(), 'init must create audit/agent_playtest.tsv'
rows = lean.read_tsv(pt, lean.PLAYTEST_COLS)
ids = {r['check_id'] for r in rows}
assert {'T01', 'T02', 'T03', 'T05', 'T07', 'T09', 'T10', 'T13'} <= ids, ids
rc, out = run(root, 'playtest'); assert rc == 1 and 'todo' in out, out
rc, out = run(root, 'status'); assert 'AGENT PLAYTEST:' in out, out

def setall(status, shot='', note=''):
    for r in rows:
        r['status'], r['screenshot'], r['fix_note'] = status, shot, note
    lean.write_tsv(pt, rows, lean.PLAYTEST_COLS)

setall('PASS'); rc, out = run(root, 'playtest'); assert rc == 1 and 'ảnh chụp thật' in out, out
(root / 'playtest' / 'shots').mkdir(parents=True, exist_ok=True); (root / 'playtest/shots/a.png').write_bytes(b'png')
setall('PASS', 'playtest/shots/a.png'); rc, out = run(root, 'playtest'); assert rc == 0, out
setall('FIXED', 'playtest/shots/a.png'); rc, out = run(root, 'playtest'); assert rc == 1 and 'fix_note' in out, out
setall('NOT_RUN'); rc, out = run(root, 'playtest'); assert rc == 1 and 'lý do' in out, out
setall('BOGUS'); rc, out = run(root, 'playtest'); assert rc == 1 and 'không hợp lệ' in out, out
rows[0]['status'] = 'FAIL'
for r in rows[1:]:
    r['status'], r['screenshot'] = 'PASS', 'playtest/shots/a.png'
lean.write_tsv(pt, rows, lean.PLAYTEST_COLS)
import json
cfgp = root / 'data' / 'project.json'; cfg = json.loads(cfgp.read_text(encoding='utf-8'))
cfg['graphics_inventory_state'] = 'no_graphics_confirmed'; cfgp.write_text(json.dumps(cfg), encoding='utf-8')
rc, out = run(root, 'handoff'); assert rc == 2 and 'agent playtest còn FAIL' in out, out
rows[0]['status'], rows[0]['screenshot'], rows[0]['fix_note'] = 'FIXED', 'playtest/shots/a.png', 'số giá dùng bảng số gốc; đổi sang FE'
lean.write_tsv(pt, rows, lean.PLAYTEST_COLS)
rc, out = run(root, 'handoff'); assert 'agent playtest còn FAIL' not in out, out

# fontscan: a gba4 tile of the original font on screen is found; an FE tile is not
fs = KIT / 'tools' / 'fontscan.py'
def tile(rows8):   # 8 strings of 8 hex digits -> gba4 bytes
    b = bytearray()
    for row in rows8:
        for x in range(0, 8, 2):
            b.append(int(row[x], 16) | (int(row[x + 1], 16) << 4))
    return bytes(b)
A = tile(['00111100', '01100110', '01100110', '01111110', '01100110', '01100110', '01100110', '00000000'])
B = tile(['00000000', '00222000', '00002200', '02222200', '22002200', '02222220', '00000000', '00000000'])
blank = bytes(32)
d = root / 'fs'; d.mkdir()
(d / 'ref.bin').write_bytes(A); (d / 'scr.bin').write_bytes(blank + B + A); (d / 'ids.txt').write_text('0 1 2', encoding='utf-8')
r = subprocess.run([sys.executable, '-I', str(fs), '--ref', str(d / 'ref.bin'), '--screen', str(d / 'scr.bin'), '--screen-fmt', 'gba4',
                    '--ids', str(d / 'ids.txt')], capture_output=True, text=True)
assert r.returncode == 1 and 'screen_tile=2' in r.stdout, r.stdout + r.stderr
(d / 'scr2.bin').write_bytes(blank + B)
r = subprocess.run([sys.executable, '-I', str(fs), '--ref', str(d / 'ref.bin'), '--screen', str(d / 'scr2.bin'), '--screen-fmt', 'gba4'],
                   capture_output=True, text=True)
assert r.returncode == 0, r.stdout + r.stderr

# docs
ag = (KIT / 'AGENTS.md').read_text(encoding='utf-8')
for must in ('D2. Agent playtest', 'https://gametranslate.us', 'style chữ Nhật gốc', 'Mọi nguồn chữ VÀ SỐ phải là FE', 'docs/UI_LAYOUT_GUIDE.md', 'docs/AGENT_PLAYTEST.md'):
    assert must in ag, must
assert 'Agent không chơi thử trên emulator' not in ag
for f in ('docs/UI_LAYOUT_GUIDE.md', 'docs/AGENT_PLAYTEST.md', 'templates/agent_playtest.tsv'):
    assert (KIT / f).is_file(), f
print('test_v228: OK')
