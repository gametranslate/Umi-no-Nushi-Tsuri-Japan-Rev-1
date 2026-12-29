import sys; sys.path[:0]=['tmp']; from g import *; from PIL import ImageDraw
import struct
r=open(glob.glob('rom/*.sfc')[0],'rb').read()
o89=lambda a:0x48000+a-0x8000
ts=lambda a,n:[struct.unpack_from('<H',r,a+2*i)[0] for i in range(n)]
A=ts(0x48a,15);B_=ts(0x4a8,(0x512-0x4a8)//2);C=ts(0x512,(0x556-0x512)//2)
print([hex(x) for x in A],[hex(x) for x in B_],[hex(x) for x in C],sep='\n')
def strip(a,w,st):
    return np.concatenate([np.concatenate(list(t2(r[o89(a)+k*st:o89(a)+k*st+w*16])),axis=1) for k in (0,1)])
pal=np.array([[60,0,90],[30,30,120],[130,130,130],[255,255,255]],np.uint8)
def lay(items,w,st,cols,fn):
    S=Image.new('RGB',(cols*(w*16+40),((len(items)+cols-1)//cols)*36)); d=ImageDraw.Draw(S)
    for i,a in enumerate(items):
        im=Image.fromarray(pal[strip(a,w,st)]).resize((w*16,32),0); S.paste(im,(i%cols*(w*16+40)+28,i//cols*36)); d.text((i%cols*(w*16+40),i//cols*36+10),'%d'%i)
    S.save(fn); print(S.size)
lay(A+C,6,0xc0,6,'tmp/a.png'); lay(B_,4,0x100,8,'tmp/b.png')
