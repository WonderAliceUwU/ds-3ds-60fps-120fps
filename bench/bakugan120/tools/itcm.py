import sys,capstone,numpy as np
a=np.fromfile('st/throw.itcm','u1'); md=capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_ARM)
def d(lo,hi):
    o=lo
    while o<hi:
        for i in md.disasm(bytes(a[o&0x7FFF:hi&0x7FFF or 0x8000]),o):
            s=i.op_str
            if '[pc, #' in s:
                q=i.address+8+int(s.split('#')[1].rstrip(']'),0); s+=' ; =%08X'%int.from_bytes(bytes(a[q&0x7FFF:(q&0x7FFF)+4]),'little')
            print('%08X %s %s'%(i.address,i.mnemonic,s)); o=i.address+4
        if o<hi: print('%08X .word %08X'%(o,int.from_bytes(bytes(a[o&0x7FFF:(o&0x7FFF)+4]),'little'))); o+=4
d(int(sys.argv[1],16),int(sys.argv[2],16))
