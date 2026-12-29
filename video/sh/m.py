from PIL import Image
import sys
I=[Image.open('/home/claude/video/sh/%s.png'%l) for l in sys.argv[1].split(',')]
W=max(i.width for i in I); H=sum(i.height+4 for i in I); o=Image.new('RGB',(W,H)); y=0
for i in I: o.paste(i,(0,y)); y+=i.height+4
o=o.resize((W*3//4,H*3//4)); o.save('/home/claude/video/sh/_a.png')
