"""in bảng đọc gọn: id|JP|EN ( / = xuống dòng )"""
import csv,sys
en_only='-e' in sys.argv
for r in csv.DictReader(open('data/master.tsv',encoding='utf-8'),delimiter='\t',quoting=3):
    e=r['en'].replace('[n]','/' if '-l' in sys.argv else ' '); j=r['jp'].replace('[n]','').replace('  ',' ')
    print(r['id']+'|'+('' if en_only else j+'|')+e)
