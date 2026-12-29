import glob,sys,numpy as np
from PIL import Image
def t2(d):
    d=np.frombuffer(d,np.uint8).reshape(-1,8,2); b=np.unpackbits(d,axis=2).reshape(-1,8,2,8); return b[:,:,0]+2*b[:,:,1]
def sheet2(d,W=16,s=2):
    t=t2(d); n=len(t); im=np.zeros(((n+W-1)//W*8,W*8),np.uint8)
    for i in range(n): im[i//W*8:i//W*8+8,i%W*8:i%W*8+8]=t[i]
    pal=np.array([[60,0,90],[30,30,120],[130,130,130],[255,255,255]],np.uint8)
    im=Image.fromarray(pal[im]); return im.resize((im.width*s,im.height*s),0)
if __name__=='__main__':
    r=open(glob.glob('rom/*.sfc')[0],'rb').read()
    a=sheet2(r[0x48000:0x4c000],32,3); a.save('tmp/a.png'); print(a.size)
