import sys; sys.path.insert(0,'adapter'); from emu import *
# force.py rom target(hex 81xxxx) frames,.. pokes -> shots
def force(rom,tgt,pokes=(),st='playtest/states/house.jp',frames=(200,),keys=()):
    d=bytearray(open(rom,'rb').read()); o=0x444+0; assert d[o]==0x22 or True
    d[0x449]=0x22; d[0x44a]=tgt&255; d[0x44b]=tgt>>8&255; d[0x44c]=tgt>>16
    fn='tmp/force.sfc'; open(fn,'wb').write(d)
    e=Emu(fn); e.load(st); e.run(5)
    for a,v in pokes: 
        if a<0x20000: e.ram[a]=v&255; e.ram[a+1]=v>>8
    e.ram[0x141a]=10; im=[]
    for f in frames: e.run(f); im.append(e.img())
    for k in keys: e.press(k,4,80); im.append(e.img())
    return e,im
if __name__=='__main__':
    im=[]
    for t in sys.argv[2:]:
        p=t.split(','); e,i=force(sys.argv[1],int(p[0],16),[(int(x.split('=')[0],16),int(x.split('=')[1],16)) for x in p[1:]],frames=(250,)); im+=i
    sheet(im,5).save('tmp/a.png')
