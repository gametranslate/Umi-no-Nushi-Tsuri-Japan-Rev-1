"""Mỗi frame: code nào đang gọi chờ VBlank (đọc địa chỉ trả về trên stack).  Dùng để tìm chỗ chờ thừa."""
import sys,os,itertools
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]
exec(compile(open(H+'/timing.py',encoding='utf-8').read().split("\nif __name__=='__main__'")[0],'t','exec'))
def callers(e):
    e.save('tmp/wt.st'); d=open('tmp/wt.st','rb').read(); i=d.find(b'REG:')+11; r=d[i:i+16]; S=r[8]<<8|r[9]; st=bytes(e.ram[S+1:0x200]); pc=r[0]<<16|r[14]<<8|r[15]
    if pc==0x8469: pc=st[3]<<16|st[2]<<8|st[1]; st=st[4:]          # NMI vừa vào: lấy chỗ bị ngắt
    wait=pc>>8==0x808f and 0x3a<=pc&255<=0x4e
    i=st.find(b'\x92\x85')
    if wait and i>=0:
        st=st[i+2:]; a=st[0]|st[1]<<8|st[2]<<16; return 'chờ %06X | '%(a-3)+st[3:15].hex(' ')
    return 'chờ chính' if wait else 'BẬN %02X | '%(pc>>16)+st[:0].hex()
def trace(e,key,n,hold=4):
    L=[]
    for k in range(n): e.run(1,KEY.get(key,key) if k<hold else ''); L.append(callers(e))
    out=[]; 
    for v,g_ in itertools.groupby(L): out.append('%s ×%d'%(v,len(list(g_))))
    return out
