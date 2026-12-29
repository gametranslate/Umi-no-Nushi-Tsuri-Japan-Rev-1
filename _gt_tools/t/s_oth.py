import sys; sys.path[:0]=['adapter','tmp']; from emu import *; from force import force
R=sys.argv[1] if len(sys.argv)>1 else 'build/out/Umi no Nushi Tsuri (English).sfc'; im=[]
for a in (0x818010,0x81802C,0x82CF41,0x82CF45,0x82CF3D,0x83D3C3,0x85C22F):
    try:
        e,i=force(R,a,[],st='playtest/states/house.jp'); im+=i[-1:]
        for k in ['a','a','a']: e.press(k,4,120); im.append(e.img())
    except Exception as x: print(hex(a),x)
sheet(im,4).save(sys.argv[2] if len(sys.argv)>2 else 'tmp/a.png')
