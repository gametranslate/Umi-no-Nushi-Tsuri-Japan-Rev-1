#!/usr/bin/env python3
"""lean.py - RPG Translation Standard v2 (Lean) toolbox. Engine independent, stdlib only.

Data lives under the project root (the folder that holds AGENTS.md and tools/):
  data/project.json   config (limits, control tokens, paths)
  data/master.tsv     id  scene  speaker  kind  jp  en  status  note      (status: todo|done|keep|flag)
  data/glossary.tsv   jp  en  kind  note        (en may list variants: Edo|Yedo)
  batches/pending/B0001.tsv      batch input (read only for the translator)
  batches/pending/B0001.out.tsv  translator output: id <TAB> en [<TAB> note]
  batches/done/                  merged batches

Commands (run from anywhere; --root overrides the project root):
  init                       create data files / folders (never overwrites)
  migrate --catalog FILE     import a v1.1 ledger/catalog.tsv into data/master.tsv
  next [--size N] [--flags]  print the pending batch, or build the next one from todo (or flag) rows
  wrap  BATCH                auto line-wrap the .out.tsv for kinds with auto_wrap
  check BATCH | --all        automatic checks (BLOCK / WARN)
  merge BATCH                merge .out.tsv into master (BLOCK rows -> flag), move batch to done/
  apply FILE                 apply an audit/fix file: id  en_new  reason  [en_old]
  scenes [--kind K] [--out DIR]   export readable per-scene text for the one-pass voice read
  readback FILE              compare a ROM dump (id <TAB> text) with master en
  quarantine-graphics        move legacy graphic/logo rows out of master (with backups)
  texture-check ORIG NEW     a translated texture (PNG) kept its background: no solid box painted over it
  checkpoint [TEXT]          save where the work is (also saved silently after every state-changing command)
  graphics-check             compare registered original/build image assets
  status                     counts + data/progress.json
  handoff                    build the handoff zip for the cross audit
  textfit [--kind K] [--id X]  v2.2.9: text box fit, line wrap + pagination audit (docs/TEXTBOX_FIT_GUIDE.md)
  playtest                   v2.2.8: check audit/agent_playtest.tsv (agent self-playtest in emulator, docs/AGENT_PLAYTEST.md)
  progress [--done N] [--note TEXT] [--no-push] [--catch-up]  write PROGRESS.md for gametranslate.us and push that one
                             file to the game's progress repo (project.json progress_repo / progress_repo_url).
  disk                       v2.3.0: workspace size against the disk budget, biggest folders/files, drafts
  clean [--dry-run] [--cache]  v2.3.0: delete drafts (ROM/disc/savestate copies, videos, huge logs), old handoff zips, tmp/
                             v2.3.0: ONE DRAFT. Every command checks the workspace size against `disk_budget_mb`; over
                             budget it cleans the safe zones itself and refuses to go on while still over. handoff keeps
                             the 2 newest zips and clears drafts + tmp/.
                             v2.2.9: `textfit`; handoff refuses ORPHAN_PAGE / DYN_UNKNOWN / FIT_OVERFLOW.
                             v2.2.8: agent self-playtest (`playtest`); handoff refuses while a row is FAIL.
                             v2.2.7: a paused Codex goal is not a stop (status says so).
                             v2.2.6: pushes by itself; scenes / handoff / apply tick stages 4–10 by themselves with a
                             player-facing note; an unpushed PROGRESS.md is pushed again by the next lean.py command.
"""
from __future__ import annotations
import argparse, collections, datetime, hashlib, json, os, re, shutil, sys, unicodedata, zipfile, zlib
from pathlib import Path

MASTER_COLS = ['id', 'scene', 'speaker', 'kind', 'jp', 'en', 'status', 'note']
BATCH_COLS = ['id', 'scene', 'speaker', 'kind', 'ctx', 'dup_of', 'jp', 'en', 'note']
GLOSS_COLS = ['jp', 'en', 'kind', 'note']
# v2.2.8: the agent plays the build itself (docs/AGENT_PLAYTEST.md) and records each check here
PLAYTEST_COLS = ['check_id', 'area', 'what', 'status', 'screenshot', 'fix_note']
PLAYTEST_STATUS = {'todo', 'PASS', 'FIXED', 'FAIL', 'KNOWN_ISSUE', 'NOT_RUN', 'N/A'}
GRAPHIC_COLS = ['asset_id', 'scene', 'asset_kind', 'source_label', 'source_asset', 'build_asset', 'approved_asset', 'policy', 'legacy_en', 'note']
GRAPHIC_KINDS = {'graphic', 'logo', 'title_logo', 'title_art', 'graphic_text', 'artwork', 'title_screen'}
GRAPHIC_ISS_COLS = ['asset_id', 'severity', 'code', 'detail']

def is_graphic(r: dict) -> bool:
    return (r.get('kind') or '').strip().lower().replace('-', '_') in GRAPHIC_KINDS

def require_text_only(rows, where: str):
    bad = [r['id'] for r in rows if is_graphic(r)]
    if bad:
        raise Fail(f'{where}: {len(bad)} logo/ảnh đồ họa bị đưa vào text master/batch ({bad[:4]}). '
                   'Chạy python tools/lean.py quarantine-graphics để backup và tách riêng; không dịch thành plain text.')

STATUSES = {'todo', 'done', 'keep', 'flag'}
JP_RE = re.compile(r'[぀-ヿ㐀-䶿一-鿿ｦ-ﾟ]')
FW_RE = re.compile(r'[！-～]')
NUM_RE = re.compile(r'\d+')
ROM_EXT = {'.sfc', '.smc', '.gba', '.gb', '.gbc', '.nes', '.nds', '.pce', '.iso', '.bin', '.cue', '.img', '.md', '.gen', '.z64', '.n64', '.chd', '.ws', '.wsc', '.srm', '.sav', '.state', '.mss'}
ZIP_LIMIT = 30 * 1024 * 1024
DEFAULT_CFG = {
    "project_id": "", "game": "", "platform": "", "revision": "",
    "clean_rom": "rom/", "clean_rom_crc32": "", "build_rom": "build/out/", "patch": "build/out/",
    "adapter_dir": "adapter",
    "graphics_inventory_state": "unverified",
    "progress_repo": "", "progress_repo_url": "",
    "disk_budget_mb": 0,
    "batch_size": 500,
    "control_token_regex": r"\[[^\]\[]*\]|<[^<>]*>|\{[^{}]*\}",
    "line_break": "[n]", "page_break": "[p]",
    "free_token_regex": "",
    "dedupe": True, "dedupe_by_speaker": True,
    "font_widths": "", "default_px": 6,
    "token_widths": {},
    "limits": {"default": {"max_line": 0, "max_lines": 0, "auto_wrap": False, "pages": False}}
}

# ---------------------------------------------------------------- io
class Fail(Exception):
    pass

def arg_path(a, f: str) -> Path:
    p = Path(f)
    if p.is_absolute() or p.exists():
        return p
    return root_of(a) / p

def root_of(a) -> Path:
    if getattr(a, 'root', None):
        return Path(a.root).resolve()
    return Path(__file__).resolve().parent.parent

def read_tsv(p: Path, cols: list[str] | None = None, header_optional=False) -> list[dict]:
    if not p.exists():
        raise Fail(f'không thấy file {p}')
    lines = p.read_text(encoding='utf-8-sig').split('\n')
    lines = [l.rstrip('\r') for l in lines]
    while lines and not lines[-1].strip():
        lines.pop()
    if not lines:
        return []
    first = lines[0].split('\t')
    if cols is not None and first[:len(cols)] == cols[:len(first)] and first[0] == cols[0]:
        head, body, start = first, lines[1:], 2
    elif header_optional and cols is not None:
        head, body, start = cols, lines, 1
    else:
        head, body, start = first, lines[1:], 2
    rows = []
    for n, l in enumerate(body, start):
        if not l.strip():
            continue
        f = l.split('\t')
        if len(f) > len(head):
            raise Fail(f'{p.name}:{n}: thừa cột ({len(f)} > {len(head)}), có TAB thô trong chữ?')
        f += [''] * (len(head) - len(f))
        rows.append(dict(zip(head, f)))
    return rows

def clean_cell(v: str) -> str:
    return (v or '').replace('\t', ' ').replace('\r', '').replace('\n', ' ')

def write_tsv(p: Path, rows: list[dict], cols: list[str]):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + '.tmp')
    with tmp.open('w', encoding='utf-8', newline='\n') as f:
        f.write('\t'.join(cols) + '\n')
        for r in rows:
            f.write('\t'.join(clean_cell(r.get(c, '')) for c in cols) + '\n')
    os.replace(tmp, p)

def load_cfg(root: Path) -> dict:
    p = root / 'data' / 'project.json'
    cfg = json.loads(json.dumps(DEFAULT_CFG))
    if p.exists():
        user = json.loads(p.read_text(encoding='utf-8'))
        for k, v in user.items():
            if k == 'limits' and isinstance(v, dict):
                cfg['limits'].update(v)
            else:
                cfg[k] = v
    return cfg

def load_master(root: Path) -> list[dict]:
    rows = read_tsv(root / 'data' / 'master.tsv', MASTER_COLS)
    seen = set()
    for r in rows:
        if r['id'] in seen:
            raise Fail(f'master.tsv: id trùng {r["id"]}')
        seen.add(r['id'])
        if r['status'] not in STATUSES:
            r['status'] = 'done' if r['en'] else 'todo'
    return rows

def save_master(root: Path, rows):
    write_tsv(root / 'data' / 'master.tsv', rows, MASTER_COLS)

def load_progress(root: Path) -> dict:
    p = root / 'data' / 'progress.json'
    if p.exists():
        return json.loads(p.read_text(encoding='utf-8'))
    return {'next_batch_no': 1, 'merged': []}

def save_progress(root: Path, pr: dict):
    p = root / 'data' / 'progress.json'
    tmp = p.with_suffix('.tmp')
    tmp.write_text(json.dumps(pr, ensure_ascii=False, indent=1), encoding='utf-8')
    os.replace(tmp, p)

# ---------------------------------------------------------------- text helpers
class Text:
    def __init__(self, cfg: dict, root: Path):
        self.cfg = cfg
        self.tok = re.compile(cfg['control_token_regex']) if cfg.get('control_token_regex') else None
        self.free = re.compile(cfg['free_token_regex']) if cfg.get('free_token_regex') else None
        self.lb, self.pb = cfg.get('line_break', ''), cfg.get('page_break', '')
        self.fw = {}
        if cfg.get('font_widths'):
            fp = root / cfg['font_widths']
            if fp.exists():
                self.fw = json.loads(fp.read_text(encoding='utf-8'))
        self.unit = 'px' if self.fw else 'chars'

    def tokens(self, s: str) -> collections.Counter:
        if not self.tok:
            return collections.Counter()
        out = collections.Counter()
        for t in self.tok.findall(s):
            if t in (self.lb, self.pb) or (self.free and self.free.fullmatch(t)):
                continue
            out[t] += 1
        return out

    def strip_tokens(self, s: str) -> str:
        if self.lb:
            s = s.replace(self.lb, ' ')
        if self.pb:
            s = s.replace(self.pb, ' ')
        return self.tok.sub(' ', s) if self.tok else s

    def width(self, s: str) -> int:
        w = 0
        tw = self.cfg.get('token_widths', {})
        if self.tok:
            for t in self.tok.findall(s):
                w += int(tw.get(t, 0))
            s = self.tok.sub('', s)
        if self.fw:
            dp = int(self.cfg.get('default_px', 6))
            return w + sum(int(self.fw.get(c, dp)) for c in s)
        return w + len(s)

    def pages(self, s: str) -> list[list[str]]:
        ps = s.split(self.pb) if self.pb else [s]
        return [p.split(self.lb) if self.lb else [p] for p in ps]

    def limit(self, kind: str) -> dict:
        L = self.cfg['limits']
        return {**L.get('default', {}), **L.get(kind, {})}

    def wrap(self, s: str, kind: str) -> str:
        lim = self.limit(kind)
        ml, mn = int(lim.get('max_line') or 0), int(lim.get('max_lines') or 0)
        if not ml or not lim.get('auto_wrap'):
            return s
        out_pages = []
        for page in (s.split(self.pb) if self.pb else [s]):
            flat = page.replace(self.lb, ' ') if self.lb else page
            words = [w for w in flat.split(' ') if w != '']
            lines, cur = [], ''
            for w in words:
                cand = w if not cur else cur + ' ' + w
                if cur and self.width(cand) > ml:
                    lines.append(cur); cur = w
                else:
                    cur = cand
            if cur or not lines:
                lines.append(cur)
            if mn and len(lines) > mn and lim.get('pages') and self.pb:
                for i in range(0, len(lines), mn):
                    out_pages.append(self.lb.join(lines[i:i + mn]))
            else:
                out_pages.append(self.lb.join(lines) if self.lb else ' '.join(lines))
        return self.pb.join(out_pages) if self.pb else out_pages[0]

def dkey(r: dict, cfg: dict):
    return (r['jp'], r['speaker'] if cfg.get('dedupe_by_speaker') else '')

def load_gloss(root: Path):
    p = root / 'data' / 'glossary.tsv'
    if not p.exists():
        return [], None
    g = [x for x in read_tsv(p, GLOSS_COLS) if len(x.get('jp', '')) >= 2 and x.get('en')]
    if not g:
        return [], None
    g.sort(key=lambda x: -len(x['jp']))
    by = {x['jp']: x for x in g}
    rx = re.compile('|'.join(re.escape(x['jp']) for x in g))
    return by, rx

# ---------------------------------------------------------------- checks
def check_rows(rows: list[dict], T: Text, gloss, master_by_key=None) -> list[dict]:
    """rows: dicts with id, kind, jp, en, status. Returns issues."""
    by, rx = gloss if gloss else ({}, None)
    iss = []
    def add(r, sev, code, msg):
        iss.append({'id': r['id'], 'severity': sev, 'code': code, 'detail': msg})
    for r in rows:
        if is_graphic(r):
            add(r, 'BLOCK', 'GRAPHIC_IN_MASTER', 'logo/ảnh raster không được dịch; dùng quarantine-graphics')
            continue
        en, jp, st = r.get('en', ''), r.get('jp', ''), r.get('status', '')
        if st == 'keep':
            continue
        if not en.strip():
            add(r, 'BLOCK', 'EMPTY', 'chưa có bản dịch'); continue
        if JP_RE.search(T.strip_tokens(en)):
            add(r, 'BLOCK', 'JP_LEFT', 'còn chữ Nhật trong bản Anh')
        tj, te = T.tokens(jp), T.tokens(en)
        if tj != te and 'ok:tokens' not in r.get('note', ''):
            miss = tj - te; extra = te - tj
            add(r, 'BLOCK', 'TOKENS', f'thiếu {dict(miss)} thừa {dict(extra)}'.replace("'", ''))
        lim = T.limit(r.get('kind', ''))
        ml, mn = int(lim.get('max_line') or 0), int(lim.get('max_lines') or 0)
        if ml or mn:
            for pi, page in enumerate(T.pages(en)):
                if mn and len(page) > mn:
                    add(r, 'BLOCK', 'LINES', f'trang {pi+1}: {len(page)} dòng > {mn}')
                for li, line in enumerate(page):
                    w = T.width(line)
                    m1 = ml - (int(lim.get('first_line_reserve', 0) or 0) if pi == li == 0 else 0)   # như textfit
                    if ml and w > m1:
                        add(r, 'BLOCK', 'WIDTH', f'trang {pi+1} dòng {li+1}: {w} > {m1} {T.unit}')
        if FW_RE.search(en):
            add(r, 'WARN', 'FULLWIDTH', 'có dấu/ký tự full-width trong bản Anh')
        nj = collections.Counter(NUM_RE.findall(unicodedata.normalize('NFKC', T.strip_tokens(jp))))
        ne = collections.Counter(NUM_RE.findall(T.strip_tokens(en)))
        if nj - ne:
            add(r, 'WARN', 'NUMBER', f'số trong JP không thấy trong EN: {",".join(sorted(nj - ne))}')
        if rx:
            low = en.lower()
            for term in set(rx.findall(jp)):
                g = by[term]
                if not any(v.strip().lower() in low for v in g['en'].split('|') if v.strip()):
                    add(r, 'WARN', 'GLOSSARY', f'{term} → {g["en"]}')
        if en.strip() == jp.strip() and JP_RE.search(jp):
            add(r, 'BLOCK', 'UNTRANSLATED', 'EN giống hệt JP')
    return iss

def consistency(master: list[dict], cfg) -> list[dict]:
    g = collections.defaultdict(list)
    for r in master:
        if r['status'] == 'done' and r['en']:
            g[dkey(r, cfg)].append(r)
    iss = []
    for k, rs in g.items():
        ens = collections.Counter(r['en'] for r in rs)
        if len(ens) > 1:
            main = ens.most_common(1)[0][0]
            for r in rs:
                if r['en'] != main and 'ok:diff' not in r['note']:
                    iss.append({'id': r['id'], 'severity': 'WARN', 'code': 'INCONSISTENT', 'detail': f'cùng JP, bản phổ biến: {main[:60]}'})
    return iss

ISS_COLS = ['id', 'severity', 'code', 'detail']

def summarize(iss, limit=25) -> str:
    c = collections.Counter((i['severity'], i['code']) for i in iss)
    s = ', '.join(f'{sev}:{code}={n}' for (sev, code), n in sorted(c.items())) or 'không có lỗi'
    lines = [s]
    for i in [x for x in iss if x['severity'] == 'BLOCK'][:limit]:
        lines.append(f"  {i['id']}  {i['code']}  {i['detail']}")
    nb = sum(1 for x in iss if x['severity'] == 'BLOCK')
    if nb > limit:
        lines.append(f'  ... còn {nb - limit} BLOCK, xem file issues')
    return '\n'.join(lines)

# ---------------------------------------------------------------- batch helpers
def bpaths(root: Path, name: str):
    pend = root / 'batches' / 'pending'
    return pend / f'{name}.tsv', pend / f'{name}.out.tsv', pend / f'{name}.issues.tsv'

def pending_batches(root: Path) -> list[str]:
    pend = root / 'batches' / 'pending'
    if not pend.exists():
        return []
    return sorted(p.name[:-4] for p in pend.glob('B*.tsv') if not p.name.endswith(('.out.tsv', '.issues.tsv')))

def joined(root: Path, name: str, cfg):
    bp, op, _ = bpaths(root, name)
    brows = read_tsv(bp, BATCH_COLS)
    require_text_only(brows, f'batch {name}')
    work = [r for r in brows if r['ctx'] != '1']
    out = {}
    if op.exists():
        for r in read_tsv(op, ['id', 'en', 'note'], header_optional=True):
            if r['id'] in out:
                raise Fail(f'{op.name}: id trùng {r["id"]}')
            out[r['id']] = r
    ids = {r['id'] for r in work}
    stray = [i for i in out if i not in ids]
    if stray:
        raise Fail(f'{op.name}: id không thuộc mẻ: {stray[:5]}')
    rows = []
    en_by_id = {}
    for r in work:
        o = out.get(r['id'])
        en = o['en'] if o else ''
        note = o.get('note', '') if o else ''
        if en == '' and r['dup_of']:
            en = (out.get(r['dup_of']) or {}).get('en', '') or r['en']
        rows.append({**r, 'en': en, 'note': note, '_given': bool(o and o['en'])})
        en_by_id[r['id']] = en
    for r in rows:
        if not r['en'] and r['dup_of']:
            r['en'] = en_by_id.get(r['dup_of'], '')
    for r in rows:
        if r['en'] == '=':
            r['en'] = r['jp']; r['status'] = 'keep'
        else:
            r['status'] = 'done'
    return brows, rows, out

# ---------------------------------------------------------------- commands
def cmd_init(a):
    root = root_of(a)
    for d in ['data', 'batches/pending', 'batches/done', 'adapter', 'build/out', 'build/test', 'handoff', 'rom', 'review', 'audit',
              'tmp', 'playtest/shots', 'playtest/states']:   # v2.3.0: one fixed place for each kind of output
        (root / d).mkdir(parents=True, exist_ok=True)
    tpl = Path(__file__).resolve().parent.parent / 'templates'
    made = []
    def put(dst: Path, content: str | None = None, src: Path | None = None):
        if dst.exists():
            return
        if src is not None and src.exists():
            shutil.copyfile(src, dst)
        else:
            dst.write_text(content or '', encoding='utf-8')
        made.append(str(dst.relative_to(root)))
    put(root / 'data' / 'project.json', json.dumps(DEFAULT_CFG, ensure_ascii=False, indent=1), tpl / 'project.json')
    put(root / 'data' / 'master.tsv', '\t'.join(MASTER_COLS) + '\n')
    put(root / 'data' / 'glossary.tsv', '\t'.join(GLOSS_COLS) + '\n')
    put(root / 'data' / 'graphics_manifest.tsv', '\t'.join(GRAPHIC_COLS) + '\n', tpl / 'graphics_manifest.tsv')
    put(root / 'GAME_BRIEF.md', '# GAME BRIEF\n', tpl / 'GAME_BRIEF.md')
    put(root / 'DECISIONS.md', '# DECISIONS\n\n| Ngày | Quyết định | Thay cho |\n|---|---|---|\n')
    put(root / 'KNOWN_ISSUES.md', '# KNOWN ISSUES\n\n')
    put(root / 'bugs.tsv', None, tpl / 'bugs.tsv')
    put(root / 'HUMAN_QA.md', '# HUMAN QA\n', tpl / 'HUMAN_QA.md')
    put(root / 'audit' / 'agent_playtest.tsv', '\t'.join(PLAYTEST_COLS) + '\n', tpl / 'agent_playtest.tsv')
    print('init xong. Tạo mới:', ', '.join(made) if made else '(không có, mọi file đã tồn tại)')

def cmd_migrate(a):
    root = root_of(a)
    mp = root / 'data' / 'master.tsv'
    if mp.exists() and load_master(root) and not a.force:
        raise Fail('master.tsv đã có dữ liệu; dùng --force để ghi đè')
    src = read_tsv(arg_path(a, a.catalog))
    rows = []
    for r in src:
        sid = r.get('stable_id') or r.get('id')
        if not sid:
            continue
        en = r.get('english_current') or r.get('en') or r.get('reviewed_en') or ''
        rows.append({'id': sid,
                     'scene': r.get('event_id') or r.get('location_id') or r.get('scene') or r.get('chapter_or_map') or '',
                     'speaker': r.get('speaker_id') or r.get('speaker') or r.get('character_id') or '',
                     'kind': (r.get('text_kind') or r.get('kind') or 'dialogue').lower(),
                     'jp': r.get('source_jp') or r.get('jp') or '',
                     'en': en, 'status': 'done' if en else 'todo',
                     'note': r.get('comments') or r.get('note') or ''})
    save_master(root, rows)
    print(f'migrate: {len(rows)} dòng → data/master.tsv ({sum(r["status"]=="done" for r in rows)} đã có EN)')

def cmd_quarantine_graphics(a):
    """Safely move old image/logo rows out of text master, preserving all prior work."""
    root = root_of(a)
    master = load_master(root)
    imgs = [r for r in master if is_graphic(r)]
    if not imgs:
        print('quarantine-graphics: không có dòng graphic/logo trong master (0 thay đổi)')
        return
    mp = root / 'data' / 'graphics_manifest.tsv'
    manifest = read_tsv(mp, GRAPHIC_COLS) if mp.exists() else []
    used = {r['asset_id'] for r in manifest}
    conflicts = [r['id'] for r in imgs if r['id'] in used]
    if conflicts:
        raise Fail(f'graphics_manifest.tsv đã có ID trùng: {conflicts[:5]}. Kiểm tra thủ công trước khi chuyển.')
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    backup = root / 'data' / ('graphics_quarantine_backup_' + stamp)
    backup.mkdir(parents=True)
    shutil.copyfile(root / 'data' / 'master.tsv', backup / 'master.tsv')
    pending = root / 'batches' / 'pending'
    changed_batches = 0
    moved_ids = {r['id'] for r in imgs}
    if pending.exists():
        for bp in sorted(pending.glob('B*.tsv')):
            if bp.name.endswith(('.out.tsv', '.issues.tsv')):
                continue
            name = bp.stem
            batches = read_tsv(bp, BATCH_COLS)
            if not any(r['id'] in moved_ids for r in batches):
                continue
            changed_batches += 1
            for file in [bp, pending / f'{name}.out.tsv', pending / f'{name}.issues.tsv']:
                if file.exists():
                    shutil.copyfile(file, backup / file.name)
            kept = [r.copy() for r in batches if r['id'] not in moved_ids]
            for x in kept:
                if x.get('dup_of') in moved_ids:
                    x['dup_of'] = ''; x['en'] = ''
            if kept:
                write_tsv(bp, kept, BATCH_COLS)
            else:
                bp.unlink()
            for suff, cols in [('.out.tsv', ['id','en','note']), ('.issues.tsv', ISS_COLS)]:
                f = pending / f'{name}{suff}'
                if f.exists():
                    rows = read_tsv(f, cols, header_optional=(suff == '.out.tsv'))
                    if kept:
                        write_tsv(f, [x for x in rows if x['id'] not in moved_ids and x['id'] in {r['id'] for r in kept}], cols)
                    else:
                        f.unlink()
    for x in imgs:
        manifest.append({'asset_id': x['id'], 'scene': x['scene'], 'asset_kind': x['kind'],
                         'source_label': x['jp'], 'source_asset': '', 'build_asset': '',
                         'approved_asset': '', 'policy': 'preserve', 'legacy_en': x['en'],
                         'note': f'legacy_status={x["status"]}; {x["note"]}'})
    write_tsv(mp, manifest, GRAPHIC_COLS)
    save_master(root, [x for x in master if x['id'] not in moved_ids])
    print(f'quarantine-graphics: {len(imgs)} asset tách sang data/graphics_manifest.tsv, '
          f'{changed_batches} mẻ pending đã lọc; backup: {backup.relative_to(root)}. '
          'Chưa sửa ROM/adapter: phải tự kiểm lại logo trong bản build!')

# --------------------------------------------------------------------------- v2.2: translated textures
# A UI label drawn as tiles (menu header, button, stat label) may be translated: only the letters are redrawn and
# every background pixel stays as it was. Painting a solid-colour box over the old letters is forbidden.
LOGO_KINDS = {'logo', 'title_logo', 'title_art', 'title_screen', 'title_graphic', 'title_card', 'series_logo', 'logo_tile',
              'tile_logo', 'artwork', 'illustration', 'insignia', 'emblem', 'splash_screen', 'effect_atlas', 'portrait'}

def texture_problems(orig: Path, new: Path) -> list[tuple[str, str]]:
    """[(code, detail)] for a translated texture: same size, background kept, no solid fill over the old text."""
    try:
        from PIL import Image
    except ImportError:
        return [('UNVERIFIED', 'cần Pillow (pip install pillow) để so ảnh')]
    try:
        a = Image.open(orig).convert('RGBA'); b = Image.open(new).convert('RGBA')
    except Exception as e:  # noqa: BLE001
        return [('UNVERIFIED', f'không mở được ảnh: {e}')]
    if a.size != b.size:
        return [('SIZE_CHANGED', f'{a.size} → {b.size}: texture đổi kích thước, kiểm lại vùng nới khung')]
    W, H = a.size
    pa, pb = a.load(), b.load()
    changed = [[pa[x, y] != pb[x, y] for x in range(W)] for y in range(H)]
    n_changed = sum(map(sum, changed))
    out = []
    if n_changed > 0.6 * W * H:
        out.append(('BACKGROUND_REPLACED', f'{n_changed}/{W * H} pixel đổi: nền texture không còn giữ nguyên'))
    T = 8
    solid = []
    for ty in range(0, H, T):
        for tx in range(0, W, T):
            cells = [(x, y) for y in range(ty, min(ty + T, H)) for x in range(tx, min(tx + T, W)) if changed[y][x]]
            area = min(T, W - tx) * min(T, H - ty)
            if len(cells) < max(16, area // 2):
                continue  # letters are thin strokes; a box fills most of the tile
            cnt = collections.Counter(pb[x, y] for x, y in cells)
            top, k = cnt.most_common(1)[0]
            before = {pa[x, y] for x, y in cells}
            if k >= 0.85 * len(cells) and len(before) >= 3:
                solid.append(f'({tx},{ty})')
    if solid:
        out.append(('SOLID_FILL', f'{len(solid)} ô 8×8 bị tô một màu đè lên nền gốc: ' + ' '.join(solid[:12]) + (' …' if len(solid) > 12 else '')))
    return out

def cmd_texture_check(a):
    root = root_of(a)
    probs = texture_problems(Path(a.orig), Path(a.new))
    for code, detail in probs:
        print(f'BLOCK {code}: {detail}')
    if not probs:
        print('texture-check: nền giữ nguyên, không có khối màu tô đè')
    rows = [{'asset_id': f'{a.orig} → {a.new}', 'severity': 'BLOCK', 'code': c, 'detail': d} for c, d in probs]
    write_tsv(root / 'audit' / 'texture_issues.tsv', rows, GRAPHIC_ISS_COLS)
    return 1 if probs else 0

# --------------------------------------------------------------------------- v2.2: checkpoints
CHECKPOINT_CMDS = {'init', 'migrate', 'merge', 'apply', 'readback', 'graphics-check', 'texture-check', 'handoff', 'progress', 'checkpoint', 'quarantine-graphics', 'clean'}

def save_checkpoint(root: Path, cmd: str, argv: list[str], note: str = '') -> None:
    """data/checkpoint.json: the last thing done, so a new session continues from there without asking."""
    p = root / 'data' / 'checkpoint.json'
    try:
        old = json.loads(p.read_text(encoding='utf-8')) if p.is_file() else {}
    except Exception:  # noqa: BLE001
        old = {}
    old = scrub_checkpoint(old)
    hist = (old.get('history') or [])[-19:]
    entry = {'at': datetime.datetime.now().isoformat(timespec='seconds'), 'cmd': ' '.join([cmd] + argv)}
    if note:
        entry['note'] = note
    hist.append(entry)
    pr = load_progress(root)
    web = pr.get('web') if isinstance(pr.get('web'), dict) else {}
    data = {'last': entry, 'note': note or old.get('note', ''), 'web_done': int(web.get('done', 0) or 0),
            'merged_batches': len(pr.get('merged', []) or []), 'history': hist}
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    os.replace(tmp, p)

# v2.2.2: words that a later session reads as "the owner said stop". Nobody said stop – a checkpoint only says
# where the work is and what comes next, so these words are refused in its note.
PAUSE_RE = re.compile(r'tạm\s*dừng|tạm\s*ngưng|dừng\s*lại|ngừng|đang\s*chờ|chờ\s*(lệnh|duyệt|xác\s*nhận|chủ)|'
                      r'\bpaus|\bon\s*hold\b|\bwaiting\b|\bawait|\bstop|\bhalt|'
                      r'điểm\s*bàn\s*giao|bàn\s*giao\s*tại|khi\s*tiếp\s*tục|phiên\s*sau|lần\s*sau|next\s*session|hand\s*-?\s*off\s*(at|point)|'
                      r'resum|\bcontinue\s+command|lệnh\s*continue|chờ\s*continue', re.I)   # v2.2.3, v2.2.7

# v2.2.4: an old note with such words stays out of the file (Codex read the JSON itself and took it for an order)
OLD_KIT_FILES = ('CHANGELOG_v2.2.2_NOPAUSE.md', 'CHANGELOG_v2.2.3_NOHANDOFF.md')

def scrub_checkpoint(c: dict) -> dict:
    if not isinstance(c, dict):
        return {}
    if PAUSE_RE.search(str(c.get('note') or '')):
        c['note'] = ''
    for k in ('last',):
        if isinstance(c.get(k), dict) and PAUSE_RE.search(str(c[k].get('note') or '')):
            c[k].pop('note', None)
    hist = []
    for e in c.get('history') or []:
        if isinstance(e, dict):
            if PAUSE_RE.search(str(e.get('note') or '')):
                e = {k: v for k, v in e.items() if k != 'note'}
            if PAUSE_RE.search(str(e.get('cmd') or '')):
                continue
            hist.append(e)
    c['history'] = hist
    return c

def tidy_project(root: Path) -> None:
    """Every command: old checkpoint notes and the old kit change logs out of the agent's way."""
    p = root / 'data' / 'checkpoint.json'
    if p.is_file():
        try:
            raw = p.read_text(encoding='utf-8')
            c = json.loads(raw)
            new = json.dumps(scrub_checkpoint(c), ensure_ascii=False, indent=1)
            if new != raw and json.loads(new) != json.loads(raw):
                tmp = p.with_suffix('.tmp'); tmp.write_text(new, encoding='utf-8'); os.replace(tmp, p)
        except Exception:  # noqa: BLE001
            pass
    for f in OLD_KIT_FILES:
        try:
            (root / f).unlink()
        except Exception:  # noqa: BLE001
            pass

def cmd_checkpoint(a):
    root = root_of(a)
    if a.text and PAUSE_RE.search(a.text):
        raise Fail('ghi chú checkpoint chỉ ghi "đã xong gì; bước kế tiếp". Không ghi tạm dừng / đang chờ / paused: '
                   'không ai yêu cầu dừng, và phiên sau sẽ đọc nhầm thành lệnh dừng. Viết lại, ví dụ: '
                   '"xong B0002; tiếp: dịch B0003"')
    print('checkpoint: đã lưu' + (f' — {a.text}' if a.text else ''))
    return 0

def graphics_issues(root: Path) -> tuple[list[dict], int]:
    state = load_cfg(root).get('graphics_inventory_state', 'unverified')
    mp = root / 'data' / 'graphics_manifest.tsv'
    items = read_tsv(mp, GRAPHIC_COLS) if mp.exists() else []
    iss = []
    def issue(x, code, detail):
        iss.append({'asset_id': x.get('asset_id',''), 'severity': 'BLOCK', 'code': code, 'detail': detail})
    if state not in ('inventoried', 'no_graphics_confirmed'):
        iss.append({'asset_id': '(inventory)', 'severity': 'BLOCK', 'code': 'UNVERIFIED',
                    'detail': 'chưa kiểm kê logo/title art; điền manifest và đặt graphics_inventory_state=inventoried'})
    if state == 'inventoried' and not items:
        iss.append({'asset_id': '(inventory)', 'severity': 'BLOCK', 'code': 'EMPTY_INVENTORY',
                    'detail': 'đã khai inventoried nhưng manifest trống'})
    if state == 'no_graphics_confirmed' and items:
        iss.append({'asset_id': '(inventory)', 'severity': 'BLOCK', 'code': 'STATE_MISMATCH',
                    'detail': 'đã khai không có logo raster nhưng manifest có asset'})
    for x in items:
        policy = (x.get('policy') or 'preserve').strip()
        if policy not in {'preserve', 'approved_replace', 'translate_texture'}:
            issue(x, 'INVALID_POLICY', f'policy={policy}'); continue
        if policy == 'translate_texture':
            if (x.get('asset_kind') or '').strip().lower() in LOGO_KINDS:
                issue(x, 'LOGO_NOT_TRANSLATABLE', 'logo/title art/minh hoạ luôn giữ nguyên (policy=preserve)'); continue
            sa, ba = x.get('source_asset', ''), x.get('build_asset', '')
            if not sa or not ba or sa == ba or not (root / sa).is_file() or not (root / ba).is_file():
                issue(x, 'UNVERIFIED', 'translate_texture cần source_asset (PNG từ ROM sạch) và build_asset (PNG từ ROM build), 2 file riêng'); continue
            for code, detail in texture_problems(root / sa, root / ba):
                issue(x, code, detail)
            continue
        sa, ba = x.get('source_asset',''), x.get('build_asset','')
        if not sa or not ba:
            issue(x, 'UNVERIFIED', 'thiếu source_asset/build_asset đã giải mã từ hai ROM khác nhau'); continue
        if sa == ba:
            issue(x, 'INVALID_PATH', 'source_asset và build_asset phải là 2 file riêng'); continue
        sp, bp = root / sa, root / ba
        if not sp.is_file() or not bp.is_file():
            issue(x, 'UNVERIFIED', 'không thấy nguồn/đích để so sánh'); continue
        baseline = sp if policy == 'preserve' else root / (x.get('approved_asset') or '')
        if policy == 'approved_replace' and (not x.get('approved_asset') or not baseline.is_file()):
            issue(x, 'UNVERIFIED', 'thiếu file graphic thay thế đã được chủ dự án phê duyệt'); continue
        if baseline == bp:
            issue(x, 'INVALID_PATH', 'approved_asset và build_asset phải là 2 file riêng'); continue
        def digest(p):
            h = hashlib.sha256()
            with p.open('rb') as f:
                for b in iter(lambda:f.read(1<<20), b''):
                    h.update(b)
            return h.digest()
        if digest(baseline) != digest(bp):
            issue(x, 'GRAPHIC_CHANGED', 'logo/ảnh khác asset gốc hoặc file approved_asset')
    return iss, len(items)

def cmd_graphics_check(a):
    root = root_of(a)
    iss, n = graphics_issues(root)
    p = root / 'audit' / 'graphics_issues.tsv'
    write_tsv(p, iss, GRAPHIC_ISS_COLS)
    if n == 0:
        print('graphics-check: 0 asset được khai báo — ' + ('UNVERIFIED: chưa kiểm kê logo/title art.' if iss else 'đã khai xác minh không có raster graphics; chỉ kiểm text thật.'))
        for i in iss: print(f'  {i["asset_id"]}: {i["code"]} {i["detail"]}')
    else:
        print(f'graphics-check: {n} asset; lỗi/chưa xác minh {len(iss)} — {p.relative_to(root)}')
        for i in iss[:8]:
            print(f'  {i["asset_id"]}: {i["code"]} {i["detail"]}')
    return 1 if iss else 0

def cmd_next(a):
    root = root_of(a); cfg = load_cfg(root)
    pend = pending_batches(root)
    if pend:
        name = pend[0]
        bp, op, _ = bpaths(root, name)
        n = sum(1 for r in read_tsv(bp, BATCH_COLS) if r['ctx'] != '1' and not r['dup_of'])
        print(f'{name}\t{n} dòng cần dịch\tđọc {bp.relative_to(root)}\tghi {op.relative_to(root)}' + ('\t(.out.tsv đã có, làm tiếp)' if op.exists() else ''))
        return
    master = load_master(root)
    require_text_only(master, 'next')
    want = 'flag' if a.flags else 'todo'
    if want == 'todo' and repo_configured(cfg) and web_done(root) < 3 and any(r['status'] == 'todo' for r in master):
        raise Fail('chưa đánh dấu mốc 1–3 trên web. Mỗi mốc xong thì đánh dấu ngay, kèm 1 câu cho người chơi, ví dụ: '
                   '`python tools/lean.py progress --done 3 --note "The English font is in; translation starts now."` '
                   '(lệnh tự đẩy PROGRESS.md lên GitHub), rồi chạy lại `next`.')
    size = int(a.size or cfg.get('batch_size', 500))
    canon = {}
    for r in master:
        canon.setdefault(dkey(r, cfg), r)
    idx = [i for i, r in enumerate(master) if r['status'] == want]
    if not idx:
        print(f'HẾT: không còn dòng {want}. ' + ('Chuyển sang phase tiếp theo (xem AGENTS.md).' if want == 'todo' else ''))
        return
    def dup_target(r, chosen):
        if not cfg.get('dedupe') or a.flags:
            return None
        c = canon[dkey(r, cfg)]
        if c is r:
            return None
        if c['status'] in ('done', 'keep') or c['id'] in chosen:
            return c
        return None
    sel, chosen, work = [], set(), 0
    for i in idx:
        r = master[i]
        if work >= size and r['scene'] != master[sel[-1]]['scene']:
            break
        if work >= size * 1.5:
            break
        sel.append(i); chosen.add(r['id'])
        if dup_target(r, chosen) is None:
            work += 1
    rows = []
    first = master[sel[0]]
    ctx = [r for r in master[max(0, sel[0] - 5):sel[0]] if r['scene'] == first['scene'] and r['status'] in ('done', 'keep')]
    for r in ctx:
        rows.append({**r, 'ctx': '1', 'dup_of': ''})
    for i in sel:
        r = master[i]
        c = dup_target(r, chosen)
        if c is not None:
            pre = c['en'] if c['status'] in ('done', 'keep') else ''
            rows.append({**r, 'ctx': '', 'dup_of': c['id'], 'en': pre})
        else:
            rows.append({**r, 'ctx': '', 'dup_of': '', 'en': r['en'] if a.flags else ''})
    pr = load_progress(root)
    name = f"B{pr.get('next_batch_no', 1):04d}"
    pr['next_batch_no'] = pr.get('next_batch_no', 1) + 1
    bp, op, _ = bpaths(root, name)
    write_tsv(bp, rows, BATCH_COLS)
    save_progress(root, pr)
    print(f'{name}\t{work} dòng cần dịch ({len(sel) - work} dòng trùng tự điền, {len(ctx)} dòng ngữ cảnh)\tđọc {bp.relative_to(root)}\tghi {op.relative_to(root)}')

def cmd_wrap(a):
    root = root_of(a); cfg = load_cfg(root); T = Text(cfg, root)
    brows, rows, out = joined(root, a.batch, cfg)
    kinds = {r['id']: r['kind'] for r in rows}
    n = 0
    for i, o in out.items():
        if o['en'] and o['en'] != '=':
            w = T.wrap(o['en'], kinds[i])
            if w != o['en']:
                o['en'] = w; n += 1
    _, op, _ = bpaths(root, a.batch)
    write_tsv(op, list(out.values()), ['id', 'en', 'note'])
    print(f'wrap {a.batch}: {n} dòng được xuống dòng lại')

def cmd_check(a):
    root = root_of(a); cfg = load_cfg(root); T = Text(cfg, root); gl = load_gloss(root)
    if a.all:
        master = load_master(root)
        rows = [r for r in master if r['status'] in ('done', 'keep', 'flag') or is_graphic(r)]
        iss = check_rows(rows, T, gl) + consistency(master, cfg)
        p = root / 'audit' / 'issues_all.tsv'
        write_tsv(p, iss, ISS_COLS)
        print(f'check --all: {len(rows)} dòng đã dịch / {len(master)}; ' + summarize(iss))
        print(f'chi tiết: {p.relative_to(root)}')
        return 1 if any(i['severity'] == 'BLOCK' for i in iss) else 0
    brows, rows, out = joined(root, a.batch, cfg)
    given = [r for r in rows if r['_given'] or r['dup_of']]
    missing = [r for r in rows if not r['en'] and not r['dup_of']]
    iss = check_rows([r for r in rows if r['en'] or r['dup_of']], T, gl)
    _, _, ip = bpaths(root, a.batch)
    write_tsv(ip, iss, ISS_COLS)
    print(f'check {a.batch}: {len(given)}/{len(rows)} dòng có bản dịch' + (f', {len(missing)} dòng chưa dịch' if missing else '') + '; ' + summarize(iss))
    return 1 if any(i['severity'] == 'BLOCK' for i in iss) else 0

def cmd_merge(a):
    root = root_of(a); cfg = load_cfg(root); T = Text(cfg, root); gl = load_gloss(root)
    brows, rows, out = joined(root, a.batch, cfg)
    master = load_master(root)
    require_text_only(master, 'merge')
    pos = {r['id']: i for i, r in enumerate(master)}
    have = [r for r in rows if r['en']]
    left = [r for r in rows if not r['en']]
    iss = check_rows(have, T, gl)
    blocked = collections.defaultdict(list)
    for i in iss:
        if i['severity'] == 'BLOCK':
            blocked[i['id']].append(f"{i['code']}: {i['detail']}")
    c = collections.Counter()
    for r in have:
        if r['id'] not in pos:
            raise Fail(f'id {r["id"]} không có trong master')
        m = master[pos[r['id']]]
        m['en'] = r['en']
        note = r['note']
        if r['id'] in blocked:
            m['status'] = 'flag'
            note = ('BLOCK ' + '; '.join(blocked[r['id']]) + (' | ' + note if note else ''))[:400]
        else:
            m['status'] = r['status']
        if note or m['status'] != 'flag':
            m['note'] = note
        c[m['status']] += 1
    # propagate to later duplicates still todo (keeps whole-game consistency)
    if cfg.get('dedupe'):
        best = {}
        for m in master:
            if m['status'] in ('done', 'keep'):
                best.setdefault(dkey(m, cfg), m)
        for m in master:
            if m['status'] == 'todo':
                b = best.get(dkey(m, cfg))
                if b is not None:
                    m['en'], m['status'] = b['en'], b['status']; c['auto_dup'] += 1
    save_master(root, master)
    bp, op, ip = bpaths(root, a.batch)
    done = root / 'batches' / 'done'
    done.mkdir(parents=True, exist_ok=True)
    for p in (bp, op, ip):
        if p.exists():
            shutil.move(str(p), str(done / p.name))
    pr = load_progress(root)
    pr.setdefault('merged', []).append(a.batch)
    pr['last_batch'] = a.batch
    save_progress(root, pr)
    stat = write_status(root, master, quiet=True)
    print(f"merge {a.batch}: done {c['done']}, keep {c['keep']}, flag {c['flag']}, tự điền trùng {c['auto_dup']}"
          + (f', {len(left)} dòng chưa dịch → giữ todo cho mẻ sau' if left else '')
          + f" | toàn game: {stat['done'] + stat['keep']}/{stat['total']} ({stat['pct']}%), flag {stat['flag']}, còn {stat['todo']}")
    web_after_merge(root, cfg, stat)

def cmd_apply(a):
    root = root_of(a); cfg = load_cfg(root); T = Text(cfg, root); gl = load_gloss(root)
    audit_n = AUDIT_TAGS.get(a.tag)
    if audit_n and repo_configured(cfg) and web_done(root) < 4 + audit_n:
        need = 4 + audit_n
        raise Fail(f'apply --tag {a.tag}: lượt audit này đi sau mốc {need} ({WEB_STAGES[need - 1]}). Làm cho xong bước trước: '
                   'build lại → readback → graphics-check → `handoff` (handoff tự đánh dấu mốc và đẩy lên GitHub), rồi apply lại.')
    fx = read_tsv(arg_path(a, a.file))
    if fx and 'en_new' not in fx[0]:
        raise Fail('file sửa cần cột: id  en_new  reason  [en_old]')
    master = load_master(root)
    pos = {r['id']: i for i, r in enumerate(master)}
    bad = [f['id'] for f in fx if f['id'] in pos and is_graphic(master[pos[f['id']]])]
    if bad:
        raise Fail(f'apply từ chối sửa logo/đồ họa {bad[:5]}: dùng graphics_manifest.tsv, không sửa text!')
    applied, conflict, missing = [], [], []
    for f in fx:
        i = pos.get(f['id'])
        if i is None:
            missing.append(f['id']); continue
        m = master[i]
        if f.get('en_old') and f['en_old'] != m['en'] and not a.force:
            conflict.append(f['id']); continue
        m['en'] = m['jp'] if f['en_new'] == '=' else f['en_new']
        m['status'] = 'keep' if f['en_new'] == '=' else 'done'
        m['note'] = (a.tag + ': ' + f.get('reason', '')).strip()[:400]
        applied.append(m)
    iss = check_rows(applied, T, gl)
    for i in iss:
        if i['severity'] == 'BLOCK':
            m = master[pos[i['id']]]; m['status'] = 'flag'; m['note'] = (f"BLOCK {i['code']}: {i['detail']} | " + m['note'])[:400]
    save_master(root, master)
    write_status(root, master, quiet=True)
    if audit_n:
        pr = load_progress(root)
        au = pr.setdefault('audits', {})
        au[a.tag] = int(au.get(a.tag, 0) or 0) + len(applied)
        save_progress(root, pr)
    print(f'apply: {len(applied)} dòng; xung đột en_old {len(conflict)} {conflict[:5]}; không thấy id {len(missing)} {missing[:5]}; ' + summarize(iss, 10))

def cmd_scenes(a):
    root = root_of(a)
    master = load_master(root)
    cfg = load_cfg(root)
    if repo_configured(cfg) and web_done(root) == 3 and not any(r['status'] == 'todo' for r in master):
        web_tick(root, cfg, 4)   # the voice read starts: batch translation is done
    kinds = set(a.kind.split(',')) if a.kind else None
    out = root / (a.out or 'review')
    out.mkdir(parents=True, exist_ok=True)
    by = collections.OrderedDict()
    for r in master:
        if kinds and r['kind'] not in kinds:
            continue
        by.setdefault(r['scene'] or '_noscene', []).append(r)
    for sc, rs in by.items():
        safe = re.sub(r'[^A-Za-z0-9_.-]+', '_', sc)[:80]
        lines = [f"{r['id']} | {r['speaker'] or '-'} | {r['en'] or '(TODO)'}" for r in rs]
        (out / f'{safe}.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'scenes: {len(by)} file trong {out.relative_to(root)}/')

def cmd_readback(a):
    root = root_of(a)
    master = load_master(root)
    dump = {r['id']: r for r in read_tsv(arg_path(a, a.file), ['id', 'text'], header_optional=True)}
    bad, miss = [], []
    for m in master:
        if m['status'] not in ('done', 'keep'):
            continue
        d = dump.get(m['id'])
        if d is None:
            miss.append({'id': m['id'], 'severity': 'BLOCK', 'code': 'NOT_IN_ROM', 'detail': 'không có trong dump'})
        elif d['text'].rstrip() != m['en'].rstrip():
            bad.append({'id': m['id'], 'severity': 'BLOCK', 'code': 'READBACK', 'detail': f"ROM: {d['text'][:80]}"})
    p = root / 'build' / 'readback_issues.tsv'
    write_tsv(p, bad + miss, ISS_COLS)
    print(f'readback: {len(dump)} dòng trong dump; lệch {len(bad)}; thiếu {len(miss)} → {p.relative_to(root)}')
    return 1 if bad or miss else 0

def write_status(root: Path, master=None, quiet=False) -> dict:
    master = master if master is not None else load_master(root)
    c = collections.Counter(r['status'] for r in master)
    tot = len(master)
    st = {'total': tot, 'done': c['done'], 'keep': c['keep'], 'flag': c['flag'], 'todo': c['todo'],
          'pct': round(100 * (c['done'] + c['keep']) / tot, 1) if tot else 0.0,
          'uncertain': sum(1 for r in master if r['note'].startswith('?'))}
    pr = load_progress(root)
    pr.update(st)
    pr['updated'] = datetime.datetime.now().isoformat(timespec='seconds')
    save_progress(root, pr)
    if not quiet:
        kinds = collections.Counter((r['kind'], r['status']) for r in master)
        print(f"tổng {tot}: done {c['done']}, keep {c['keep']}, flag {c['flag']}, todo {c['todo']} ({st['pct']}%), ghi chú '?' {st['uncertain']}")
        ks = sorted({k for k, _ in kinds})
        for k in ks:
            print(f"  {k or '-'}: " + ', '.join(f'{s} {kinds[(k, s)]}' for s in ('done', 'keep', 'flag', 'todo') if kinds[(k, s)]))
        print(f"mẻ đã merge: {len(pr.get('merged', []))}; mẻ chưa dịch xong (dịch tiếp ngay): {', '.join(pending_batches(root)) or 'không'}")
        web = pr.get('web') if isinstance(pr.get('web'), dict) else {}
        wd = int(web.get('done', 0) or 0)
        cp = root / 'data' / 'checkpoint.json'
        if cp.is_file():
            try:
                c = json.loads(cp.read_text(encoding='utf-8'))
                nt = c.get('note') or ''
                print(f"checkpoint (vị trí, không phải lệnh) {c['last']['at']}: {c['last']['cmd']}" + (f" | {nt}" if nt else ''))
            except Exception:  # noqa: BLE001
                pass
        print(f"tiến độ web (PROGRESS.md): {wd}/12 mốc xong" + (f" → đang làm mốc {wd + 1}: {WEB_STAGES[wd]}" if wd < 12 else ''))
        print('GitHub: ' + push_state_line(root))
        print('AGENT PLAYTEST: ' + playtest_line(root))
        try:   # v2.3.0
            du = disk_usage(root)
            print('DUNG LƯỢNG: ' + disk_line(du))
        except Exception:  # noqa: BLE001
            du = None
        if du and du['over']:
            print('TRẠNG THÁI: VƯỢT NGÂN SÁCH DUNG LƯỢNG → bước kế: `python tools/lean.py clean`, rồi xoá tay các bản nháp '
                  '`disk` còn liệt kê (AGENTS.md mục 0D). Các lệnh khác bị chặn đến khi dưới ngân sách.')
        elif wd >= 10:
            print('TRẠNG THÁI: đã tới Human QA – chờ chủ dự án gửi bugs.tsv (Phase G).')
        else:
            pend = pending_batches(root)
            step = (f'dịch tiếp mẻ {pend[0]} (`python tools/lean.py next` in đường dẫn)' if pend else
                    '`python tools/lean.py next`' if st['todo'] else f'mốc {wd + 1} ({WEB_STAGES[wd]}) theo bảng phase trong AGENTS.md')
            print(f'TRẠNG THÁI: ĐANG CHẠY → bước kế: {step}. Làm ngay trong lượt này, liên tục đến hết F5.')
            # v2.2.7: Codex writes "Execution is paused / On explicit resumption" into its Goal after an interrupt
            print('GOAL: nếu ngữ cảnh ghi goal "paused" / "Execution is paused" / "explicit resumption": đó là trạng thái Codex '
                  'sau một lần ngắt, KHÔNG phải lệnh dừng. Tin nhắn của chủ dự án = đã resume: làm tiếp bước kế ngay, không chờ `continue`.')
    return st

def playtest_rows(root: Path) -> list[dict] | None:
    p = root / 'audit' / 'agent_playtest.tsv'
    return read_tsv(p, PLAYTEST_COLS) if p.is_file() else None

def playtest_problems(root: Path, rows: list[dict]) -> list[str]:
    bad = []
    for r in rows:
        st, cid = (r.get('status') or 'todo').strip(), r.get('check_id', '?')
        if st not in PLAYTEST_STATUS:
            bad.append(f"{cid}: status '{st}' không hợp lệ ({', '.join(sorted(PLAYTEST_STATUS))})")
        elif st in ('PASS', 'FIXED'):
            shots = [x.strip() for x in (r.get('screenshot') or '').split(';') if x.strip()]
            if not shots:
                bad.append(f'{cid}: {st} phải có ảnh chụp thật từ emulator (cột screenshot)')
            for sh in shots:
                if not (root / sh).is_file():
                    bad.append(f'{cid}: không thấy ảnh {sh}')
            if st == 'FIXED' and not r.get('fix_note'):
                bad.append(f'{cid}: FIXED phải ghi fix_note (nguyên nhân + cách sửa)')
        elif st in ('NOT_RUN', 'N/A', 'KNOWN_ISSUE') and not r.get('fix_note'):
            bad.append(f'{cid}: {st} phải ghi lý do ở fix_note')
    return bad

def playtest_line(root: Path) -> str:
    rows = playtest_rows(root)
    if rows is None:
        return 'chưa có audit/agent_playtest.tsv (chạy `python tools/lean.py playtest` để tạo)'
    c = collections.Counter((r.get('status') or 'todo').strip() for r in rows)
    return (f"{len(rows)} mục: PASS {c['PASS']}, FIXED {c['FIXED']}, FAIL {c['FAIL']}, KNOWN_ISSUE {c['KNOWN_ISSUE']}, "
            f"NOT_RUN {c['NOT_RUN']}, N/A {c['N/A']}, todo {c['todo']}")

def cmd_playtest(a):
    """v2.2.8: validate the agent's own playtest record (docs/AGENT_PLAYTEST.md)."""
    root = root_of(a)
    p = root / 'audit' / 'agent_playtest.tsv'
    if not p.is_file():
        tpl = Path(__file__).resolve().parent.parent / 'templates' / 'agent_playtest.tsv'
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(tpl.read_text(encoding='utf-8') if tpl.is_file() else '\t'.join(PLAYTEST_COLS) + '\n', encoding='utf-8')
        print(f'đã tạo {p.relative_to(root)} từ mẫu')
    rows = playtest_rows(root) or []
    print('agent playtest: ' + playtest_line(root))
    for r in rows:
        st = (r.get('status') or 'todo').strip()
        if st in ('todo', 'FAIL'):
            print(f"  {st:5} {r.get('check_id', '')}  {r.get('area', '')}: {r.get('what', '')[:90]}")
    bad = playtest_problems(root, rows)
    for b in bad:
        print('  SAI: ' + b)
    left = sum(1 for r in rows if (r.get('status') or 'todo').strip() in ('todo', 'FAIL'))
    if not rows:
        raise Fail('agent_playtest.tsv trống: chép lại templates/agent_playtest.tsv')
    if bad or left:
        print('→ chơi thử đúng các mục trên trong emulator (docs/AGENT_PLAYTEST.md), sửa, build lại, chụp ảnh, ghi lại, rồi chạy lại `playtest`.')
        return 1
    print('agent playtest: xong (không còn todo/FAIL).')
    return 0

# ---------------------------------------------------------------- v2.2.9 textfit
SENT_END_RE = re.compile(r'[.!?…~♪]["\'”’)\]]*$')
AWKWARD_END = {'a', 'an', 'the', 'of', 'to', 'in', 'on', 'at', 'by', 'for', 'with', 'from', 'into', 'onto', 'and', 'or',
               'but', 'nor', 'my', 'your', 'his', 'her', 'its', 'our', 'their', 'this', 'that', 'these', 'those', 'mr.',
               'mrs.', 'ms.', 'dr.', 'lord', 'lady', 'sir', 'king', 'queen', 'prince', 'princess', 'master', 'not', 'very'}
FIT_GATE = {'ORPHAN_PAGE', 'DYN_UNKNOWN', 'FIT_OVERFLOW'}
FIX_COLS = ['id', 'en_new', 'reason', 'en_old']

def fit_limits(T: 'Text', kind: str) -> tuple[int, int, dict]:
    lim = T.limit(kind)
    ml = int(lim.get('max_line') or 0)
    if not ml and lim.get('box_w'):
        ml = int(lim['box_w']) - int(lim.get('pad_l', 0) or 0) - int(lim.get('pad_r', 0) or 0) - int(lim.get('reserve_px', 0) or 0)
    return ml, int(lim.get('max_lines') or 0), lim

def _plain(T, w: str) -> str:
    return (T.tok.sub('', w) if T.tok else w).strip()

def _ends_sentence(T, text: str) -> bool:
    return bool(SENT_END_RE.search(_plain(T, text)))

def _hard_break(T, prev: str, nxt: str, lim: dict, note: str) -> bool:
    """Page break tied to the event/rhythm of the original: keep it."""
    if lim.get('keep_page_breaks') or 'ok:page' in note:
        return True
    if not T.tok:
        return False
    for t in (T.tok.findall(prev.strip()[-40:]) + T.tok.findall(nxt.strip()[:40])):
        if t not in (T.lb, T.pb) and not (T.free and T.free.fullmatch(t)):
            if prev.rstrip().endswith(t) or nxt.lstrip().startswith(t):
                return True
    return False

def reflow_segment(T, words: list[str], ml: int, mn: int, first_reserve: int = 0) -> list[list[str]] | None:
    """Lay out one block of words (no hard break inside) into pages of lines.
    Whole-block DP: low raggedness, page ends at sentence ends, no orphan words, as few pages as possible."""
    n = len(words)
    if n == 0 or ml <= 0:
        return None
    mn = mn or 99
    sp = T.width(' ')
    wid = [T.width(w) for w in words]
    import functools, sys as _s
    _s.setrecursionlimit(max(10000, _s.getrecursionlimit()))

    def lw(i, j):
        return sum(wid[i:j]) + sp * (j - i - 1)

    @functools.lru_cache(maxsize=None)
    def best(i: int, k: int, pages: int):
        # words[i:] start a line at row k of page number `pages`
        out = None
        cap = ml - (first_reserve if i == 0 else 0)
        for j in range(i + 1, n + 1):
            w = lw(i, j)
            if w > cap and j > i + 1:
                break
            over = 10000 if w > cap else 0
            line = words[i:j]
            if j == n:
                c = over
                if pages > 0 and k == 0 and (len(line) <= 2 or w < ml * 0.25):
                    c += 3000                      # orphan page
                elif n > 4 and k > 0 and len(line) <= 2 and w < ml * 0.3:
                    c += 400                       # orphan line
                cand = (c, [[line]])
            else:
                rag = ((ml - w) / ml) ** 2 * 100
                end_word = _plain(T, line[-1]).lower()
                awk = 120 if end_word in AWKWARD_END else 0
                sent = _ends_sentence(T, line[-1])
                cand = None
                if k + 1 < mn:                     # same page
                    sub = best(j, k + 1, pages)
                    c = over + rag + awk + sub[0]
                    lay = [list(sub[1][0])]; lay[0].insert(0, line); lay += sub[1][1:]
                    cand = (c, lay)
                sub = best(j, 0, 1)                # page break after this line (only "not first page" matters)
                c = over + awk + 250 + (0 if sent else 600) + (mn - k - 1) * (60 if mn < 99 else 0) + sub[0]
                if not sent:
                    c += rag
                lay = [[line]] + sub[1]
                if cand is None or c < cand[0]:
                    cand = (c, lay)
            if out is None or cand[0] < out[0]:
                out = cand
        return out
    return best(0, 0, 0)[1]

def reflow_text(T, en: str, kind: str, note: str = '') -> str | None:
    ml, mn, lim = fit_limits(T, kind)
    if not ml or not T.lb:
        return None
    pages = en.split(T.pb) if T.pb else [en]
    blocks, cur = [], [pages[0]]
    for prev, nxt in zip(pages, pages[1:]):
        if _hard_break(T, prev, nxt, lim, note):
            blocks.append(cur); cur = [nxt]
        else:
            cur.append(nxt)
    blocks.append(cur)
    out = []
    for bi, blk in enumerate(blocks):
        flat = ' '.join(pg.replace(T.lb, ' ') for pg in blk)
        words = [w for w in flat.split(' ') if w]
        res = reflow_segment(T, words, ml, mn if lim.get('pages') or mn else 0,
                             int(lim.get('first_line_reserve', 0) or 0) if bi == 0 else 0)
        if res is None:
            return None
        if not (lim.get('pages') and T.pb) and len(res) > 1:
            res = [[ln for pg in res for ln in pg]]
        out.extend(T.lb.join(' '.join(l) for l in pg) for pg in res)
    return T.pb.join(out) if T.pb else out[0]

def textfit_rows(rows: list[dict], T: 'Text', cfg: dict, suggest: bool = True) -> tuple[list[dict], list[dict]]:
    iss, fixes, seen_kind = [], [], set()
    def add(rid, sev, code, msg):
        iss.append({'id': rid, 'severity': sev, 'code': code, 'detail': msg})
    if not T.fw:
        add('(project)', 'BLOCK', 'NO_FONT_WIDTHS', 'chưa có font_widths: font FE là VWF, phải đo theo px thật '
            '(fonts/FE5/font_tool.py widths-json + chiều rộng token), không đếm số ký tự')
    dyn = re.compile(cfg['dynamic_token_regex']) if cfg.get('dynamic_token_regex') else None
    tw = cfg.get('token_widths', {})
    for r in rows:
        en, kind, note = r.get('en', ''), r.get('kind', ''), r.get('note', '')
        if r.get('status') == 'keep' or not en.strip() or is_graphic(r):
            continue
        ml, mn, lim = fit_limits(T, kind)
        if not ml:
            continue
        if kind not in seen_kind:
            seen_kind.add(kind)
            if not lim.get('source'):
                add(f'(kind:{kind or "default"})', 'WARN', 'BOX_UNVERIFIED',
                    'limits chưa ghi "source" (địa chỉ code/bảng ROM đã đo box_w, padding, max_lines) – không tự đoán')
        rid = r['id']
        if dyn:
            for t in set(dyn.findall(en)):
                if t not in tw:
                    add(rid, 'BLOCK', 'DYN_UNKNOWN', f'{t}: chưa có độ rộng tệ nhất trong token_widths')
        pages = T.pages(en)
        reserve = int(lim.get('first_line_reserve', 0) or 0)
        problems = False
        for pi, page in enumerate(pages):
            if mn and len(page) > mn:
                add(rid, 'BLOCK', 'FIT_OVERFLOW', f'trang {pi+1}: {len(page)} dòng > {mn} (tràn dọc)'); problems = True
            for li, line in enumerate(page):
                cap = ml - (reserve if pi == 0 and li == 0 else 0)
                w = T.width(line)
                if w > cap:
                    add(rid, 'BLOCK', 'FIT_OVERFLOW', f'trang {pi+1} dòng {li+1}: {w} > {cap} px (tràn ngang, tính cả biến dài nhất)'); problems = True
                if '  ' in line or (line and (line[0] == ' ' or line[-1] == ' ')) or (not _plain(T, line) and len(page) > 1):
                    add(rid, 'WARN', 'EXCESS_WHITESPACE', f'trang {pi+1} dòng {li+1}: dấu cách thừa / dòng trống'); problems = True
                if li + 1 < len(page):
                    nxt = page[li + 1]
                    nw = next((x for x in nxt.split(' ') if x), '')
                    if nw and T.width(line + ' ' + nw) <= cap and not _ends_sentence(T, line):
                        add(rid, 'WARN', 'PREMATURE_BREAK', f'trang {pi+1} dòng {li+1}: còn chỗ cho "{_plain(T, nw)}" (rộng {w}/{cap} px)'); problems = True
                    last = _plain(T, (line.split(' ') or [''])[-1]).lower()
                    if last in AWKWARD_END or re.fullmatch(r'\d+', last) or (re.search(r'[A-Za-z]-$', line) and re.match(r'[a-z]', _plain(T, nxt))):
                        add(rid, 'WARN', 'AWKWARD_BREAK', f'trang {pi+1} dòng {li+1}: ngắt sau "{last}"'); problems = True
            if len(page) >= 2:
                lastline = page[-1]
                words = [x for x in lastline.split(' ') if x]
                if len(words) <= 2 and T.width(lastline) < ml * 0.3 and sum(len(x.split(' ')) for x in page) > 4:
                    add(rid, 'WARN', 'ORPHAN_WORDS', f'trang {pi+1}: dòng cuối chỉ có "{_plain(T, lastline)}"'); problems = True
        for pi in range(len(pages) - 1):
            prev, nxt = T.pb.join([T.lb.join(pages[pi])]), T.lb.join(pages[pi + 1])
            if _hard_break(T, prev, nxt, lim, note):
                continue
            if not _ends_sentence(T, pages[pi][-1]):
                add(rid, 'WARN', 'AWKWARD_PAGE_BREAK', f'trang {pi+1} kết thúc giữa câu'); problems = True
            if mn and len(pages[pi]) < mn:
                add(rid, 'WARN', 'UNNECESSARY_PAGE', f'trang {pi+1} mới {len(pages[pi])}/{mn} dòng đã sang trang'); problems = True
        if len(pages) >= 2:
            lp = pages[-1]
            words = [x for x in ' '.join(lp).split(' ') if x]
            prev, nxt = T.lb.join(pages[-2]), T.lb.join(lp)
            if len(lp) == 1 and (len(words) <= 2 or T.width(lp[0]) < ml * 0.25) and not _hard_break(T, prev, nxt, lim, note):
                add(rid, 'BLOCK', 'ORPHAN_PAGE', f'trang cuối chỉ còn "{_plain(T, lp[0])}"'); problems = True
        if problems and suggest:
            sug = reflow_text(T, en, kind, note)
            if sug and sug != en:
                sp_now, sp_new = len(pages), len(sug.split(T.pb)) if T.pb else 1
                if sp_new < sp_now:
                    add(rid, 'WARN', 'EXTRA_PAGE', f'bố cục lại được {sp_new} trang thay vì {sp_now}')
                fixes.append({'id': rid, 'en_new': sug, 'reason': 'textfit: bố cục lại dòng/trang (cùng chữ, cùng mã)', 'en_old': en})
    return iss, fixes

def cmd_textfit(a):
    root = root_of(a); cfg = load_cfg(root); T = Text(cfg, root)
    master = load_master(root)
    rows = [r for r in master if r['status'] in ('done', 'flag')
            and (not a.kind or r.get('kind') == a.kind) and (not a.id or r['id'] == a.id)]
    iss, fixes = textfit_rows(rows, T, cfg)
    write_tsv(root / 'audit' / 'textfit.tsv', iss, ISS_COLS)
    write_tsv(root / 'audit' / 'textfit_fix.tsv', fixes, FIX_COLS)
    print(f'textfit: {len(rows)} dòng; ' + summarize(iss, 25))
    if fixes:
        print(f'  {len(fixes)} gợi ý bố cục lại (chỉ dời dấu cách/[n]/[p], không đổi chữ) → audit/textfit_fix.tsv. '
              'Đọc lại, bỏ dòng không hợp, rồi: python tools/lean.py apply audit/textfit_fix.tsv --tag textfit')
    if any(i['severity'] == 'BLOCK' for i in iss):
        print('  BLOCK còn lại không sửa được bằng bố cục: viết lại câu gọn hơn (giữ ý, giọng, mã) theo docs/TEXTBOX_FIT_GUIDE.md mục 4.')
        return 1
    return 0

def cmd_status(a):
    write_status(root_of(a))

def file_info(p: Path) -> dict:
    h = hashlib.sha1(); c = 0
    with p.open('rb') as f:
        for ch in iter(lambda: f.read(1 << 20), b''):
            h.update(ch); c = zlib.crc32(ch, c)
    return {'path': str(p), 'size': p.stat().st_size, 'crc32': f'{c & 0xffffffff:08X}', 'sha1': h.hexdigest()}

def find_file(root: Path, spec: str, exts=None) -> list[Path]:
    if not spec:
        return []
    p = root / spec
    if p.is_file():
        return [p]
    if p.is_dir():
        fs = [x for x in p.iterdir() if x.is_file() and (exts is None or x.suffix.lower() in exts)]
        return sorted(fs)
    return []

def cmd_handoff(a):
    root = root_of(a); cfg = load_cfg(root)
    master = load_master(root)
    require_text_only(master, 'handoff')
    giss, gtotal = graphics_issues(root)
    write_tsv(root / 'audit' / 'graphics_issues.tsv', giss, GRAPHIC_ISS_COLS)
    if giss:
        raise Fail(f'handoff: {len(giss)} vấn đề kiểm kê/logo/asset ({gtotal} asset) chưa được bảo vệ hoặc xác minh. Chạy graphics-check.')
    tf_iss, _ = textfit_rows([r for r in load_master(root) if r['status'] in ('done', 'flag')], Text(load_cfg(root), root), load_cfg(root), suggest=False)  # v2.2.9
    tf_block = [i for i in tf_iss if i['code'] in FIT_GATE]
    if tf_block:
        raise Fail(f"handoff: textfit còn {len(tf_block)} lỗi chặn ({', '.join(sorted({i['code'] for i in tf_block}))}), vd {tf_block[0]['id']}: {tf_block[0]['detail']}. Chạy `lean.py textfit`, sửa, rồi handoff lại.")
    prow = playtest_rows(root)   # v2.2.8
    if prow is not None:
        fails = [r.get('check_id', '?') for r in prow if (r.get('status') or '').strip() == 'FAIL']
        if fails:
            raise Fail(f'handoff: agent playtest còn FAIL {fails[:8]}. Sửa, build lại, chơi lại, ghi FIXED (hoặc KNOWN_ISSUE + KNOWN_ISSUES.md).')
        todo = sum(1 for r in prow if (r.get('status') or 'todo').strip() == 'todo')
        if todo:
            print(f'CẢNH BÁO: agent playtest còn {todo} mục todo – mốc 5 chỉ hợp lệ khi đã tự chơi thử (docs/AGENT_PLAYTEST.md).')
    st = write_status(root, master, quiet=True)
    T = Text(cfg, root); gl = load_gloss(root)
    iss = check_rows([r for r in master if r['status'] in ('done', 'keep', 'flag')], T, gl) + consistency(master, cfg)
    write_tsv(root / 'audit' / 'issues_all.tsv', iss, ISS_COLS)
    info = {'project': cfg.get('project_id'), 'game': cfg.get('game'), 'platform': cfg.get('platform'), 'revision': cfg.get('revision'),
            'created': datetime.datetime.now().isoformat(timespec='seconds'), 'progress': st,
            'issues': dict(collections.Counter(f"{i['severity']}:{i['code']}" for i in iss)),
            'graphics_verification': 'PASS_FILE_COMPARISON' if gtotal else 'NO_GRAPHICS_CONFIRMED',
            'graphics_count': gtotal,
            'clean_rom': [file_info(p) for p in find_file(root, cfg.get('clean_rom', ''), ROM_EXT)],
            'build_rom': [file_info(p) for p in find_file(root, cfg.get('build_rom', ''), ROM_EXT)],
            'patch': [file_info(p) for p in find_file(root, cfg.get('patch', ''), {'.ips', '.bps', '.xdelta', '.ppf', '.ups'})]}
    exp = cfg.get('clean_rom_crc32', '').upper()
    if exp and info['clean_rom'] and all(x['crc32'] != exp for x in info['clean_rom']):
        info['warning'] = f'ROM sạch không khớp CRC32 {exp}'
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M')
    zp = root / 'handoff' / f"handoff_{cfg.get('project_id') or 'project'}_{stamp}.zip"
    zp.parent.mkdir(parents=True, exist_ok=True)
    files = []
    for rel in ['AGENTS.md', 'GAME_BRIEF.md', 'DECISIONS.md', 'KNOWN_ISSUES.md', 'HUMAN_QA.md', 'bugs.tsv', 'audit/agent_playtest.tsv', 'data/checkpoint.json', 'audit/texture_issues.tsv',
                'data/master.tsv', 'data/glossary.tsv', 'data/graphics_manifest.tsv', 'data/project.json', 'data/progress.json', 'audit/issues_all.tsv',
                'audit/graphics_issues.tsv',
                'build/readback_issues.tsv']:
        if (root / rel).is_file():
            files.append(root / rel)
    for p in info['patch']:
        files.append(Path(p['path']))
    ad = root / cfg.get('adapter_dir', 'adapter')
    skipped = []
    if ad.is_dir():
        for p in sorted(ad.rglob('*')):
            if not p.is_file() or '__pycache__' in p.parts:
                continue
            if p.suffix.lower() in ROM_EXT or p.stat().st_size > 5 * 1024 * 1024:
                skipped.append(str(p.relative_to(root))); continue
            files.append(p)
    if cfg.get('font_widths') and (root / cfg['font_widths']).is_file():
        files.append(root / cfg['font_widths'])
    info['adapter_skipped'] = skipped
    for d in ('clean_rom', 'build_rom', 'patch'):
        for x in info[d]:
            x['path'] = str(Path(x['path']).relative_to(root))
    with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
        seen = set()
        for p in files:
            arc = str(p.relative_to(root))
            if arc in seen:
                continue
            seen.add(arc); z.write(p, arc)
        z.writestr('handoff_info.json', json.dumps(info, ensure_ascii=False, indent=1))
    with zipfile.ZipFile(zp) as z:
        bad = z.testzip()
    if bad:
        raise Fail(f'zip hỏng ở {bad}')
    size = zp.stat().st_size
    print(f'handoff: {zp.relative_to(root)} ({size/1048576:.1f} MiB, {len(seen)+1} file) | '
          f"{st['done']+st['keep']}/{st['total']} ({st['pct']}%), flag {st['flag']}, todo {st['todo']} | " + summarize(iss, 0).split('\n')[0])
    if size > ZIP_LIMIT:
        print('CẢNH BÁO: zip > 30 MiB, bỏ bớt file lớn trong adapter/')
    if info.get('warning'):
        print('CẢNH BÁO:', info['warning'])
    try:   # v2.3.0: a handoff is a milestone – older zips, drafts and tmp/ are not needed any more
        print('dọn: ' + clean_summary(clean_workspace(root, cfg, keep_current=zp)))
    except Exception as e:  # noqa: BLE001
        print(f'CẢNH BÁO: dọn workspace lỗi: {e}')
    web_after_handoff(root, cfg, st)

# --------------------------------------------------------------------------- web progress (PROGRESS.md)
# gametranslate.us reads PROGRESS.md from the game's private GitHub repository every hour and draws the
# 12-room studio on the game's page. Only that one file ever goes to GitHub.
WEB_STAGES = ['Reverse engineering', 'Script extraction', 'English font', 'Batch translation', 'Full draft',
              'QA pass 1', 'QA pass 2', 'QA pass 3', 'QA pass 4', 'Final 4-step audit', 'Human QA',
              'Packaging for release']
NOTE_BAD = re.compile(r'[぀-ヿ㐀-鿿＀-￯]|[ăâđêôơưĂÂĐÊÔƠƯ]|[àáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ]', re.I)
NOTE_TECH = re.compile(r'\.(tsv|py|json|bin|cue|iso|sfc|smc|gba|nds|ips|bps|xdelta|ppf)\b|[\\/]|0x[0-9a-f]{3,}|\b(rom|offset|pointer|adapter|crc|sha-?1)\b', re.I)

def progress_md(cfg: dict, done: int, lines: int, total: int, note: str) -> str:
    game = cfg.get('game') or cfg.get('project_id') or 'Game'
    out = [f'# {game} – translation progress', '',
           '<!-- Read by gametranslate.us every hour. Written by `python tools/lean.py progress`; do not edit by hand. -->', '']
    for i, name in enumerate(WEB_STAGES, 1):
        tail = f' — {lines} / {total} lines' if i == 4 else ''
        out.append(f"- [{'x' if i <= done else ' '}] {i}. {name}{tail}")
    out += ['', f'Note: {note}'.rstrip(), f"Updated: {datetime.date.today().isoformat()}", '']
    return '\n'.join(out)

AUDIT_TAGS = {'audit1': 1, 'audit2': 2, 'audit3': 3, 'audit4': 4, 'audit4step': 5}
PUSH_RETRY_S = 300   # after a failed push, the next commands try again at most every 5 minutes

def repo_configured(cfg: dict) -> bool:
    return bool(cfg.get('progress_repo_url') or cfg.get('progress_repo'))

def web_of(pr: dict) -> dict:
    return pr['web'] if isinstance(pr.get('web'), dict) else {}

def web_done(root: Path) -> int:
    try:
        return int(web_of(load_progress(root)).get('done', 0) or 0)
    except Exception:  # noqa: BLE001
        return 0

def line_counts(root: Path) -> tuple[int, int]:
    if not (root / 'data' / 'master.tsv').exists():
        return 0, 0
    master = [r for r in load_master(root) if not is_graphic(r)]
    return sum(1 for r in master if r['status'] in ('done', 'keep')), len(master)

def auto_note(root: Path, stage: int) -> str:
    """A line for players when a stage is ticked without --note: what was done, with real numbers."""
    lines, total = line_counts(root)
    au = load_progress(root).get('audits', {}) or {}
    if stage <= 0:
        return ''
    if stage == 1:
        return "Work has begun: the game's text system is decoded, so every line of the script can now be read."
    if stage == 2:
        return f"The whole script is extracted: {total:,} lines of text, from story scenes to menus, are ready for translation." if total else \
               'The whole script is extracted and ready for translation.'
    if stage == 3:
        return "The English font is in, sized to fit the game's own text boxes. Translation starts now."
    if stage == 4:
        return f'All {total:,} lines now have an English draft. Next: a read-through for character voice, then the first English build.'
    if stage == 5:
        return 'The first full English build is done: story, menus and items now show in English. Four review passes come next.'
    if 6 <= stage <= 9:
        n = stage - 5; k = int(au.get(f'audit{n}', 0) or 0)
        return (f'Review pass {n} of 4 is done: {k:,} line{"s were" if k != 1 else " was"} polished for meaning, names and character voice.' if k else
                f'Review pass {n} of 4 is done: every line was checked again and none needed changes.')
    if stage == 10:
        k = int(au.get('audit4step', 0) or 0)
        return (f'The final 4-step check is done ({k:,} more fix{"es" if k != 1 else ""}). The patch now goes to human playtesters.' if k else
                'The final 4-step check is done. The patch now goes to human playtesters.')
    if stage == 11:
        return 'Playtesting is finished; the patch is being packaged for release.'
    return 'The English patch is packaged and ready to release.'

def check_note(note: str) -> str:
    note = ' '.join(note.split())
    if len(note) > 200:
        raise Fail('progress --note: tối đa 200 ký tự')
    if NOTE_BAD.search(note):
        raise Fail('progress --note: viết bằng tiếng Anh (không chữ Nhật/Việt) – dòng này hiện công khai trên web')
    if NOTE_TECH.search(note):
        raise Fail('progress --note: không ghi tên file, đường dẫn, offset, ROM/adapter/CRC – viết như nói với người chơi')
    return note

def write_web(root: Path, cfg: dict, done: int, note: str) -> Path:
    pr = load_progress(root)
    web = web_of(pr)
    lines, total = line_counts(root)
    web.update({'done': done, 'note': note, 'lines': lines, 'total': total, 'updated': datetime.datetime.now().isoformat(timespec='seconds')})
    pr['web'] = web
    save_progress(root, pr)
    md = root / 'PROGRESS.md'
    md.write_text(progress_md(cfg, done, lines, total, note), encoding='utf-8', newline='\n')
    return md

def web_tick(root: Path, cfg: dict, stage: int, note: str = '') -> None:
    """Tick stages up to `stage` (never down), with a note for players, then push."""
    web = web_of(load_progress(root))
    old = int(web.get('done', 0) or 0)
    if stage <= old:
        return
    note = note or auto_note(root, stage)
    write_web(root, cfg, stage, note)
    print(f'PROGRESS.md: mốc {stage}/12 ({WEB_STAGES[stage - 1]}) đã đánh dấu; note: {note}')
    try_push(root, cfg, force=True)

def md_hash(root: Path) -> str:
    md = root / 'PROGRESS.md'
    return hashlib.sha1(md.read_bytes()).hexdigest() if md.is_file() else ''

def push_state_line(root: Path) -> str:
    cfg = load_cfg(root)
    if not repo_configured(cfg):
        return ('CHƯA CÓ progress_repo_url trong data/project.json – web không thấy tiến độ. '
                'Chủ dự án đã đưa link repo GitHub của game thì ghi ngay vào progress_repo_url.')
    web = web_of(load_progress(root))
    h = md_hash(root)
    if not h:
        return 'chưa có PROGRESS.md (chạy `progress --done N --note ...` khi mốc đầu xong)'
    if web.get('pushed') == h:
        return f"PROGRESS.md đã lên GitHub ({web.get('pushed_at', '')})"
    err = web.get('push_error') or 'chưa đẩy'
    return f'PROGRESS.md CHƯA LÊN GITHUB ({err}). lean.py tự đẩy lại ở các lệnh sau; báo cáo cuối phải ghi dòng này.'

def try_push(root: Path, cfg: dict, force: bool = False, dest: str = '') -> bool:
    """Push PROGRESS.md when it differs from what was pushed last. Never raises: a failed push is recorded and retried
    by later commands, so the work goes on and the web catches up as soon as GitHub can be reached."""
    if not (dest or repo_configured(cfg)):
        return False
    h = md_hash(root)
    if not h:
        return False
    pr = load_progress(root); web = web_of(pr)
    if web.get('pushed') == h and not dest:
        return True
    now = datetime.datetime.now()
    if not force and web.get('push_fail_at'):
        try:
            if (now - datetime.datetime.fromisoformat(web['push_fail_at'])).total_seconds() < PUSH_RETRY_S:
                return False
        except Exception:  # noqa: BLE001
            pass
    try:
        target = dest or cfg.get('progress_repo', '') or ''
        if not target:
            name = re.sub(r'\.git$', '', str(cfg.get('progress_repo_url', '')).rstrip('/').split('/')[-1]) or 'progress'
            target = f'../{name}-progress'
        tp = Path(target)
        if not tp.is_absolute():
            tp = ((Path.cwd() if dest else root) / tp).resolve()
        if not tp.exists():
            if not cfg.get('progress_repo_url'):
                raise Fail(f'{tp} chưa có và project.json không có progress_repo_url để clone')
            import subprocess
            r = subprocess.run(['git', 'clone', '-q', cfg['progress_repo_url'], str(tp)], capture_output=True, text=True)
            if r.returncode:
                raise Fail('git clone ' + cfg['progress_repo_url'] + ': ' + (r.stderr.strip() or 'lỗi')[:200])
        push_progress(root, root / 'PROGRESS.md', tp, int(web.get('done', 0) or 0))
    except Fail as e:
        pr = load_progress(root); web = web_of(pr)
        web.update({'push_error': str(e)[:300], 'push_fail_at': now.isoformat(timespec='seconds')})
        pr['web'] = web; save_progress(root, pr)
        print(f'CẢNH BÁO: PROGRESS.md chưa lên GitHub: {e}. Không cần làm gì thêm: lean.py tự đẩy lại ở các lệnh sau; '
              'cứ làm tiếp bước kế. Báo cáo cuối ghi dòng "GitHub:" của `status`.')
        return False
    pr = load_progress(root); web = web_of(pr)
    web.update({'pushed': h, 'pushed_at': now.isoformat(timespec='seconds')})
    web.pop('push_error', None); web.pop('push_fail_at', None)
    pr['web'] = web; save_progress(root, pr)
    return True

def web_after_merge(root: Path, cfg: dict, stat: dict) -> None:
    """Phase B: every 10 merged batches, and when the last batch is in, the web gets the line count and a note."""
    if not repo_configured(cfg):
        return
    pr = load_progress(root); web = web_of(pr)
    if int(web.get('done', 0) or 0) != 3:
        return
    merged = len(pr.get('merged', []))
    if merged - int(web.get('merged_at_push', 0) or 0) < 10 and stat['todo']:
        return
    lines, total = line_counts(root)
    pct = int(100 * lines / total) if total else 0
    note = f'{lines:,} of {total:,} lines are translated so far ({pct}%).' if stat['todo'] else \
           f'Every one of the {total:,} lines is translated; the last uncertain lines get a second look now.'
    write_web(root, cfg, 3, note)
    pr = load_progress(root); web = web_of(pr); web['merged_at_push'] = merged; pr['web'] = web; save_progress(root, pr)
    print(f'PROGRESS.md: {lines}/{total} dòng; note: {note}')
    try_push(root, cfg, force=True)

def web_after_handoff(root: Path, cfg: dict, st: dict) -> None:
    """Phase E → stage 5; after each audit pass (apply --tag auditN, rebuilt) → 5 + passes done; Human QA → bug note."""
    if not repo_configured(cfg):
        return
    pr = load_progress(root); web = web_of(pr); done = int(web.get('done', 0) or 0)
    if st.get('todo'):
        return
    if done == 3:   # Phase C was skipped or run before the last batch: stage 4 is done anyway
        web_tick(root, cfg, 4); done = 4
    if 4 <= done < 10:
        au = pr.get('audits', {}) or {}
        passes = 0
        for tag, n in sorted(AUDIT_TAGS.items(), key=lambda x: x[1]):
            if tag in au:
                passes = n
            else:
                break
        target = min(10, 5 + passes)
        if target > done:
            web_tick(root, cfg, target)
        return
    if done >= 10:
        bugs = root / 'bugs.tsv'
        fixed = 0
        if bugs.is_file():
            fixed = sum(1 for r in read_tsv(bugs) if str(r.get('status', '')).strip().lower() in ('fixed', 'done', 'closed'))
        was = int(web.get('bugs_fixed', 0) or 0)
        if fixed > was:
            n = fixed - was
            note = (f'{n} issue{"s" if n != 1 else ""} reported by playtesters {"are" if n != 1 else "is"} fixed; '
                    'a new test build is ready for another round.')
            write_web(root, cfg, done, note)
            pr = load_progress(root); web = web_of(pr); web['bugs_fixed'] = fixed; pr['web'] = web; save_progress(root, pr)
            print(f'PROGRESS.md: note: {note}')
            try_push(root, cfg, force=True)

def cmd_progress(a):
    """Write PROGRESS.md (stages done, lines translated, public note) and push ONLY that file to GitHub."""
    root = root_of(a); cfg = load_cfg(root)
    web = web_of(load_progress(root))
    old = int(web.get('done', 0) or 0)
    done = old
    if a.done is not None:
        if not 0 <= a.done <= 12:
            raise Fail('progress --done: 0–12')
        done = a.done
    if repo_configured(cfg) and done > old + 1 and old >= 3 and not a.catch_up:
        raise Fail(f'progress --done {done}: từ mốc {old} chỉ được đánh dấu mốc kế tiếp ({old + 1}). Mỗi mốc đánh dấu đúng lúc nó xong, '
                   'để web ghi từng bước vào translation log. (Project cũ đang chạy dở mới lên v2.2.6: thêm --catch-up một lần.)')
    note = web.get('note', '')
    if a.note is not None:
        note = check_note(a.note)
    if done > old and (a.note is None or not note or note == web.get('note', '')):
        note = auto_note(root, done)
        print(f'note tự viết cho người chơi (muốn hay hơn thì chạy lại với --note): {note}')
    md = write_web(root, cfg, done, note)
    lines, total = line_counts(root)
    cur = 'all 12 done' if done >= 12 else f'stage {done + 1} of 12: {WEB_STAGES[done]}'
    print(f'PROGRESS.md: {done}/12 stages done → now {cur}; lines {lines}/{total}' + (f'; note: {note}' if note else ''))
    if a.no_push:
        return 0
    dest = a.push if a.push else ''
    if dest:
        dp = Path(dest)
        rr = root.resolve(); dpr = (dp if dp.is_absolute() else Path.cwd() / dp).resolve()
        if dpr == rr or dpr in rr.parents:
            raise Fail('progress --push: thư mục push phải là clone RIÊNG của repo tiến độ (chỉ chứa PROGRESS.md), không được là thư mục project hay thư mục cha của nó')
        if not (dpr / '.git').exists():
            raise Fail(f'progress --push: {dpr} không phải bản clone git (cần: git clone https://github.com/<owner>/<repo>.git ra một thư mục RIÊNG)')
    if dest or repo_configured(cfg):
        if try_push(root, cfg, force=True, dest=dest):
            print('GitHub: ' + push_state_line(root) if not dest else f'push: PROGRESS.md → {Path(dest).name}')
    elif a.push is not None:
        raise Fail('progress --push: ghi đường dẫn clone, hoặc đặt "progress_repo_url" trong data/project.json')
    else:
        print('GitHub: ' + push_state_line(root))
    return 0

def push_progress(root: Path, md: Path, repo: Path, done: int):
    """Copy PROGRESS.md into a separate clone of the game's progress repository and push that one file only."""
    import subprocess
    repo = (repo if repo.is_absolute() else Path.cwd() / repo).resolve()
    if not (repo / '.git').exists():
        raise Fail(f'progress --push: {repo} không phải bản clone git (cần: git clone https://github.com/<owner>/<repo>.git ra một thư mục RIÊNG)')
    rr = root.resolve()
    if repo == rr or repo in rr.parents:
        raise Fail('progress --push: thư mục push phải là clone RIÊNG của repo tiến độ (chỉ chứa PROGRESS.md), không được là thư mục project hay thư mục cha của nó')
    shutil.copyfile(md, repo / 'PROGRESS.md')
    g = lambda *x: subprocess.run(['git', '-C', str(repo), *x], capture_output=True, text=True)
    g('reset', '-q')  # nothing else staged by accident
    r = g('add', '--', 'PROGRESS.md')
    if r.returncode:
        raise Fail('git add: ' + r.stderr.strip())
    staged = [x for x in g('diff', '--cached', '--name-only').stdout.split('\n') if x.strip()]
    if staged != ['PROGRESS.md'] and staged:
        g('reset', '-q')
        raise Fail('progress --push: có file khác ngoài PROGRESS.md đang được stage – đã huỷ, không push gì')
    if not staged:
        # nothing new in the clone: maybe an earlier commit was never pushed (network) – push it now
        r = g('push', '-q')
        if r.returncode:
            raise Fail('git push: ' + r.stderr.strip()[:200])
        return
    r = g('commit', '-q', '-m', f'Progress: {done}/12 stages done', '--', 'PROGRESS.md')
    if r.returncode:
        raise Fail('git commit: ' + (r.stderr or r.stdout).strip())
    r = g('push', '-q')
    if r.returncode:
        raise Fail('git push: ' + r.stderr.strip()[:200] + ' (commit đã tạo trong clone; lean.py đẩy lại ở lệnh sau)')
    print(f'push: chỉ PROGRESS.md → {repo.name}')

# --------------------------------------------------------------------------- v2.3.0: disk budget, one draft
# A 1 MB game once grew a workspace of over 100 GB: a new ROM copy for every try, frame-by-frame screenshots, videos,
# trace logs, a handoff zip per audit pass. Rule (AGENTS.md 0D): one build, overwritten in place; tmp/ for anything
# temporary; every command measures the workspace and stops the run while it is over `disk_budget_mb`.
DISC_EXT = {'.sfc', '.smc', '.swc', '.fig', '.gba', '.gb', '.gbc', '.nes', '.fds', '.nds', '.pce', '.iso', '.cue', '.md', '.gen',
            '.smd', '.32x', '.sms', '.gg', '.z64', '.n64', '.v64', '.chd', '.ws', '.wsc', '.ngp', '.ngc', '.gdi', '.cdi', '.ccd',
            '.mdf', '.mds', '.ecm', '.pbp', '.cso', '.sub', '.vb', '.lnx', '.pkg', '.wbfs', '.rvz', '.gcm', '.nsp', '.xci',
            '.3ds', '.cia', '.vpk', '.zso'}
BIG_BLOB_EXT = {'.bin', '.img', '.raw'}             # also font/data blobs: a draft only when huge (a disc track)
STATE_EXT = {'.state', '.mss', '.mst', '.ss0', '.ss1', '.ss2', '.ss3', '.ss4', '.ss5', '.ss6', '.ss7', '.ss8', '.ss9',
             '.st0', '.st1', '.st2', '.st3', '.st4', '.st5', '.st6', '.st7', '.st8', '.st9', '.sstate', '.bst', '.ml1', '.ml2',
             '.ml3', '.ml4', '.ml5', '.frz', '.000', '.001', '.002', '.003'}
VIDEO_EXT = {'.mp4', '.avi', '.mkv', '.webm', '.mov', '.flv', '.wmv', '.m4v', '.apng'}
LOG_EXT = {'.log', '.trace', '.tr', '.txt', '.csv', '.tsv', '.dmp', '.core', '.json'}
MB = 1024 * 1024
BIG_BLOB = 8 * MB        # .bin/.img above this outside the allowed places = a disc-track copy
BIG_LOG = 50 * MB        # a trace / dump this big is never kept
ADAPTER_MIN = 256 * 1024
KEEP_ZIPS = 2
KEEP_TEST = 6
SHOT_AGE = 6 * 3600      # unreferenced screenshots older than this may go when cleaning
TMP_AGE = 0
SKIP_DIRS = {'.git', '__pycache__', '.pytest_cache', 'node_modules'}
DISK_FREE_CMDS = {'disk', 'clean', 'status', 'init', 'checkpoint', 'progress'}
DISC_GAME = 256 * MB     # v2.3.0: a clean game this big is a disc game (PS1/PS2/PS3/Saturn/DC…): bigger fixed allowance
CACHE_DIR = 'cache'      # v2.3.0: ONE extracted copy of the disc filesystem, rebuilt from rom/ when missing; not a draft
KIT_DIRS = {'tools', 'docs', 'templates', 'tests', 'fonts', 'data', 'rom'}

def fmt_size(n: float) -> str:
    for u in ('B', 'KB', 'MB', 'GB', 'TB'):
        if n < 1024 or u == 'TB':
            return f'{n:.0f} {u}' if u in ('B', 'KB') else f'{n:.1f} {u}'
        n /= 1024
    return f'{n:.1f} TB'

def _walk(root: Path):
    for dp, dns, fns in os.walk(root, followlinks=False):
        dns[:] = [d for d in dns if d not in SKIP_DIRS and not os.path.islink(os.path.join(dp, d))]
        for f in fns:
            fp = os.path.join(dp, f)
            try:
                st = os.lstat(fp)
            except OSError:
                continue
            if not os.path.isfile(fp) or os.path.islink(fp):
                continue
            yield Path(fp), st.st_size, st.st_mtime

def _cfg_paths(root: Path, cfg: dict) -> list[Path]:
    out = []
    for k in ('clean_rom', 'build_rom', 'patch', 'font_widths'):
        v = cfg.get(k) or ''
        if v:
            out.append((root / v).resolve())
    return out

def _under(p: Path, base: Path) -> bool:
    try:
        p.resolve().relative_to(base)
        return True
    except ValueError:
        return False

def latest_build_set(root: Path, cfg: dict) -> set[Path]:
    """Files of the newest build in the build_rom folder (one build can write several disc tracks at once)."""
    keep = set()
    for spec in (cfg.get('build_rom') or '', cfg.get('patch') or ''):
        d = root / spec
        if d.is_file():
            keep.add(d.resolve()); continue
        if not d.is_dir():
            continue
        fs = [x for x in d.iterdir() if x.is_file()]
        if not fs:
            continue
        newest = max(x.stat().st_mtime for x in fs)
        keep |= {x.resolve() for x in fs if newest - x.stat().st_mtime <= 600}
    return keep

def draft_reason(rel: Path, size: int, ext: str) -> str:
    """Why a file outside the allowed places is a draft, or '' when it is not one."""
    top = rel.parts[0] if len(rel.parts) > 1 else ''
    if top == 'adapter' and size < ADAPTER_MIN:
        return ''                                  # small test fixtures inside the adapter stay
    if ext in DISC_EXT:
        return 'bản sao ROM/disc'
    if ext in BIG_BLOB_EXT and size >= BIG_BLOB:
        return 'bản sao track disc'
    if ext in STATE_EXT:
        return 'savestate ngoài playtest/states/'
    if ext in VIDEO_EXT or (ext == '.gif' and size >= 5 * MB):
        return 'video'
    if ext in LOG_EXT and size >= BIG_LOG and top not in ('data', 'audit'):
        return 'log/trace/dump quá lớn'
    return ''

def disk_budget(root: Path, cfg: dict, clean_size: int) -> int:
    b = int(cfg.get('disk_budget_mb') or 0)
    if b > 0:
        return b * MB
    # clean + one build + one extracted cache = 3 x the clean game; + 1 GB (cartridge) or 2 GB (disc: savestates, xdelta)
    base = 2048 * MB if clean_size >= DISC_GAME else 1024 * MB
    return base + 3 * clean_size

def disk_usage(root: Path, cfg: dict | None = None) -> dict:
    cfg = cfg or load_cfg(root)
    root = root.resolve()
    keep_build = latest_build_set(root, cfg)
    cfg_files = {p for p in _cfg_paths(root, cfg) if p.is_file()}
    rom_dir = (root / (cfg.get('clean_rom') or 'rom/')).resolve()
    if rom_dir.is_file() and rom_dir.parent != root:
        rom_dir = rom_dir.parent                   # clean_rom names one file: its folder holds the clean disc/tracks
    tops = collections.Counter(); counts = collections.Counter()
    total = 0; clean_size = 0
    drafts, big, zips, tests, tmp, shots, cache = [], [], [], [], [], [], []
    for p, size, mt in _walk(root):
        rel = p.relative_to(root)
        top = rel.parts[0] + '/' if len(rel.parts) > 1 else '(gốc)'
        tops[top] += size; counts[top] += 1; total += size
        big.append((size, str(rel)))
        ext = p.suffix.lower()
        rp = p.resolve()
        if _under(rp, rom_dir):
            clean_size += size                       # every file of the clean game counts (a PS3 folder is .sdat, EBOOT.BIN…)
            continue
        parts = rel.parts
        if len(parts) == 1 or parts[0] in KIT_DIRS:
            continue                                # the kit, data/, rom/ and loose files in the root are never drafts
        if parts[0] == 'handoff' and ext == '.zip':
            zips.append((mt, p, size)); continue
        if parts[0] == 'tmp':
            tmp.append((mt, p, size)); continue
        if parts[:2] == ('build', 'out') or rp in keep_build or rp in cfg_files:
            continue
        if parts[:2] == ('build', 'test'):
            tests.append((mt, p, size)); continue
        if parts[:2] == ('playtest', 'states') or parts[0] == CACHE_DIR:
            if parts[0] == CACHE_DIR:
                cache.append((mt, p, size))
            continue
        if parts[:2] == ('playtest', 'shots'):
            shots.append((mt, p, size))
            if ext in VIDEO_EXT or (ext in LOG_EXT and size >= BIG_LOG):
                drafts.append((p, size, 'video' if ext in VIDEO_EXT else 'log/trace/dump quá lớn'))
            continue
        why = draft_reason(rel, size, ext)
        if why:
            drafts.append((p, size, why))
    budget = disk_budget(root, cfg, clean_size)
    big.sort(reverse=True)
    return {'total': total, 'budget': budget, 'over': total > budget, 'tops': tops, 'counts': counts,
            'drafts': drafts, 'big': big[:12], 'zips': sorted(zips, reverse=True), 'tests': sorted(tests, reverse=True),
            'tmp': tmp, 'shots': shots, 'cache': cache, 'clean_size': clean_size, 'root': root}

def disk_line(du: dict) -> str:
    d = sum(s for _, s, _ in du['drafts'])
    state = 'VƯỢT – chạy `python tools/lean.py clean`' if du['over'] else 'OK'
    extra = f"; bản nháp xoá được: {len(du['drafts'])} file ({fmt_size(d)})" if du['drafts'] else ''
    old = len(du['zips']) - KEEP_ZIPS
    if old > 0:
        extra += f'; zip bàn giao cũ: {old}'
    return f"{fmt_size(du['total'])} / ngân sách {fmt_size(du['budget'])} ({state}){extra}"

def disk_report(du: dict) -> str:
    out = ['DUNG LƯỢNG: ' + disk_line(du)]
    tops = sorted(du['tops'].items(), key=lambda kv: -kv[1])
    if du['cache']:
        out.append(f"  cache/ (bản giải nén DUY NHẤT của đĩa, giữ lại): {fmt_size(sum(s for _, _, s in du['cache']))}")
    out.append('  theo thư mục: ' + ' · '.join(f"{k} {fmt_size(v)} ({du['counts'][k]} file)" for k, v in tops[:10]))
    if du['drafts']:
        by = collections.Counter(); sz = collections.Counter()
        for _, s, why in du['drafts']:
            by[why] += 1; sz[why] += s
        out.append('  bản nháp: ' + ' · '.join(f'{w} {by[w]} file {fmt_size(sz[w])}' for w in by))
        for p, s, why in sorted(du['drafts'], key=lambda x: -x[1])[:8]:
            out.append(f"    {fmt_size(s):>9}  {p.relative_to(du['root'])}  ({why})")
    out.append('  file lớn nhất:')
    for s, r in du['big'][:8]:
        out.append(f'    {fmt_size(s):>9}  {r}')
    return '\n'.join(out)

def clean_workspace(root: Path, cfg: dict | None = None, dry: bool = False, keep_current: Path | None = None,
                    cache: bool = False) -> dict:
    """Delete only what is a draft by the rules above. Never rom/, data/, the kit, adapter code, build/out/, states."""
    cfg = cfg or load_cfg(root)
    du = disk_usage(root, cfg)
    gone = collections.Counter(); freed = collections.Counter()
    def rm(p: Path, size: int, why: str):
        if not dry:
            try:
                p.unlink()
            except OSError:
                return
        gone[why] += 1; freed[why] += size
    for p, size, why in du['drafts']:
        rm(p, size, 'bản nháp')
    keep = {keep_current.resolve()} if keep_current else set()
    zips = [z for z in du['zips'] if z[1].resolve() not in keep]
    for _, p, size in zips[max(0, KEEP_ZIPS - len(keep)):]:
        rm(p, size, 'zip bàn giao cũ')
    for _, p, size in du['tests'][KEEP_TEST:]:
        rm(p, size, 'ROM test cũ')
    for _, p, size in du['tmp']:
        rm(p, size, 'tmp/')
    if cache:   # only on request: the build rebuilds cache/ from rom/
        for _, p, size in du['cache']:
            rm(p, size, 'cache/')
    refs = set()
    pt = root / 'audit' / 'agent_playtest.tsv'
    if pt.is_file():
        for r in read_tsv(pt, PLAYTEST_COLS):
            for x in (r.get('screenshot') or '').split(';'):
                if x.strip():
                    refs.add((root / x.strip()).resolve())
    now = datetime.datetime.now().timestamp()
    if du['over'] or sum(s for _, _, s in du['shots']) > 300 * MB:
        for mt, p, size in du['shots']:
            if p.resolve() not in refs and now - mt > SHOT_AGE and p.exists():
                rm(p, size, 'ảnh chụp cũ không dùng')
    if not dry:   # empty folders left behind by drafts
        dirs = {p.parent for p, _, _ in du['drafts']} | {root / 'tmp'}
        if cache:
            dirs |= {p.parent for _, p, _ in du['cache']}
        for d in sorted(dirs, key=lambda x: -len(x.parts)):
            try:
                if d.resolve() != root.resolve() and d.is_dir() and not any(d.iterdir()) and d.name not in ('tmp',):
                    d.rmdir()
            except OSError:
                pass
    return {'gone': gone, 'freed': freed, 'dry': dry}

def clean_summary(res: dict) -> str:
    if not res['gone']:
        return 'không có gì để xoá'
    verb = 'sẽ xoá' if res['dry'] else 'đã xoá'
    return f"{verb} " + ', '.join(f"{k} {res['gone'][k]} file ({fmt_size(res['freed'][k])})" for k in res['gone']) + \
           f" – tổng {fmt_size(sum(res['freed'].values()))}"

def disk_gate(root: Path) -> None:
    cfg = load_cfg(root)
    du = disk_usage(root, cfg)
    if not du['over']:
        return
    res = clean_workspace(root, cfg)
    print('DUNG LƯỢNG vượt ngân sách → tự dọn: ' + clean_summary(res))
    du = disk_usage(root, cfg)
    if du['over']:
        raise Fail('workspace vượt ngân sách dung lượng sau khi đã tự dọn (AGENTS.md mục 0D: một bản nháp).\n' + disk_report(du) +
                   '\n→ TIẾP NGAY: xoá các bản sao/ảnh/log/emulator thừa ở trên (giữ rom/, data/, adapter code, build/out/), '
                   'chuyển emulator/công cụ ra ../_gt_tools/, rồi chạy lại lệnh vừa rồi. Không tăng disk_budget_mb để lách.')

def cmd_disk(a):
    root = root_of(a)
    du = disk_usage(root)
    print(disk_report(du))
    return 1 if du['over'] else 0

def cmd_clean(a):
    root = root_of(a)
    res = clean_workspace(root, dry=a.dry_run, cache=a.cache)
    print('clean: ' + clean_summary(res))
    du = disk_usage(root)
    print('DUNG LƯỢNG: ' + disk_line(du))
    if du['over'] and not a.dry_run:
        print(disk_report(du))
        return 1
    return 0

# v2.2.3: after every command, while the project is not at Human QA, say what comes next – a turn that ends with a text
# message (no command) is a stop, and Codex tends to write a "handoff" summary after long runs instead of continuing.
NEXT_HINT = {
    'next': 'dịch hết mẻ vừa in, ghi .out.tsv, rồi `check <mẻ>` → `merge <mẻ>`',
    'wrap': '`check <mẻ>` → `merge <mẻ>`',
    'merge': '`python tools/lean.py next` (mẻ kế tiếp; HẾT thì sang phase kế trong AGENTS.md)',
    'apply': '`check --all` → build lại → `readback` → `graphics-check` → `handoff` (handoff tự đánh dấu mốc web và đẩy lên GitHub)',
    'readback': '`graphics-check` (và `texture-check` nếu có texture) → tự chơi thử (docs/AGENT_PLAYTEST.md) → `playtest` → `handoff`',
    'graphics-check': 'sửa BLOCK nếu có, rồi tự chơi thử + `playtest` (Phase D2), rồi `handoff`',
    'textfit': 'xem audit/textfit.tsv; apply audit/textfit_fix.tsv --tag textfit sau khi đọc; BLOCK còn lại thì viết gọn câu',
    'playtest': 'còn todo/FAIL thì chơi thử tiếp, sửa, build lại; hết thì `handoff`',
    'texture-check': 'sửa BLOCK nếu có, rồi `handoff`',
    'handoff': 'vào ngay phase/lượt audit kế tiếp (mốc web đã tự đánh dấu và đẩy lên GitHub; zip là file trung gian)',
    'progress': 'bước kế tiếp trong bảng phase của AGENTS.md',
    'checkpoint': 'đúng bước kế tiếp vừa ghi trong checkpoint',
    'check': 'sửa BLOCK một lần rồi `merge <mẻ>` (check --all: bước kế trong bảng phase)',
    'scenes': 'đọc giọng, ghi file sửa, `apply ... --tag voice`',
    'quarantine-graphics': '`python tools/lean.py next`',
    'migrate': '`python tools/lean.py next`',
    'init': 'Phase A theo AGENTS.md',
    'clean': 'chạy `python tools/lean.py status` và làm bước nó in ra',
    'disk': '`python tools/lean.py clean` nếu VƯỢT, không thì bước kế theo `status`',
}

def keep_going(root: Path, cmd: str) -> None:
    try:
        pr = load_progress(root)
        web = pr.get('web') if isinstance(pr.get('web'), dict) else {}
        wd = int(web.get('done', 0) or 0)
    except Exception:  # noqa: BLE001
        return
    if wd >= 10 or cmd not in NEXT_HINT:
        return
    print(f'→ TIẾP NGAY: {NEXT_HINT[cmd]}. (mốc {wd}/12 – chạy liên tục tới hết F5, báo cáo duy nhất là báo cáo cuối)')

def main(argv=None):
    ap = argparse.ArgumentParser(description='RPG Translation Standard v2 (Lean) toolbox')
    ap.add_argument('--root')
    sp = ap.add_subparsers(dest='cmd', required=True)
    sp.add_parser('init')
    sp.add_parser('quarantine-graphics')
    sp.add_parser('graphics-check')
    p = sp.add_parser('texture-check'); p.add_argument('orig'); p.add_argument('new')
    p = sp.add_parser('checkpoint'); p.add_argument('text', nargs='?', default='')
    p = sp.add_parser('migrate'); p.add_argument('--catalog', required=True); p.add_argument('--force', action='store_true')
    p = sp.add_parser('next'); p.add_argument('--size', type=int); p.add_argument('--flags', action='store_true')
    p = sp.add_parser('wrap'); p.add_argument('batch')
    p = sp.add_parser('check'); p.add_argument('batch', nargs='?'); p.add_argument('--all', action='store_true')
    p = sp.add_parser('merge'); p.add_argument('batch')
    p = sp.add_parser('apply'); p.add_argument('file'); p.add_argument('--force', action='store_true'); p.add_argument('--tag', default='fix')
    p = sp.add_parser('scenes'); p.add_argument('--kind'); p.add_argument('--out')
    p = sp.add_parser('readback'); p.add_argument('file')
    sp.add_parser('status')
    sp.add_parser('handoff')
    sp.add_parser('playtest')
    x = sp.add_parser('textfit'); x.add_argument('--kind', default=''); x.add_argument('--id', default='')
    p = sp.add_parser('progress'); p.add_argument('--done', type=int); p.add_argument('--note'); p.add_argument('--push', nargs='?', const='')
    p.add_argument('--no-push', action='store_true'); p.add_argument('--catch-up', action='store_true')
    sp.add_parser('disk')
    p = sp.add_parser('clean'); p.add_argument('--dry-run', action='store_true'); p.add_argument('--cache', action='store_true')
    a = ap.parse_args(argv)
    if a.cmd == 'check' and not a.all and not a.batch:
        ap.error('check cần tên mẻ hoặc --all')
    fn = globals()['cmd_' + a.cmd.replace('-', '_')]
    try:
        tidy_project(root_of(a))
    except Exception:  # noqa: BLE001
        pass
    try:
        if a.cmd not in DISK_FREE_CMDS:
            disk_gate(root_of(a))   # v2.3.0: no command runs while the workspace is over its disk budget
        rc = fn(a) or 0
        if a.cmd in CHECKPOINT_CMDS:   # silent checkpoint: a lost connection never loses the place
            try:
                save_checkpoint(root_of(a), a.cmd, [x for x in (argv if argv is not None else sys.argv[1:]) if x != a.cmd],
                                getattr(a, 'text', '') if a.cmd == 'checkpoint' else '')
            except Exception:  # noqa: BLE001
                pass
        if a.cmd not in ('progress', 'init'):
            try:   # v2.2.6: a PROGRESS.md that did not reach GitHub is pushed again by the next command
                try_push(root_of(a), load_cfg(root_of(a)))
            except Exception:  # noqa: BLE001
                pass
        try:
            keep_going(root_of(a), a.cmd)
        except Exception:  # noqa: BLE001
            pass
        return rc
    except Fail as e:
        print('LỖI:', e, file=sys.stderr)
        return 2

if __name__ == '__main__':
    sys.exit(main())
