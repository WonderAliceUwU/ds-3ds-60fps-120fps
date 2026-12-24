from wm import *
import struct
b=open(S+"/../arm9.bin","rb").read(); w=lambda a:struct.unpack("<I",b[a-0x2000000:a-0x2000000+4])[0]
m=M(1,1)
for st in ("title","map","n2","b2_5","n1"):
    m.load(st); m.f(0); s=m.r(m.r(0x2001004)+0x100); print(st,"scene",hex(m.r(s)),[(hex(k),hex(m.r(m.r(s+k))),hex(m.r(m.r(m.r(s+k))+0xb0))) for k in(0x7c,0x80,0x84)])
# every vtable whose +0xB0 is a function that touches POWCNT
import re,glob
for x in sorted(glob.glob(S+"/../../ben10ram/ghidra/fn/02*.c")):
    t=open(x).read()
    if re.search("4000304",t): 
        a=int(os.path.basename(x)[:-2],16); print(hex(a),"85d4" if "21d85d4" in t.lower() else "", "from",re.findall("called from:(.*)",t)[0][:60])
