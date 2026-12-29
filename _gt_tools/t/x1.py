import glob,re
r=open(glob.glob('rom/*.sfc')[0],'rb').read()
def cpu(o): return '%02X:%04X'%(0x80|o>>15,(o&0x7fff)|0x8000)
for pat,n in ((rb'\xa9\x86\x00','lda #86'),(rb'\xa9\x87\x00','lda #87'),(rb'\xa9\x86\x85','lda8 #86 sta'),(rb'\xa9\x87\x85','lda8 #87 sta'),(rb'[\xaf\xbf]..\x86','lda.l 86'),(rb'[\xaf\xbf]..\x87','lda.l 87'),(rb'[\xaf\xbf]..\x06','lda.l 06'),(rb'\xa9\x88\x00','lda 88')):
    h=[m.start() for m in re.finditer(pat,r[:0x58000],re.S)]
    print(n,len(h),[cpu(x)+(('='+r[x:x+7].hex()) if 'lda.l' in n else '') for x in h if x<0x20000 or x>0x50000][:150])
