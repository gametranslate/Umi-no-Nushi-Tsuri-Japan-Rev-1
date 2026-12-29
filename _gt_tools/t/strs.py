import sys,re; sys.path.insert(0,'adapter')
from tbl import *; import glob
r=open(glob.glob('rom/*.sfc')[0],'rb').read()
def strs(a,e):
    o=a;out=[]
    while o<e:
        s=o
        while r[o]!=0:
            o+= 2 if 0xe0<=r[o]<=0xef else 1
        out.append((s,o)); o+=1
    return out
