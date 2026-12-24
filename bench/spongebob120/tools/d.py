# dis.py addr n [t]  arm9.bin + pool annotations
import sys,struct,os
from capstone import *
S=os.path.dirname(os.path.abspath(__file__)); d=open(S+"/../../spongebob120/arm9.bin","rb").read()
a=int(sys.argv[1],16);n=int(sys.argv[2]);t=len(sys.argv)>3
md=Cs(CS_ARCH_ARM,CS_MODE_THUMB if t else CS_MODE_ARM)
o=a-0x2000000 if a>=0x2000000 else a-0x1ff8000+0xfa500;z=2 if t else 4;i=0
while i<n:
    r=list(md.disasm(d[o:o+4],a,1))
    if not r: print(f"{a:08x} .word {struct.unpack_from('<I',d,o)[0]:08x}");o+=z;a+=z;i+=1;continue
    x=r[0];s=""
    if "[pc" in x.op_str:
        import re
        q=re.search(r"#(-?(?:0x)?[0-9a-f]+)\]",x.op_str); 
        if q:
            p=((a+(4 if t else 8))&~3)+int(q[1],0); p=p-0x2000000 if p>=0x2000000 else p-0x1ff8000+0xfa500
            if 0<=p<len(d)-4: s=f"   ; ={struct.unpack_from('<I',d,p)[0]:08x}"
    print(f"{a:08x} {x.mnemonic} {x.op_str}{s}");o+=x.size;a+=x.size;i+=1
