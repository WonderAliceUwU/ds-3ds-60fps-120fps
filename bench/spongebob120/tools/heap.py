from wm import *
import sys
res=int(sys.argv[1],16)
code=subprocess=None
sys.path.insert(0,S+"/repo/tools"); from asm import assemble
w=assemble(0x20b7ae0,f"sub r5,r0,#{res}")[0][1]
open("heap.txt","w").write(f"520B7AE4 E1A01005\n020B7AE0 {w:08X}\nD2000000 00000000\n")
for a9 in (1,2,4):
    m=M(1,a9,None,"heap.txt"); exec_on(0x20b7ae0,0x20b7ae4)
    for i in range(60):
        m.f(0)
        for e in m.events(): print(a9,'frame',i,hex(e['pc']),e['line'],hex(e['r0']))
    exec_off(); print(hex(m.r(0x20b7ae0)),hex(m.r(0x27ffda0)))
