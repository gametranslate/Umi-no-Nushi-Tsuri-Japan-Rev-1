#!/usr/bin/env python3
"""Regression tests for title/logo assets; run: python tests/test_graphics_protection.py"""
import io, tempfile, shutil, sys, contextlib
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / 'tools'))
import lean

def run(root, *args):
    b=io.StringIO()
    with contextlib.redirect_stdout(b),contextlib.redirect_stderr(b):
        c=lean.main(['--root',str(root),*args])
    return c,b.getvalue()

with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    (root/'templates').mkdir(); shutil.copyfile(BASE/'templates/graphics_manifest.tsv',root/'templates/graphics_manifest.tsv')
    assert run(root,'init')[0]==0
    master=[
        dict(id='LOGO1',scene='TITLE',speaker='',kind='graphic',jp='聖獣魔伝',en='Beasts and Blades',status='done',note='previous error'),
        dict(id='EV1',scene='TITLE',speaker='',kind='menu',jp='つづき',en='',status='todo',note='')]
    lean.save_master(root,master)
    rc,out=run(root,'next'); assert rc==2 and 'quarantine' in out, (rc,out)
    rc,out=run(root,'check','--all'); assert rc==1 and 'GRAPHIC_IN_MASTER' in out, (rc,out)
    # include pending legacy asset, while preserving its text UI
    bp=root/'batches/pending/B0001.tsv'
    lean.write_tsv(bp,[
        dict(id='LOGO1',scene='TITLE',speaker='',kind='graphic',ctx='',dup_of='',jp='聖獣魔伝',en='',note=''),
        dict(id='EV1',scene='TITLE',speaker='',kind='menu',ctx='',dup_of='',jp='つづき',en='',note='')],lean.BATCH_COLS)
    lean.write_tsv(root/'batches/pending/B0001.out.tsv',[
        dict(id='LOGO1',en='Beasts and Blades',note=''),dict(id='EV1',en='Continue',note='')],['id','en','note'])
    rc,out=run(root,'quarantine-graphics'); assert rc==0,(rc,out)
    assert len(lean.load_master(root))==1
    manifest=lean.read_tsv(root/'data/graphics_manifest.tsv',lean.GRAPHIC_COLS)
    assert len(manifest)==1 and manifest[0]['legacy_en']=='Beasts and Blades'
    assert len(lean.read_tsv(bp,lean.BATCH_COLS))==1
    assert len(lean.read_tsv(root/'batches/pending/B0001.out.tsv'))==1
    assert any((root/'data').glob('graphics_quarantine_backup_*/master.tsv'))
    rc,out=run(root,'merge','B0001'); assert rc==0,(rc,out)
    assert lean.load_master(root)[0]['en']=='Continue'
    # no input graphic manifest assets -> check reports UNVERIFIED, handoff blocks
    rc,out=run(root,'graphics-check'); assert rc==1 and 'UNVERIFIED' in out
    rc,out=run(root,'handoff'); assert rc==2 and 'logo/asset' in out
    # exact hash comparison from original and built ROM extracted assets
    (root/'assets').mkdir()
    (root/'assets/clean_logo.bin').write_bytes(bytes([1,2,3,5]))
    (root/'assets/built_logo.bin').write_bytes(bytes([1,2,3,5]))
    manifest[0]['source_asset']='assets/clean_logo.bin'
    manifest[0]['build_asset']='assets/built_logo.bin'
    lean.write_tsv(root/'data/graphics_manifest.tsv',manifest,lean.GRAPHIC_COLS)
    cfg=lean.load_cfg(root); cfg['graphics_inventory_state']='inventoried'
    (root/'data/project.json').write_text(__import__('json').dumps(cfg))
    assert run(root,'graphics-check')[0]==0
    (root/'assets/built_logo.bin').write_bytes(b'Beasts and Blades')
    rc,out=run(root,'graphics-check'); assert rc==1 and 'GRAPHIC_CHANGED' in out
    # new graphic accidentally injected into a text batch must fail
    bp2=root/'batches/pending/B0002.tsv'
    lean.write_tsv(bp2,[dict(id='LOGO2',scene='TITLE',speaker='',kind='graphic',ctx='',dup_of='',jp='Logo',en='',note='')],lean.BATCH_COLS)
    rc,out=run(root,'check','B0002'); assert rc==2 and 'logo/ảnh đồ họa' in out
    print('OK: title graphics protected, migrated with backups, text preserved, asset hashes validated')
