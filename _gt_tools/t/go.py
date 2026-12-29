"""go.py state 'cmds' out  : L30 = hold left 30 frames, a/b/x/y/s press, .N wait, ! shot; each step shot when --all"""
import sys; sys.path[:0]=['adapter','tmp']; from emu import *
R='build/out/Umi no Nushi Tsuri (English).sfc'
D=dict(L='left',R='right',U='up',D='down')
def go(e,cmds,im,every=True):
    for c in cmds.split():
        if c=='!': im.append(e.img()); continue
        if c[0] in D and c[1:].isdigit(): e.run(int(c[1:]),D[c[0]]); e.run(4)
        elif c[0]=='.': e.run(int(c[1:]))
        elif c.startswith('save:'): e.save('playtest/states/'+c[5:]); continue
        elif c.startswith('p:'): a,v=c[2:].split('='); a=int(a,16); v=int(v,16); e.ram[a]=v&255; e.ram[a+1]=v>>8; continue
        else: e.press({'s':'start','e':'select','l':'l','r':'r'}.get(c,c),4,50)
        if every: im.append(e.img())
if __name__=='__main__':
    e=Emu(R); e.load('playtest/states/'+sys.argv[1]); im=[]; go(e,sys.argv[2],im); sheet(im,6).save('tmp/a.png')
    r=e.ram; print('141a',r[0x141a],'mode',[int(x) for x in r[0x1410:0x1440]])
