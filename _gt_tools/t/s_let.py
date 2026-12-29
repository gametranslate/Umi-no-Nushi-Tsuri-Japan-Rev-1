import sys; sys.path[:0]=['adapter','tmp']; from emu import *
def frc(rom,tgt,pt,frames,st='playtest/states/house.jp'):
    d=bytearray(open(rom,'rb').read()); d[0x449]=0x22; d[0x44a:0x44d]=bytes([tgt&255,tgt>>8&255,tgt>>16])
    for a,v in pt: d[a]=v
    open('tmp/force.sfc','wb').write(d); e=Emu('tmp/force.sfc'); e.load(st); e.run(5); e.ram[0x141a]=10; im=[]
    import lz; r=bytes(d); m=[x for x in range(0x8a5a,0x8a5b)][0]; ad=(r[m+6]<<16|r[m+1]|r[m+2]<<8); t=lz.dec(r,ad)[0]; e.vram[0x4000:0x4000+len(t)]=np.frombuffer(bytes(t),np.uint8)
    e.sram[0x1c:0x24]=np.frombuffer((b'Ichiro\0\0' if rom!='tmp/jp.sfc' else b'\x01\x02\x03\0\0\0\0\0'),np.uint8)
    for f in frames: e.run(f); im.append(e.img())
    return e,im
if __name__=='__main__':
    im=[]
    for R in ('tmp/jp.sfc','build/out/Umi no Nushi Tsuri (English).sfc'):
        for i in range(5):
            e,x=frc(R,0x818AEF,[(0x8b06,i)],(170,)); im+=x; e.press('a',4,250); im.append(e.img()); 
        e,x=frc(R,0x818A95,[],(250,)); im+=x; im+=x
    sheet(im,6).save('tmp/a.png')
