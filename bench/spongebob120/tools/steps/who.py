import sys; sys.path.insert(0,"tools"); import wm, ctypes as C, numpy as np
from wm import M,L,CALLBACK
m=M("spongebob120",refresh=1,arm9=4,sav="",state="ball",codes="bench/spongebob120/tools/heap.txt"); m.f("LEFT",n=30)
T=[0x21ef74c,0x21ef8d8,0x21efa8c,0x21f03cc,0x2246604,0x226826c,0x237c4c8]
code=lambda a:(0x2000000<=a<0x20f0000) or (0x1ff8000<=a<0x2000000)
def word(a):
    if 0x2000000<=a<0x2400000: return m.r(a)
    if 0x1ff8000<=a<0x2000000: return int(m.itcm[a-0x1ff8000:a-0x1ff8000+4].view("<u4")[0])
    if 0x27e0000<=a<0x27e4000: return int(m.dtcm[a-0x27e0000:a-0x27e0000+4].view("<u4")[0])
    return 0
def stack(sp,n=220):
    o=[]
    for i in range(n):
        v=word(sp+4*i)
        if code(v) and not v&3 and (word(v-4)>>24)&15==11 : o.append(hex(v-4)[2:])
        elif code(v) and not v&3 and (word(v-4)&0x0ffffff0)==0x012fff30: o.append("*"+hex(v-4)[2:])
        elif code(v) and not v&3 and word(v-4)==0xe12fff10 : pass
    return o
if __name__=="__main__":
    for a in T: wm.mem_on(a,a+4) if a==T[0] else None
    seen=0
    for a in T:
        wm.hooks_off(); wm.events(); wm.mem_on(a,a+4); m.f("LEFT",n=2); ev=wm.events()
        print(hex(a),[(hex(e["pc"]),hex(e["lr"]),hex(e["sp"]),int(e["line"]),hex(e["val"])) for e in ev][:6])
