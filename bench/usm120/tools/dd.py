"""dd.py ADDR[:N] ...  (no N: whole function)"""
import sys,struct,re
from capstone import *
B='<repo>/out/usm/'
I=open(B+'itcm.bin','rb').read();R=open(B+'ram.bin','rb').read()
def w(a): return struct.unpack_from('<I',I,a-0x1ff8000)[0] if 0x1ff8000<=a<0x2000000 else struct.unpack_from('<I',R,a-0x2000000)[0]
md=Cs(CS_ARCH_ARM,CS_MODE_ARM)
for arg in sys.argv[1:]:
    a,_,n=arg.partition(':');a=int(a,16);far=a;x=a;end=a+4*int(n) if n else a+4*1500
    print('==',arg)
    while x<end:
        v=w(x);i=next(md.disasm(struct.pack('<I',v),x),None)
        s=f"{i.mnemonic} {i.op_str}" if i else f".word {v:08x}"
        if i and i.mnemonic.startswith('ldr') and '[pc' in s:
            o=re.search(r'#(-?0x[0-9a-f]+|-?\d+)\]',s);o=int(o.group(1),0) if o else 0
            try:s+=f"   ; ={w(x+8+o):08x}"
            except Exception:pass
        if i and re.match(r'b(?!l|x|ic)',i.mnemonic) and '#' in s:
            t=int(s.split('#')[1],16)
            if t-a<6000:far=max(far,t)
        print(f"{x:08X} {s}")
        if not n and i and x>=far and (i.mnemonic in('bx','b') or 'pc}' in s):break
        x+=4
