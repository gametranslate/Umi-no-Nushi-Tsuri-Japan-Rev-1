"""Ảnh con vật + vùng yếu điểm (đọc từ bảng 86:9074), 2 tông: đỏ = mạnh nhất, cam = nửa, vàng = 1/4"""
import sys; sys.path.insert(0,'adapter'); from gdata import *
from PIL import Image,ImageDraw
C={1:(230,30,30),2:(255,140,0),3:(255,230,70)}
def pic(n,s=4):
    im=Image.open('data/guide/foe/%02d.png'%(n+1)).convert('RGB').crop((80,76,176,166)); im=im.resize((im.width*s,im.height*s),0); L=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(L); g=rec('FOE',n)[9:73]
    for i,v in enumerate(g):
        if v in C:
            x=(96+8*(i//8)-80)*s; y=(87+8*(i%8)-76)*s; d.rectangle((x+1,y+1,x+8*s-2,y+8*s-2),fill=C[v]+(95,),outline=C[v]+(255,),width=2)
    return Image.alpha_composite(im.convert('RGBA'),L).convert('RGB')
if __name__=='__main__':
    o=Image.new('RGB',(7*200,5*195))
    for n in range(35):
        p=pic(n); p.save('data/guide/foe_grid/%02d.png'%n); o.paste(p.resize((196,188)),(n%7*200,n//7*195))
    o.save('/tmp/foe.png')
