# dis.py ADDR N [state]  auto-thumb with 't' suffix; from live RAM
from wm import *
import sys,subprocess,tempfile
a=int(sys.argv[1].rstrip('t'),16); th=sys.argv[1].endswith('t'); n=int(sys.argv[2]); st=sys.argv[3] if len(sys.argv)>3 else "n2"
m=M(1,1); m.load(st)
rd=lambda x: bytes(m.itcm[x&0x7fff:(x&0x7fff)+4]) if x>>24==1 else int(m.r(x)).to_bytes(4,'little')
d=bytes(b for i in range(n) for b in rd(a+4*i))
f=tempfile.mktemp(); open(f,"wb").write(d)
o=subprocess.run(["/opt/homebrew/bin/arm-none-eabi-objdump","-D","-b","binary","-marm"]+(["-Mforce-thumb"] if th else [])+["--adjust-vma=%#x"%a,f],capture_output=True,text=True).stdout
print("\n".join(l.replace("\t"," ") for l in o.splitlines()[7:]))
