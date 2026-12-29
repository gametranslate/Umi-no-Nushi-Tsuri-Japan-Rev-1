import sys; sys.path[:0]=['tmp']; from g import *; from PIL import ImageDraw
import struct
r=open(glob.glob('rom/*.sfc')[0],'rb').read()
v=np.load('tmp/vram.npy').tobytes(); T=t2(v[0x2000:0x8000])
pal=np.array([[60,0,90],[30,30,120],[130,130,130],[255,255,255]],np.uint8)
o=lambda a:0x10000+a-0x8000
def win(a):
    out=[]
    w,h,x,y=struct.unpack_from('<4H',r,o(a))
    if not(1<=w<=32 and 1<=h<=30): return None
    im=np.zeros((h*8,w*8),np.uint8)
    for i in range(w*h):
        e=struct.unpack_from('<H',r,o(a)+8+2*i)[0]; t=T[e&0x3ff] if (e&0x3ff)<len(T) else T[0]
        if e&0x4000:t=t[:,::-1]
        if e&0x8000:t=t[::-1]
        im[i//w*8:i//w*8+8,i%w*8:i%w*8+8]=t
    return (w,h,x,y,Image.fromarray(pal[im]))
if __name__=='__main__':
    a=0xb8f9; W=[]
    while a<0xd400:
        q=win(a)
        if not q: a+=2; continue
        W.append((a,)+q); print('%04X w%d h%d x%d y%d size %X'%(a,*q[:4],8+2*q[0]*q[1])); a+=8+2*q[0]*q[1]
        if len(W)>40: break
    S=Image.new('RGB',(1040,900)); d=ImageDraw.Draw(S);x=y=0;mh=0
    for a,w,h,_,_,im in W:
        if x+im.width+8>1040: x=0;y+=mh+16;mh=0
        d.text((x,y),'%04X'%a); S.paste(im,(x,y+11)); x+=max(im.width,30)+8; mh=max(mh,im.height)
    S.crop((0,0,1040,y+mh+16)).save('tmp/a.png')
