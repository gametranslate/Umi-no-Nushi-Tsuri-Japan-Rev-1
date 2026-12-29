from strs import *
import struct
B=0x38000
W=lambda a: struct.unpack_from('<H',r,B+a-0x8000)[0]
print(r[B+0x4f80:B+0x5180].hex(' '))
print(dec(r,B+0x5080,B+0x5500))
print(dec(r,B+0x7400,B+0x7800))
