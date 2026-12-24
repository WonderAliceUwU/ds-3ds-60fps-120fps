"""dis.py state ADDR n [a] : thumb (or arm) of RAM, with literals and bl targets"""
import sys; from wm import *; from capstone import *
st,a,n=sys.argv[1],int(sys.argv[2],16),int(sys.argv[3]); arm=len(sys.argv)>4; m=M(1,1,st)
c=Cs(CS_ARCH_ARM,CS_MODE_ARM if arm else CS_MODE_THUMB); c.skipdata=True
b=bytes(m.ram[a-0x2000000:a-0x2000000+n*4])
for i in list(c.disasm(b,a))[:n]:
    x=""
    if "[pc" in i.op_str:
        try:
            o=int(i.op_str.split("#")[1].rstrip("]"),0) if "#" in i.op_str else 0; p=((i.address+(8 if arm else 4))&~3)+o; x="; =%08X"%m.r(p)
        except Exception: pass
    print("%08X %s %s %s"%(i.address,i.mnemonic,i.op_str,x))
