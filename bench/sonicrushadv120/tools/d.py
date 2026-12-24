# d.py addr[,n] ... : disassemble the unpacked game (ov=NAME to choose the overlay)
import sys,os,struct,capstone
S=os.path.dirname(os.path.abspath(__file__)); md=capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_ARM); mt=capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_THUMB)
A=open(S+"/bin/arm9.bin","rb").read()
def word(a,ov=None):
    if ov and a>=0x2152960: d=open(f"{S}/bin/{ov}.bin","rb").read(); o=a-0x2152960
    elif 0x1ff8000<=a<0x1ffc000: d,o=A,0x132a40+a-0x1ff8000
    else: d,o=A,a-0x2000000
    return struct.unpack_from("<I",d,o)[0]
def dis(a,n=None,ov=None,out=print):
    i=0
    while n is None or i<n:
        w=word(a,ov); q=list(md.disasm(struct.pack("<I",w),a)); s=f"{q[0].mnemonic} {q[0].op_str}" if q else f".word {w:08x}"
        if q and "[pc, #" in s:
            try: s+="   ; =%08x"%word(a+8+int(s.split("#")[1].rstrip("]"),16),ov)
            except Exception: pass
        out(f"{a:08x} {s}"); i+=1; a+=4
        if n is None and (w==0xE12FFF1E or (w&0xFFFF8000)==0xE8BD8000 or i>400): break
if __name__=="__main__":
    ov=None
    for x in sys.argv[1:]:
        if x.startswith("ov"): ov=x; continue
        p=x.split(","); dis(int(p[0],16),int(p[1]) if len(p)>1 else None,ov); print()
