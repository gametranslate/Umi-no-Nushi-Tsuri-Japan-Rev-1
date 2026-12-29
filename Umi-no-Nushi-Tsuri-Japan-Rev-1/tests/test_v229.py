#!/usr/bin/env python3
"""Kit v2.2.9: textfit (text box fit, line wrap, pagination) + handoff gate + docs."""
import contextlib, io, json, shutil, sys, tempfile
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT / 'tools'))
import lean  # noqa: E402

def run(root, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc = lean.main(['--root', str(root), *args])
    return rc, buf.getvalue()

root = Path(tempfile.mkdtemp(prefix='v229_'))
(root / 'AGENTS.md').write_text('x', encoding='utf-8')
shutil.copytree(KIT / 'tools', root / 'tools'); shutil.copytree(KIT / 'templates', root / 'templates')
rc, out = run(root, 'init'); assert rc == 0, out
fw = {c: 6 for c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,!?\'-:'}
fw[' '] = 3
(root / 'data' / 'fw.json').write_text(json.dumps(fw), encoding='utf-8')
cfgp = root / 'data' / 'project.json'; cfg = json.loads(cfgp.read_text(encoding='utf-8'))
cfg['font_widths'] = 'data/fw.json'
cfg['dynamic_token_regex'] = r'\[name:\d+\]'
cfg['graphics_inventory_state'] = 'no_graphics_confirmed'
cfg['limits']['dialogue'] = {'box_w': 176, 'pad_l': 8, 'pad_r': 8, 'reserve_px': 0, 'max_lines': 3,
                             'auto_wrap': True, 'pages': True, 'source': 'test fixture'}
cfgp.write_text(json.dumps(cfg), encoding='utf-8')
T = lean.Text(lean.load_cfg(root), root)
assert lean.fit_limits(T, 'dialogue')[:2] == (160, 3)

def row(i, en, note=''):
    return {'id': i, 'scene': 's', 'speaker': '', 'kind': 'dialogue', 'jp': 'あ', 'en': en, 'status': 'done', 'note': note}
rows = [
    row('ORPH', 'We crossed the river at dawn.[n]Then we walked to the old[n]castle on the hill.[p]Quickly.'),
    row('PREM', 'I[n]went home after the long day.'),
    row('DYN', 'Hello, [name:1]. Welcome home.'),
    row('HARD', 'We crossed the river at dawn.[n]Then we walked to the old[n]castle on the hill.[p][face:2]Quickly.'),
    row('WIDE', 'This sentence is definitely far too wide for the little box we have here, friend.'),
    row('OK', 'We crossed the river at dawn.[n]Then we rested by the fire.'),
]
iss, fixes = lean.textfit_rows(rows, T, lean.load_cfg(root))
codes = {(i['id'], i['code']) for i in iss}
assert ('ORPH', 'ORPHAN_PAGE') in codes, iss
assert ('PREM', 'PREMATURE_BREAK') in codes, iss
assert ('DYN', 'DYN_UNKNOWN') in codes, iss
assert not any(i == 'HARD' and c == 'ORPHAN_PAGE' for i, c in codes), iss
assert ('WIDE', 'FIT_OVERFLOW') in codes, iss
assert not any(i == 'OK' for i, _ in codes), iss
fx = {f['id']: f['en_new'] for f in fixes}
for rid in ('ORPH', 'PREM', 'WIDE'):
    assert rid in fx, (rid, fixes)
    old = next(r['en'] for r in rows if r['id'] == rid)
    norm = lambda s: s.replace('[n]', ' ').replace('[p]', ' ').split()
    assert norm(fx[rid]) == norm(old), (fx[rid], old)          # same words, same order
    iss2, _ = lean.textfit_rows([row(rid, fx[rid])], T, lean.load_cfg(root))
    assert not [i for i in iss2 if i['severity'] == 'BLOCK'], (rid, fx[rid], iss2)

# dynamic width known -> no DYN_UNKNOWN
cfg['token_widths'] = {'[name:1]': 48}; cfgp.write_text(json.dumps(cfg), encoding='utf-8')
iss3, _ = lean.textfit_rows([rows[2]], lean.Text(lean.load_cfg(root), root), lean.load_cfg(root))
assert not any(i['code'] == 'DYN_UNKNOWN' for i in iss3), iss3
# command + handoff gate
lean.save_master(root, [rows[0], rows[5]])
rc, out = run(root, 'textfit'); assert rc == 1 and 'ORPHAN_PAGE' in out, out
assert (root / 'audit' / 'textfit_fix.tsv').is_file()
rc, out = run(root, 'handoff'); assert rc == 2 and 'textfit' in out, out
rc, out = run(root, 'apply', 'audit/textfit_fix.tsv', '--tag', 'textfit'); assert rc == 0, out
rc, out = run(root, 'textfit'); assert 'ORPHAN_PAGE' not in out, out
rc, out = run(root, 'handoff'); assert 'textfit còn' not in out, out
# no font widths -> BLOCK NO_FONT_WIDTHS
cfg['font_widths'] = ''; cfgp.write_text(json.dumps(cfg), encoding='utf-8')
iss4, _ = lean.textfit_rows(rows[:1], lean.Text(lean.load_cfg(root), root), lean.load_cfg(root))
assert any(i['code'] == 'NO_FONT_WIDTHS' for i in iss4)
# docs
ag = (KIT / 'AGENTS.md').read_text(encoding='utf-8')
for must in ('docs/TEXTBOX_FIT_GUIDE.md', 'lean.py textfit', 'ORPHAN_PAGE'):
    assert must in ag, must
assert (KIT / 'docs' / 'TEXTBOX_FIT_GUIDE.md').is_file()
print('test_v229: OK')
