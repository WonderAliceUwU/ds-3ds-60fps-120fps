"""Contact sheet of screenshots.   sheet.py out.png a.png b.png ..."""
import sys
from PIL import Image
ims=[Image.open(p).resize((200,240)) for p in sys.argv[2:]]
c=min(8,len(ims)); s=Image.new("RGB",(200*c,240*((len(ims)+c-1)//c)))
for i,m in enumerate(ims): s.paste(m,(200*(i%c),240*(i//c)))
s.save(sys.argv[1])
