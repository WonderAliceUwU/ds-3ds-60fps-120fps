import sys,capstone
"""dis.py addr n [T] [state]"""
from wm import *
def dis(ram,a,n,t=False):
    md=capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_THUMB if t else capstone.CS_MODE_ARM)
    o=a&0x3FFFFF; end=o+n*4
    while o<end:
        got=False
        for i in md.disasm(bytes(ram[o:end]),0x02000000+o):
            s=i.op_str
            if 'pc, #' in s and i.mnemonic.startswith('ldr'):
                q=((i.address+(4 if t else 8))&~3)+int(s.split('#')[1].rstrip(']'),0)*(-1 if '#-' in s and 0 else 1)
                if 0x02000000<=q<0x02400000: s+=f"  ; ={int.from_bytes(bytes(ram[q&0x3FFFFF:(q&0x3FFFFF)+4]),'little'):08X}"
            print(f"{i.address:08X} {i.mnemonic} {s}"); o=i.address+i.size-0x02000000; got=True
        if o<end: print(f"{0x2000000+o:08X} .word {int.from_bytes(bytes(ram[o:o+4]),'little'):08X}"); o+=4 
if __name__=="__main__":
    a=np.fromfile(S+"/st/"+(sys.argv[4] if len(sys.argv)>4 else "throw")+".ram","u1"); dis(a,int(sys.argv[1],16),int(sys.argv[2]),len(sys.argv)>3 and sys.argv[3]=="T")
