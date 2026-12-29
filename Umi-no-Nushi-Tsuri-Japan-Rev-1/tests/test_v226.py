#!/usr/bin/env python3
"""Kit v2.2.6: the web progress (PROGRESS.md on GitHub) moves stage by stage by itself, each step with a line for
players, so the game's translation log fills up during the run. Run: python3 tests/test_v226.py

What the website sees is checked commit by commit in the progress repository (a local bare repo here)."""
import io, json, os, re, shutil, subprocess, sys, tempfile, contextlib
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT / 'tools'))
import lean  # noqa: E402

def run(root, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc = lean.main(['--root', str(root), *args])
    return rc, buf.getvalue()

def tsv(rows):
    return '\n'.join('\t'.join(r) for r in rows) + '\n'

def site_parse(md):
    done, lines, total, note = [], 0, 0, ''
    for l in md.split('\n'):
        m = re.match(r'^\s*[-*+]\s*\[( |x|X)\]\s*(\d{1,2})\b', l)
        if m and m.group(1).lower() == 'x':
            done.append(int(m.group(2)))
        m = re.search(r'(\d[\d,.]*)\s*/\s*(\d[\d,.]*)\s*lines', l, re.I)
        if m:
            lines, total = int(re.sub('[,.]', '', m.group(1))), int(re.sub('[,.]', '', m.group(2)))
        m = re.match(r'^\s*\**note\**\s*:\s*(.+)$', l, re.I)
        if m:
            note = m.group(1).strip()
    return {'cur': next((i for i in range(1, 13) if i not in done), 13), 'lines': lines, 'total': total, 'note': note}

def remote_history(bare):
    g = lambda *a: subprocess.run(['git', '--git-dir', str(bare), *a], capture_output=True, text=True).stdout
    shas = g('rev-list', '--reverse', 'HEAD').split()
    out = []
    for s in shas:
        assert g('ls-tree', '-r', '--name-only', s).split() == ['PROGRESS.md'], 'only PROGRESS.md may reach GitHub'
        out.append(site_parse(g('show', f'{s}:PROGRESS.md')))
    return out

def translate_all_pending(root):
    rc, out = run(root, 'next'); assert rc == 0, out
    if out.startswith('HẾT'):
        return False
    name = out.split('\t')[0]
    b = lean.read_tsv(root / 'batches' / 'pending' / f'{name}.tsv', lean.BATCH_COLS)
    rows = [['id', 'en', 'note']] + [[r['id'], f"Line {r['id'][2:]}.", ''] for r in b if r['ctx'] != '1' and not r['dup_of']]
    (root / 'batches' / 'pending' / f'{name}.out.tsv').write_text(tsv(rows), encoding='utf-8')
    rc, out = run(root, 'check', name); assert rc in (0, 1), out
    rc, out = run(root, 'merge', name); assert rc == 0, out
    return True

def audit(root, tag, n):
    m = [r for r in lean.load_master(root) if r['status'] == 'done'][:n]
    rows = [['id', 'en_new', 'reason', 'en_old']] + [[r['id'], r['en'].replace('Line', 'Verse'), 'voice', r['en']] for r in m]
    (root / 'audit' / f'{tag}_changes.tsv').write_text(tsv(rows), encoding='utf-8')
    return run(root, 'apply', f'audit/{tag}_changes.tsv', '--tag', tag)

def main():
    for k, v in {'GIT_AUTHOR_NAME': 'T', 'GIT_AUTHOR_EMAIL': 't@example.com', 'GIT_COMMITTER_NAME': 'T', 'GIT_COMMITTER_EMAIL': 't@example.com'}.items():
        os.environ[k] = v
    base = Path(tempfile.mkdtemp(prefix='lean_v226_'))
    root = base / 'Game-EN'
    root.mkdir()
    shutil.copytree(KIT / 'tools', root / 'tools')
    shutil.copytree(KIT / 'templates', root / 'templates')
    rc, out = run(root, 'init'); assert rc == 0, out
    bare = base / 'Test-Saga.git'   # like https://github.com/gametranslate/Test-Saga
    subprocess.run(['git', 'init', '-q', '--bare', str(bare)], check=True)
    cfg = json.loads((root / 'data' / 'project.json').read_text(encoding='utf-8'))
    cfg.update(project_id='t226', game='Test Saga', batch_size=100, graphics_inventory_state='no_graphics_confirmed',
               progress_repo_url=str(bare))
    (root / 'data' / 'project.json').write_text(json.dumps(cfg), encoding='utf-8')
    rows = [lean.MASTER_COLS] + [[f'EV{i:04d}', f'S{i // 40:03d}', 'hero', 'dialogue', f'台詞{i}です。', '', 'todo', ''] for i in range(1300)]
    (root / 'data' / 'master.tsv').write_text(tsv(rows), encoding='utf-8')

    # status says where the web stands
    rc, out = run(root, 'status'); assert 'GitHub:' in out, out
    # no translating before stages 1–3 are on the web
    rc, out = run(root, 'next'); assert rc == 2 and 'mốc 1–3' in out, out
    rc, out = run(root, 'progress', '--done', '1'); assert rc == 0 and 'decoded' in out, out          # note written for players
    rc, out = run(root, 'progress', '--done', '2'); assert rc == 0, out
    rc, out = run(root, 'progress', '--done', '3', '--note', 'The English font is in; the opening scenes are next.'); assert rc == 0, out
    assert (base / 'Test-Saga-progress' / '.git').exists(), 'the progress repo is cloned beside the project by itself'
    # Phase B: every 10 batches a line count goes up by itself, and once more at the end
    while translate_all_pending(root):
        pass
    # stage 4 when the voice read starts, 5 at the Phase E handoff
    rc, out = run(root, 'scenes', '--kind', 'dialogue'); assert rc == 0 and 'mốc 4/12' in out, out
    rc, out = run(root, 'handoff'); assert rc == 0 and 'mốc 5/12' in out, out
    # audits in order, each ticked by the handoff after it, with how many lines it changed
    rc, out = audit(root, 'audit2', 3); assert rc == 2 and 'mốc 6' in out, out
    for tag, n, stage in (('audit1', 3, 6), ('audit2', 0, 7), ('audit3', 5, 8), ('audit4', 1, 9), ('audit4step', 2, 10)):
        rc, out = audit(root, tag, n); assert rc == 0, out
        rc, out = run(root, 'handoff'); assert rc == 0 and f'mốc {stage}/12' in out, (tag, out)
    # no jumping over stages
    rc, out = run(root, 'progress', '--done', '12'); assert rc == 2, out
    # Human QA: fixed bugs give a line for players at the next handoff
    (root / 'bugs.tsv').write_text(tsv([['bug_id', 'build_crc32', 'where', 'what', 'text_id', 'screenshot', 'savestate', 'status', 'fix_note'],
                                        ['1', '', 'menu', 'cut off', '', '', '', 'fixed', ''], ['2', '', 'shop', 'typo', '', '', '', 'fixed', ''],
                                        ['3', '', 'battle', 'odd', '', '', '', 'open', '']]), encoding='utf-8')
    rc, out = run(root, 'handoff'); assert rc == 0 and '2 issues reported by playtesters are fixed' in out, out
    # GitHub out of reach: work goes on, status says so, the next command pushes it
    clone = base / 'Test-Saga-progress'
    subprocess.run(['git', '-C', str(clone), 'remote', 'set-url', 'origin', str(base / 'nowhere.git')], check=True)
    rc, out = run(root, 'progress', '--note', 'Menus were widened after the first playtest.'); assert rc == 0 and 'CẢNH BÁO' in out, out
    rc, out = run(root, 'status'); assert 'CHƯA LÊN GITHUB' in out, out
    subprocess.run(['git', '-C', str(clone), 'remote', 'set-url', 'origin', str(bare)], check=True)
    pr = json.loads((root / 'data' / 'progress.json').read_text(encoding='utf-8'))
    pr['web']['push_fail_at'] = '2000-01-01T00:00:00'   # the 5-minute wait is over
    (root / 'data' / 'progress.json').write_text(json.dumps(pr), encoding='utf-8')
    rc, out = run(root, 'status'); assert rc == 0, out
    rc, out = run(root, 'status'); assert 'đã lên GitHub' in out, out

    # what the website saw, push by push
    h = remote_history(bare)
    stages = [x['cur'] for x in h]
    assert stages == sorted(stages), stages
    for s in range(2, 12):
        assert s in stages, (s, stages)                     # every stage has its own push: its own log line
    notes = [x['note'] for x in h]
    assert all(notes) and len(set(notes)) == len(notes), notes   # every push carries a new line for players
    assert any('lines are translated so far' in n for n in notes), notes
    assert any(n.startswith('Review pass 1 of 4 is done: 3 lines') for n in notes), notes
    assert any('none needed changes' in n for n in notes), notes
    assert h[-1]['note'] == 'Menus were widened after the first playtest.', h[-1]
    assert h[-1]['lines'] == 1300 == h[-1]['total'], h[-1]
    print(f'test_v226: OK ({len(h)} pushes seen by the website; stages {stages[0]}→{stages[-1]})')

if __name__ == '__main__':
    main()
