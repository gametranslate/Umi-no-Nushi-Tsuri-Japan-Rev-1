"""Bảng dữ liệu guide lấy từ ROM Nhật (bank 86/87), tên tiếng Anh lấy từ master."""
import csv,sys,json; sys.path.insert(0,'adapter'); import extract as X
d=open('../_gt_tools/jp.sfc','rb').read()
R={r['id']:(r['jp'],r['en'].replace('[n]',' ')) for r in csv.DictReader(open('data/master.tsv',encoding='utf-8'),delimiter='\t',quoting=3)}
w=lambda o:d[o]|d[o+1]<<8
sb=lambda v:v-256 if v>127 else v
K={'BAIT':12,'HOOK':7,'LURE':10,'ROD':8,'FOOD':4,'TOOL':2,'RIG':6,'FOE':None}
def rec(t,i):
    a,st,n=X.TABS[t]; k={'FOE':st-2}.get(t,K[t]); o=X.B6+a-0x8000+i*st-k; return d[o:o+st]
def fish(i):
    a,st,n=X.FISH; o=X.B7+a-0x8000+i*st-0x19; return d[o:o+st]
