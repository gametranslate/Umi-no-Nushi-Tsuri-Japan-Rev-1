#!/usr/bin/env python3
"""Kit v2.3.0: one draft. Disk budget gate, clean, handoff zip rotation, what counts as a draft and what is never touched."""
import contextlib, io, json, os, shutil, sys, tempfile, time
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT / 'tools'))
import lean  # noqa: E402

MB = 1024 * 1024

def run(root, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc = lean.main(['--root', str(root), *args])
    return rc, buf.getvalue()

def blob(p: Path, size: int, age: float = 0):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, 'wb') as f:
        f.truncate(size)          # sparse: the logical size is what the budget counts
    if age:
        t = time.time() - age
        os.utime(p, (t, t))

root = Path(tempfile.mkdtemp(prefix='v230_'))
(root / 'AGENTS.md').write_text('x', encoding='utf-8')
shutil.copytree(KIT / 'tools', root / 'tools'); shutil.copytree(KIT / 'templates', root / 'templates')
rc, out = run(root, 'init'); assert rc == 0, out
for d in ('build/out', 'build/test', 'tmp', 'playtest/shots', 'playtest/states'):
    assert (root / d).is_dir(), d
cfgp = root / 'data' / 'project.json'; cfg = json.loads(cfgp.read_text(encoding='utf-8'))
assert cfg['build_rom'] == 'build/out/' and cfg['patch'] == 'build/out/', cfg
cfg['disk_budget_mb'] = 40
cfgp.write_text(json.dumps(cfg), encoding='utf-8')

# things that must survive
keep = {
    'rom/game.sfc': 1 * MB,
    'build/out/game_en.sfc': 1 * MB,
    'build/out/game_en.bps': 20_000,
    'adapter/font.bin': 4096,          # a data blob, not a disc track
    'adapter/vwf.ips': 2000,           # an input patch of the build
    'adapter/test_fixture.sfc': 64_000, # small fixture inside the adapter
    'playtest/states/shop.state': 300_000,
    'data/master_note.json': 1000,
    'game_from_owner.sfc': 1 * MB,     # a loose file in the project root is the owner's, never a draft
}
for rel, size in keep.items():
    blob(root / rel, size)
# drafts
drafts = {}
for i in range(30):
    drafts[f'build/old/game_v{i:03}.sfc'] = 1 * MB
drafts['work/try7/game_fix.sfc'] = 1 * MB
drafts['adapter/out/copy.gba'] = 1 * MB                     # big ROM copy inside adapter = draft
drafts['review/disc/track02.bin'] = 20 * MB                  # disc-track copy
drafts['build/old/before_fix.state'] = 400_000
drafts['playtest/shots/menu/run.mp4'] = 6 * MB
drafts['adapter/trace_cpu.log'] = 60 * MB
for rel, size in drafts.items():
    blob(root / rel, size)
for i in range(5):
    blob(root / 'handoff' / f'handoff_x_2026121{i}_0000.zip', 1 * MB, age=(10 - i) * 3600)
for i in range(9):
    blob(root / 'build' / 'test' / f'jump_{i}.sfc', 100_000, age=(20 - i) * 60)
blob(root / 'tmp' / 'scratch' / 'frame_0001.png', 2 * MB)
blob(root / 'playtest' / 'shots' / 'title' / '01_title.png', 30_000)

du = lean.disk_usage(root)
assert du['over'], lean.disk_report(du)
names = {str(p.relative_to(root)) for p, _, _ in du['drafts']}
assert names == set(drafts), sorted(names ^ set(drafts))

rc, out = run(root, 'disk'); assert rc == 1 and 'VƯỢT' in out and 'bản sao ROM/disc' in out, out
rc, out = run(root, 'status'); assert 'DUNG LƯỢNG:' in out and 'VƯỢT NGÂN SÁCH' in out, out

# dry run deletes nothing
rc, out = run(root, 'clean', '--dry-run'); assert 'sẽ xoá' in out, out
assert all((root / r).exists() for r in drafts), 'dry run deleted something'

# any working command first cleans by itself, then runs
rc, out = run(root, 'next'); assert 'tự dọn' in out and 'vượt ngân sách dung lượng sau khi' not in out, out
for rel in drafts:
    assert not (root / rel).exists(), rel
for rel in keep:
    assert (root / rel).exists(), 'deleted ' + rel
zips = sorted(p.name for p in (root / 'handoff').glob('*.zip'))
assert zips == ['handoff_x_20261213_0000.zip', 'handoff_x_20261214_0000.zip'], zips
assert len(list((root / 'build' / 'test').iterdir())) == lean.KEEP_TEST
assert not any((root / 'tmp').rglob('*.png')), 'tmp/ not cleared'
assert (root / 'playtest/shots/title/01_title.png').exists()
assert not (root / 'build' / 'old').exists(), 'empty draft folder left'

# still over after cleaning (something big that is not a draft): the command is refused with the report
blob(root / 'emulators' / 'BizHawk' / 'EmuHawk.dll', 45 * MB)
rc, out = run(root, 'next'); assert rc == 2 and 'vượt ngân sách dung lượng sau khi' in out and 'emulators/' in out, out
rc, out = run(root, 'checkpoint', 'xong A; tiếp: dọn emulators'); assert rc == 0, out   # bookkeeping still works
shutil.rmtree(root / 'emulators')
rc, out = run(root, 'disk'); assert rc == 0 and '(OK)' in out, out

# auto budget: 1 GB + 3 x the clean ROM
cfg['disk_budget_mb'] = 0; cfgp.write_text(json.dumps(cfg), encoding='utf-8')
du = lean.disk_usage(root)
assert du['budget'] == 1024 * MB + 3 * MB, du['budget']

# old layout (build_rom = build/): the newest build set stays, older ROMs there are drafts
cfg['build_rom'] = 'build/'; cfg['patch'] = 'build/'; cfgp.write_text(json.dumps(cfg), encoding='utf-8')
blob(root / 'build' / 'game_v1.sfc', 1 * MB, age=7200)
blob(root / 'build' / 'game_v2.sfc', 1 * MB, age=3600)
blob(root / 'build' / 'game_v3.sfc', 1 * MB)
blob(root / 'build' / 'game_v3.bps', 1000)
names = {str(p.relative_to(root)) for p, _, _ in lean.disk_usage(root)['drafts']}
assert names == {'build/game_v1.sfc', 'build/game_v2.sfc'}, names

# handoff keeps the zip it just made + 1 older
res = lean.clean_workspace(root, keep_current=root / 'handoff' / 'handoff_x_20261214_0000.zip')
assert sorted(p.name for p in (root / 'handoff').glob('*.zip')) == ['handoff_x_20261213_0000.zip', 'handoff_x_20261214_0000.zip']

# disc games: a PS3 folder (.sdat, EBOOT.BIN) and a 4 GB PS2 ISO get 2 GB + 3 x the clean game; cache/ is kept
GB = 1024 * MB
for layout in ({'rom/PS3_GAME/USRDIR/data.sdat': int(3.5 * GB), 'rom/PS3_GAME/USRDIR/EBOOT.BIN': 20 * MB},
               {'rom/game.iso': 4 * GB}):
    d = Path(tempfile.mkdtemp(prefix='v230disc_'))
    (d / 'AGENTS.md').write_text('x', encoding='utf-8')
    for rel, size in layout.items():
        blob(d / rel, size)
    clean = sum(layout.values())
    blob(d / 'build' / 'out' / 'game_en.iso', clean)                   # one build
    blob(d / 'cache' / 'extract' / 'DATA' / 'BIG.BIN', clean - 10 * MB)  # one extracted copy
    blob(d / 'cache' / 'extract' / 'SYSTEM.CNF', 100)
    blob(d / 'playtest' / 'states' / 'battle.p2s', 60 * MB)
    du = lean.disk_usage(d)
    assert du['budget'] == 2048 * MB + 3 * clean, (lean.fmt_size(du['budget']), lean.fmt_size(clean))
    assert not du['over'] and not du['drafts'], lean.disk_report(du)
    blob(d / 'work' / 'game_try2.iso', clean)                            # a second draft copy of the disc
    blob(d / 'work' / 'game_try3.iso', clean)
    du = lean.disk_usage(d)
    assert len(du['drafts']) == 2, lean.disk_report(du)
    res = lean.clean_workspace(d)
    assert not (d / 'work' / 'game_try2.iso').exists() and (d / 'cache' / 'extract' / 'SYSTEM.CNF').exists()
    assert (d / 'build' / 'out' / 'game_en.iso').exists() and all((d / r).exists() for r in layout)
    rc, out = run(d, 'clean', '--cache'); assert not (d / 'cache' / 'extract' / 'SYSTEM.CNF').exists(), out

# docs
ag = (KIT / 'AGENTS.md').read_text(encoding='utf-8')
for must in ('0D.', 'MỘT BẢN NHÁP', 'build/out/', 'tmp/', '../_gt_tools/', 'lean.py clean', 'disk_budget_mb', 'cache/', 'RPCS3'):
    assert must in ag, must
pt = (KIT / 'docs' / 'AGENT_PLAYTEST.md').read_text(encoding='utf-8')
assert 'xoá sạch' in pt and 'video' in pt, 'AGENT_PLAYTEST rules'
print('test_v230: OK (budget gate, clean, rotation, drafts vs protected files)')
