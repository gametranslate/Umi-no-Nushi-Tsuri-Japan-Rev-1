import sys; sys.path.insert(0,'adapter'); from emu import *; import time
e=Emu('tmp/jp.sfc'); t=time.time(); im=[]
for i in range(20):
    e.run(100); im.append(e.img())
print(time.time()-t,e.fmt,im[0].size,len(e.sram)); sheet(im,5).save('tmp/a.png')
