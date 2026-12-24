from wm import *
import capstone
m=M(1,1); m.load(sys.argv[1]); a=int(sys.argv[2],16); n=int(sys.argv[3])
md=capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_ARM if len(sys.argv)>4 else capstone.CS_MODE_THUMB); md.skipdata=True
for i in md.disasm(bytes(m.ram[a-0x2000000:a-0x2000000+n]),a): print(f"{i.address:08X} {i.mnemonic} {i.op_str}")
