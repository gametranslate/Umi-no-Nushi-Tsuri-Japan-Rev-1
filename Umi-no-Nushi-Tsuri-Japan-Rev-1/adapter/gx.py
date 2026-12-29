"""Nạp công cụ chụp (class G) cho script nhỏ: from gx import *"""
import os,sys
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]
__file__=H+'/gallery.py'
exec(compile(open(H+'/gallery.py',encoding='utf-8').read().split("if __name__=='__main__'")[0],'g','exec'))
def w(e,a): return int(e.ram[a])|int(e.ram[a+1])<<8
