"""Call chain of the main thread: return addresses on its stack.   stack.py <state> [max]"""
from um import *
import struct
e = boot(sys.argv[1]); e.run(20)
out = []
for a in range(0x0FFFF000 + 0xFFC, 0x0FFF8000, -4):
    if not e.host(a): break
    v = e.read(a)
    if 0x100000 < v < 0x5BA000 and v % 4 == 0 and e.host(v):
        w = e.read(v - 4)
        if (w & 0x0F000000) == 0x0B000000 or (w & 0x0FFFFFF0) == 0x012FFF30:
            t = ""
            if (w & 0x0F000000) == 0x0B000000:
                o = w & 0xFFFFFF; o -= (o >> 23) << 24
                t = f"-> {v - 4 + 8 + 4 * o:06x}"
            out.append(f"{a:08x} ret {v:06x} {t}")
print("\n".join(out[:int(sys.argv[2]) if len(sys.argv) > 2 else 45]))
