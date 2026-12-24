import cdis,re,os
two=os.environ['CRO']=='2'; fn=0xAEF0B0 if two else 0xB58C3C
W=lambda a:cdis.word(a)
lo,hi=(0x9EC000,0xBE0000) if two else (0xA90000,0xC30000)
call=[a for a in range(lo,hi,4) if W(a)>>24==0xEB and (a+8+(((W(a)&0xFFFFFF)^0x800000)-0x800000)*4)==fn]
print('// callers',[hex(a) for a in call])
out={}
def put(a,n): out[a]=(W(a),n)
put(fn,0xE2800030); put(fn+4,0xE0922000|0); 
out[fn]=(W(fn),0xE2800030); out[fn+4]=(W(fn+4),0xE0922000); out[fn+8]=(W(fn+8),0x52700F57); 
o=W(fn+0xC); assert o>>24==0xAA; out[fn+0xC]=(o,0x4A000000|o&0xFFFFFF)
for a in range(lo,hi,4):
    w=[W(a+4*i) for i in range(6)]
    # cmp x,#0; movlt x,#0; rsb t,w,#0x100; cmp t,x; rsblt x,w,#0x100
    if w[0]&0xFFF0FFFF==0xE3500000:
        r=w[0]>>16&15
        if w[1]==0xB3A00000|r<<12 and w[2]&0xFFF00FFF==0xE2600C01 and w[4]&0xFFF0FFFF==0xB2600C01|r<<12:
            put(a,0xE3700028|r<<16); put(a+4,0xB3E00027|r<<12); put(a+8,w[2]&~0xFFF|0xF4A); put(a+16,w[4]&~0xFFF|0xF4A)
        if w[1]==0xB3A00000|r<<12 and w[2]>>24==0xBA and w[3]==0xE35000F0|r<<16 and w[4]==0xC3A000F0|r<<12:
            put(a,0xE3700028|r<<16); put(a+4,0xB3E00027|r<<12); put(a+12,0xE3500F46|r<<16); put(a+16,0xC3A00F46|r<<12)
from capstone import *
md=Cs(CS_ARCH_ARM,CS_MODE_ARM)
for a,(x,y) in out.items():
    d=lambda v:next((f'{i.mnemonic} {i.op_str}' for i in md.disasm(v.to_bytes(4,'little'),a)),'?')
    print(f'    0x{a:X}: (0x{x:08X}, 0x{y:08X}),  # {d(x)} -> {d(y)}')
