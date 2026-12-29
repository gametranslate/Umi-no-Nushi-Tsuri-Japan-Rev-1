#!/usr/bin/env python3
"""Kit v2.2.7: a paused Codex goal is not a stop. status says so; checkpoint notes may not carry Codex's pause wording."""
import io, sys, shutil, tempfile, contextlib
from pathlib import Path
KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT / 'tools'))
import lean  # noqa: E402

def run(root, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            rc = lean.main(['--root', str(root), *args])
        except SystemExit as e:
            rc = e.code
    return rc, buf.getvalue()

root = Path(tempfile.mkdtemp(prefix='lean_v227_')) / 'Game-EN'
root.mkdir()
shutil.copytree(KIT / 'tools', root / 'tools'); shutil.copytree(KIT / 'templates', root / 'templates')
rc, out = run(root, 'init'); assert rc == 0, out
rc, out = run(root, 'status'); assert 'GOAL:' in out and 'KHÔNG phải lệnh dừng' in out, out
for bad in ('Execution is paused.', 'On explicit resumption: dịch B0003', 'chờ continue rồi dịch tiếp', 'resume after the owner says so'):
    rc, out = run(root, 'checkpoint', bad); assert rc != 0, (bad, out)
rc, out = run(root, 'checkpoint', 'xong B0002; tiếp: dịch B0003'); assert rc == 0, out
agents = (KIT / 'AGENTS.md').read_text(encoding='utf-8')
assert 'Goal "paused" KHÔNG phải lệnh dừng' in agents and '/goal resume' in agents
print('test_v227: OK')
