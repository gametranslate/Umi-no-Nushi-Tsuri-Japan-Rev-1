import sys,glob,re; sys.path.insert(0,'adapter'); from tbl import *; import extract as X
r=open(glob.glob('rom/*.sfc')[0],'rb').read(); K={c:i+1 for i,c in reversed(list(enumerate(KANA)))}; J={c:i for i,c in enumerate(KANJI)}
def enc(s):
    o=bytearray()
    for t in re.findall(r'\[\w+\]|.',s,re.S):
        if t=='[n]': o.append(0xcc)
        elif len(t)>1: o.append(int(t[1:-1],16))
        elif t in K: o.append(K[t])
        else: v=J[t]; o+=bytes([0xe0|v>>8,v&255])
    return bytes(o)+b'\0'
new=bytearray(r); n=0
for i,p,s in X.rows(r):
    if s is None: continue
    b=(X.B7 if i[0]=='F' else X.B6)+p-0x8000; e=enc(s); new[b:b+len(e)]=e; n+=1
print(n,bytes(new)==r)
