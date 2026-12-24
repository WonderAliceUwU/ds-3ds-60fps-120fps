"""dis.py state addr n: disassemble from the RAM of a state (arm, or thumb with addr+1)"""
import sys,capstone; from wm import *
m=M(1,1,sys.argv[1]); a=int(sys.argv[2],16);n=int(sys.argv[3])
md=capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_THUMB if a&1 else capstone.CS_MODE_ARM);md.skipdata=True
a&=~1;b=b"".join(m.r(a+4*i).to_bytes(4,"little") for i in range(n))
for i in md.disasm(b,a):
    x=""
    if "[pc" in i.op_str and i.mnemonic.startswith("ldr"):
        try:
            off=int(i.op_str.split("#")[1].rstrip("]"),16) if "#" in i.op_str else 0
            x=" ; =%08X"%m.r(((i.address&~3)+4 if a and md.mode==capstone.CS_MODE_THUMB else i.address+8)+off)
        except Exception as e: pass
    print("%08X %-8s %s%s"%(i.address,i.mnemonic,i.op_str,x))
