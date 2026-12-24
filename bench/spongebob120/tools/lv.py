from wm import *; import re
for st in("room","town"):
    m=M(1,2,st); m.f(0,n=2); b=m.ram.tobytes()
    for g in re.finditer(rb"[ -~]{5,}",b):
        if g.start()>0x177000 or st=="room":
            x=g.group()
            if re.search(rb"Levels/|Downtown|Shady|Shoals|RestHome|DownTown",x): print(st,hex(0x2000000+g.start()),x[:100])
