import glob,numpy as np
from PIL import Image
r=open(glob.glob('rom/*.sfc')[0],'rb').read()
def gl(i,base=0x40000):
    o=base+(i&7)*16+(i>>3)*0x100; im=np.zeros((16,16),np.uint8)
    for h in range(2):
        for t in range(2):
            for y in range(8):
                b=r[o+h*0x80+t*8+y]
                for x in range(8): im[h*8+y,t*8+x]=255*(b>>(7-x)&1)
    return im
if __name__=='__main__':
    def sh(lo,n,fn,base=0x40000,cols=16,s=3):
        rows=(n+cols-1)//cols; S=np.zeros((rows*18,cols*20),np.uint8)
        for k in range(n):
            S[k//cols*18+1:k//cols*18+17,k%cols*20+2:k%cols*20+18]=gl(lo+k,base)
        Image.fromarray(S).resize((cols*20*s,rows*18*s),0).save(fn)
    sh(0,256,'tmp/k0.png');sh(256,256,'tmp/k1.png');sh(512,256,'tmp/k2.png');sh(768,256,'tmp/k3.png'); sh(0,208,'tmp/kana.png',0x38000)
