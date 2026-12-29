import sys
def sub(f,a,b):
    s=open(f,encoding='utf-8').read(); assert s.count(a)>=1,a; open(f,'w',encoding='utf-8').write(s.replace(a,b))
