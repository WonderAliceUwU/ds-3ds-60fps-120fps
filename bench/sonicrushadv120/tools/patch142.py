import re
p='core/src/ARM.cpp'; s=open(p).read()
a=s.index("void ARMv5::Execute()"); b=s.index("template void ARMv5::Execute<CPUExecuteMode::Interpreter>")
body=s[a:b]
body=body.replace("                // prefetch\n                R[15] += 2;","                if (HookOn) HookExec(this, R[15]-2);\n                // prefetch\n                R[15] += 2;",1)
body=body.replace("                // prefetch\n                R[15] += 4;","                if (HookOn) HookExec(this, R[15]-4);\n                // prefetch\n                R[15] += 4;",1)
assert body.count("HookExec")==2
s=s[:a]+body+s[b:]
s=s.replace("template <CPUExecuteMode mode>\nvoid ARMv5::Execute()","extern bool HookOn; void HookExec(ARMv5*,u32);\ntemplate <CPUExecuteMode mode>\nvoid ARMv5::Execute()",1)
open(p,'w').write(s)
p='core/src/CP15.cpp'; s=open(p).read()
i=s.index("void ARMv5::DataRead8(")
s=s[:i]+"extern bool MemOn; void HookMem(ARMv5*,u32 addr,u32 val,int kind);\n"+s[i:]
for n,k in(("8",1),("16",2),("32",4),("32S",4)):
    s=s.replace(f"void ARMv5::DataWrite{n}(u32 addr, u{n.strip('S')} val)\n{{",f"void ARMv5::DataWrite{n}(u32 addr, u{n.strip('S')} val)\n{{\n    if (MemOn) HookMem(this, addr, val, {k});",1)
    s=s.replace(f"void ARMv5::DataRead{n}(u32 addr, u32* val)\n{{",f"void ARMv5::DataRead{n}(u32 addr, u32* val)\n{{\n    if (MemOn) HookMem(this, addr, 0, {k|16});",1)
print(s.count("HookMem"))
open(p,'w').write(s)

