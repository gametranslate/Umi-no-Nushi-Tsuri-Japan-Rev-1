"""Kit v2.2.4: old checkpoint notes and old change logs are cleaned by any lean.py command. Run: python3 tests/test_v224.py"""
import io, json, sys, tempfile, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import lean

def run(root, *args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = lean.main(['--root', str(root)] + list(args))
    return rc, out.getvalue(), err.getvalue()

def main():
    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        assert run(root, 'init')[0] == 0
        old = 'Tạm dừng theo yêu cầu, giữ nguyên bản dịch'
        cp = root / 'data' / 'checkpoint.json'
        cp.write_text(json.dumps({'last': {'at': 'x', 'cmd': 'merge B0003', 'note': old}, 'note': old,
                                  'history': [{'at': 'x', 'cmd': 'merge B0002'}, {'at': 'y', 'cmd': 'checkpoint', 'note': old}]}, ensure_ascii=False), encoding='utf-8')
        (root / 'CHANGELOG_v2.2.2_NOPAUSE.md').write_text('x', encoding='utf-8')
        rc, out, err = run(root, 'status')
        txt = cp.read_text(encoding='utf-8')
        assert 'Tạm dừng' not in txt and 'merge B0002' in txt, txt
        assert not (root / 'CHANGELOG_v2.2.2_NOPAUSE.md').exists()
        assert 'Tạm dừng' not in out and 'bước kế' in out, out
    print('test_v224: OK')

if __name__ == '__main__':
    main()
