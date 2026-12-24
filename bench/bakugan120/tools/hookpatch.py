import re
t=open('ARM.cpp').read()
a=t.index('void ARMv5::Execute()'); b=t.index('template void ARMv5::Execute<')
s=t[a:b]
s=s.replace("                R[15] += 2;\n","                R[15] += 2;\n                if (HookOn) HookExec(this, R[15]-4);\n",1)
i=s.index("// prefetch",s.index("HookExec")); j=s.index("R[15] += 4;\n",i)
s=s[:j]+"R[15] += 4;\n                if (HookOn) HookExec(this, R[15]-8);\n"+s[j+12:]
t=t[:a]+s+t[b:]
k=t.index('namespace melonDS')
dec="extern bool HookOn,MemOn; void HookExec(ARMv5*,u32); void HookMem(ARMv5*,u32,u32,int);\n"
k=t.index('{',k)+1; t=t[:k]+"\n"+dec+t[k:]
open('ARM.cpp','w').write(t)
t=open('CP15.cpp').read()
k=t.index('{',t.index('namespace melonDS'))+1; t=t[:k]+"\n"+dec+t[k:]
for n,ty,sz in (("DataWrite8","u8",1),("DataWrite16","u16",2),("DataWrite32","u32",4),("DataWrite32S","u32",4)):
    h=f"void ARMv5::{n}(u32 addr, {ty} val)\n{{\n"; assert h in t; t=t.replace(h,h+f"    if (MemOn) HookMem(this, addr, val, {sz});\n")
for n,sz in (("DataRead8",17),("DataRead16",18),("DataRead32",20),("DataRead32S",20)):
    h=f"void ARMv5::{n}(u32 addr, u32* val)\n{{\n"; assert h in t; t=t.replace(h,h+f"    if (MemOn) HookMem(this, addr, 0, {sz});\n")
open('CP15.cpp','w').write(t)
t=open('GPU.cpp').read()
k=t.index('{',t.index('namespace melonDS'))+1; t=t[:k]+"\nint gKeyLine=-1; unsigned gKeyNext=0;\n"+t[k:]
h="void GPU::StartScanline(u32 line) noexcept\n{\n"; assert h in t
t=t.replace(h,h+"    if ((int)line==gKeyLine) { NDS.SetKeyMask(0xFFF&~gKeyNext); gKeyLine=-1; }\n")
open('GPU.cpp','w').write(t)