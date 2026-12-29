#!/usr/bin/env python3
"""Test of `lean.py progress` (PROGRESS.md for gametranslate.us). Run: python3 tests/test_progress.py"""
import io, json, re, shutil, subprocess, sys, tempfile, contextlib
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT / 'tools'))
import lean  # noqa: E402

def run(root, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc = lean.main(['--root', str(root), *args])
    return rc, buf.getvalue()

def site_parse(md):
    """The same reading as the website (GT Posts Kit game pages)."""
    done, seen, lines, total, note = [], set(), 0, 0, ''
    for l in md.split('\n'):
        m = re.match(r'^\s*[-*+]\s*\[( |x|X)\]\s*(\d{1,2})\b', l)
        if m and 1 <= int(m.group(2)) <= 12:
            seen.add(int(m.group(2)))
            if m.group(1).lower() == 'x':
                done.append(int(m.group(2)))
        m = re.search(r'(\d[\d,.]*)\s*/\s*(\d[\d,.]*)\s*lines', l, re.I)
        if m:
            lines, total = int(re.sub('[,.]', '', m.group(1))), int(re.sub('[,.]', '', m.group(2)))
        m = re.match(r'^\s*\**note\**\s*:\s*(.+)$', l, re.I)
        if m:
            note = m.group(1).strip()
    cur = next((i for i in range(1, 13) if i not in done), 13)
    return {'seen': len(seen), 'done': done, 'cur': cur, 'lines': lines, 'total': total, 'note': note}

def main():
    root = Path(tempfile.mkdtemp(prefix='lean_prog_'))
    shutil.copytree(KIT / 'tools', root / 'tools')
    shutil.copytree(KIT / 'templates', root / 'templates')
    rc, out = run(root, 'init'); assert rc == 0, out
    cfg = json.loads((root / 'data' / 'project.json').read_text(encoding='utf-8')); cfg['game'] = 'Test Wars'
    (root / 'data' / 'project.json').write_text(json.dumps(cfg), encoding='utf-8')
    # Phase A not done: no master yet
    rc, out = run(root, 'progress', '--done', '1'); assert rc == 0, out
    p = site_parse((root / 'PROGRESS.md').read_text(encoding='utf-8'))
    assert p['seen'] == 12 and p['done'] == [1] and p['cur'] == 2, p
    # a master with 4 lines, 3 translated
    rows = ['\t'.join(lean.MASTER_COLS)] + [f'L{i}\tS1\t\tdialogue\tテスト{i}\t' + ('Test' if i < 3 else '') + '\t' + ('done' if i < 3 else 'todo') + '\t' for i in range(4)]
    (root / 'data' / 'master.tsv').write_text('\n'.join(rows) + '\n', encoding='utf-8')
    rc, out = run(root, 'progress', '--done', '3', '--note', 'Chapter 2 is being translated.'); assert rc == 0, out
    p = site_parse((root / 'PROGRESS.md').read_text(encoding='utf-8'))
    assert p['done'] == [1, 2, 3] and p['cur'] == 4 and (p['lines'], p['total']) == (3, 4) and p['note'] == 'Chapter 2 is being translated.', p
    # done and note are kept when not given again
    rc, out = run(root, 'progress'); assert rc == 0, out
    p = site_parse((root / 'PROGRESS.md').read_text(encoding='utf-8'))
    assert p['done'] == [1, 2, 3] and p['note'] == 'Chapter 2 is being translated.', p
    # the public note: English, no files/paths/tech
    for bad in ('Đang dịch chương 2', 'シナリオ1', 'Fixed data/master.tsv', 'pointer at 0x1F2A00', 'x' * 201):
        rc, out = run(root, 'progress', '--note', bad); assert rc == 2, (bad, out)
    rc, out = run(root, 'progress', '--done', '13'); assert rc == 2, out
    # push: only PROGRESS.md reaches the remote
    if shutil.which('git'):
        g = lambda cwd, *a: subprocess.run(['git', *a], cwd=cwd, capture_output=True, text=True, check=True)
        bare = root.parent / (root.name + '_remote.git'); g(root.parent, 'init', '-q', '--bare', str(bare))
        clone = root.parent / (root.name + '_progress'); g(root.parent, 'clone', '-q', str(bare), str(clone))
        g(clone, 'config', 'user.email', 't@example.com'); g(clone, 'config', 'user.name', 'T')
        (clone / 'stray.txt').write_text('x'); g(clone, 'add', 'stray.txt')  # something else staged by mistake
        rc, out = run(root, 'progress', '--push', str(clone)); assert rc == 0, out
        files = g(clone, 'ls-tree', '-r', '--name-only', 'HEAD').stdout.split()
        assert files == ['PROGRESS.md'], files
        remote = subprocess.run(['git', '--git-dir', str(bare), 'ls-tree', '-r', '--name-only', 'HEAD'], capture_output=True, text=True).stdout.split()
        assert remote == ['PROGRESS.md'], remote
        # --push without DIR: progress_repo_url / progress_repo from project.json (clones by itself)
        cfg = json.loads((root / 'data' / 'project.json').read_text(encoding='utf-8'))
        cfg.update(progress_repo_url=str(bare), progress_repo='../' + root.name + '_auto')
        (root / 'data' / 'project.json').write_text(json.dumps(cfg), encoding='utf-8')
        rc, out = run(root, 'progress', '--done', '5', '--note', 'The full draft is done.', '--push', '--catch-up')
        auto = root.parent / (root.name + '_auto')
        assert (auto / '.git').exists(), out
        g(auto, 'config', 'user.email', 't@example.com'); g(auto, 'config', 'user.name', 'T')
        rc, out = run(root, 'progress', '--done', '6', '--push'); assert rc == 0, out
        remote = subprocess.run(['git', '--git-dir', str(bare), 'ls-tree', '-r', '--name-only', 'HEAD'], capture_output=True, text=True).stdout.split()
        assert remote == ['PROGRESS.md'], remote
        md = subprocess.run(['git', '--git-dir', str(bare), 'show', 'HEAD:PROGRESS.md'], capture_output=True, text=True).stdout
        assert site_parse(md)['cur'] == 7 and site_parse(md)['note'].startswith('Review pass 1 of 4'), md  # v2.2.6: a tick without --note gets its own line
        rc, out = run(root, 'progress', '--push', str(root)); assert rc == 2, out  # never the project folder
        plain = root.parent / (root.name + '_plain'); plain.mkdir()
        rc, out = run(root, 'progress', '--push', str(plain)); assert rc == 2, out  # a folder that is not a git clone
    print('test_progress: OK')

if __name__ == '__main__':
    main()
