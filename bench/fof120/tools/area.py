# original: does the game touch 0x020E2400-0x020E5400 ? new: is anything past our data written by others?
import sys; from wm import *
st=sys.argv[1]; m=M(1,1,st); a=bytes(m.ram[0xE2400:0xE8300]); ch=0
KS=['A','RIGHT','B','DOWN','A','START','UP','LEFT']
for i in range(20*60):
    m.f(KS[i//40%8] if i%40<8 else 0)
    if i%60==59:
        b=bytes(m.ram[0xE2400:0xE8300]); ch+=a!=b; a=b
print(st,'changed looks',ch,'nonzero data area',sum(1 for x in a[0x1400:0x3000] if x))
