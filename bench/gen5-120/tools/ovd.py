# disassemble live memory around an address: ovd.py state addr n
from ab import *
import capstone
sys.path.insert(0,S)
m=M(1,4,sys.argv[1]); a=int(sys.argv[2],16)&~1; n=int(sys.argv[3]); md=capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_THUMB)
from who import ovof
print(ovof(m,a))
b=bytes(m.ram[a-0x2000000:a-0x2000000+n*2]); pc=a
while pc<a+n*2:
    i=next(md.disasm(b[pc-a:pc-a+4],pc),None)
    if not i: print(hex(pc),"?"); pc+=2; continue
    x=""
    if 'pc, #' in i.op_str and i.mnemonic=='ldr': x=" ; "+hex(m.r(((pc+4)&~3)+int(i.op_str.split('#')[1].rstrip(']'),16)))
    print(hex(pc),i.mnemonic,i.op_str+x); pc+=i.size
