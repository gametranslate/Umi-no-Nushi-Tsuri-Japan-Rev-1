#!/usr/bin/env python3
"""Kit v2.2.2: no phantom pause. Run: python3 tests/test_v222.py"""
import io, json, sys, tempfile, contextlib
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT / 'tools'))
import lean  # noqa: E402


def run(root, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc = lean.main(['--root', str(root), *args])
    return rc, buf.getvalue()


def main():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td) / 'proj'
        root.mkdir()
        (root / 'AGENTS.md').write_text('x', encoding='utf-8')
        (root / 'tools').mkdir()
        assert run(root, 'init')[0] == 0
        # a pause word in a checkpoint note is refused, and nothing is saved
        for bad in ('T\u1ea1m d\u1eebng sau B0002', 'B0003 \u0111ang ch\u1edd', 'paused at batch 3', 'stop here', 'ch\u1edd l\u1ec7nh ch\u1ee7 d\u1ef1 \u00e1n'):
            rc, out = run(root, 'checkpoint', bad)
            assert rc == 2 and 'Kh\u00f4ng ghi t\u1ea1m d\u1eebng' in out, (bad, rc, out)
        cp = root / 'data' / 'checkpoint.json'
        assert not cp.exists() or 'd\u1eebng' not in cp.read_text(encoding='utf-8').lower()
        # a plain "done; next" note is fine
        rc, out = run(root, 'checkpoint', 'xong B0002; ti\u1ebfp: d\u1ecbch B0003')
        assert rc == 0, out
        # status says RUNNING, never "\u0111ang ch\u1edd"
        rc, out = run(root, 'status')
        assert 'TR\u1ea0NG TH\u00c1I: \u0110ANG CH\u1ea0Y' in out and '\u0111ang ch\u1edd' not in out and 'b\u01b0\u1edbc k\u1ebf' in out, out
        # an old note written before v2.2.2 is shown as not an order
        c = json.loads(cp.read_text(encoding='utf-8')); c['note'] = 'T\u1ea1m d\u1eebng theo y\u00eau c\u1ea7u, ch\u1edd ch\u1ee7 d\u1ef1 \u00e1n'
        cp.write_text(json.dumps(c, ensure_ascii=False), encoding='utf-8')
        rc, out = run(root, 'status')
        assert 'T\u1ea1m d\u1eebng theo y\u00eau c\u1ea7u' not in out and 'T\u1ea1m d\u1eebng' not in cp.read_text(encoding='utf-8'), out
        # the PROGRESS.md header says hourly
        rc, out = run(root, 'progress', '--done', '1')
        assert 'every hour' in (root / 'PROGRESS.md').read_text(encoding='utf-8')
    a = (KIT / 'AGENTS.md').read_text(encoding='utf-8')
    for must in ('V\u1ecb tr\u00ed l\u00e0m vi\u1ec7c = `python tools/lean.py status`', 'D\u1eeaNG', 'Ch\u1ee7 d\u1ef1 \u00e1n nh\u1eafn gi\u1eefa ch\u1eebng', 'M\u1ed7i b\u01b0\u1edbc l\u00e0 m\u1ed9t l\u1ec7nh', 'm\u1ed7i gi\u1edd'):
        assert must in a, must
    assert 'm\u1ed7i ng\u00e0y 1 l\u1ea7n' not in a
    print('test_v222: OK')


if __name__ == '__main__':
    main()
