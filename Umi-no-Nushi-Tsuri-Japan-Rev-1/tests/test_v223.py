"""Kit v2.2.3: no mid-run handoff. Run: python3 tests/test_v223.py"""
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
        rc, out, err = run(root, 'init')
        assert rc == 0, err
        rc, out, err = run(root, 'checkpoint', 'xong B0018; ti\u1ebfp: d\u1ecbch B0019')
        assert rc == 0 and '\u2192 TI\u1ebeP NGAY:' in out and 'ch\u1ea1y li\u00ean t\u1ee5c' in out, out
        for bad in ('B\u00e0n giao t\u1ea1i B0019', '\u0110i\u1ec3m b\u00e0n giao: B0003', 'Khi ti\u1ebfp t\u1ee5c, d\u00f9ng b\u1ea3n \u0111\u00e3 l\u01b0u', 'phi\u00ean sau l\u00e0m B0020', 'handoff point B0019'):
            rc, out, err = run(root, 'checkpoint', bad)
            assert rc == 2 and 'L\u1ed6I' in err, (bad, out, err)
        # at Human QA (milestone 10 done) there is nothing more to push for
        rc, out, err = run(root, 'progress', '--done', '10')
        assert rc == 0 and '\u2192 TI\u1ebeP NGAY' not in out, out
        rc, out, err = run(root, 'checkpoint', 'F5 xong; ti\u1ebfp: Human QA')
        assert rc == 0 and '\u2192 TI\u1ebeP NGAY' not in out, out
        rc, out, err = run(root, 'progress', '--done', '5')
        assert '\u2192 TI\u1ebeP NGAY' in out, out
        # the rules are in AGENTS.md
        ag = (Path(__file__).resolve().parents[1] / 'AGENTS.md').read_text(encoding='utf-8')
        for must in ('M\u1ed7i b\u01b0\u1edbc l\u00e0 m\u1ed9t l\u1ec7nh', 'Goal c\u1ee7a Codex', 'Skill retro-', 'ng\u1eef c\u1ea3nh \u0111\u01b0\u1ee3c n\u00e9n'):
            assert must in ag, must
        # v2.2.7: the rule that names Codex's own "paused" goal wording (to defuse it) is the one place it may appear
        import re as _re
        ag = _re.sub(r'- \*\*Goal "paused".*?(?=\n- \*\*|\n## |\Z)', '', ag, flags=_re.S)
        assert 'cu\u1ed1i m\u1ed7i phi\u00ean l\u00e0m vi\u1ec7c' not in ag and 't\u1ea1m d\u1eebng' not in ag.lower() and 'pause' not in ag.lower()
    print('test_v223: OK')

if __name__ == '__main__':
    main()
