"""rec(m,steps,keys): list per step of chunks (ptr,words,lr) sent through 01FFF1DC"""
import ctypes as C
from wm import *
from gx import *
CB=C.CFUNCTYPE(None,U,C.POINTER(U))
class Rec:
    def __init__(s,m):
        s.m=m; s.steps=[]; s.cur=[]; s.c=CB(s.cb); L.wm_cb(C.cast(s.c,P)); exec_on(0x1fff1dc,0x20b5868); s.extra={}
    def cb(s,pc,r):
        if pc==0x1fff1dc:
            a,n=r[1],r[2]
            if 0x2000000<=a<0x2400000: s.cur.append((a,s.m.ram[a-0x2000000:a-0x2000000+n].view('<u4').copy(),r[14]))
            else: s.cur.append((a,None,n))
        elif pc==0x20b5868: s.steps.append(s.cur); s.cur=[]
        elif pc in s.extra: s.extra[pc](r)
        L.wm_evclr()
if __name__=="__main__":
    import sys
    m=M(1,2,sys.argv[1]); R=Rec(m); m.f("LEFT",n=9)
    for a,w,lr in R.steps[3]:
        if w is None: print(hex(a),None,lr); continue
        ring=0x23dcd80<=a<0x23dcd80+0x3000*4
        print(hex(a),len(w),hex(lr),'RING' if ring else 'ext')
        P_=parse(w); s=''
        nv=0
        for p,op,v in P_:
            if v is None: s+=f' BAD{op:x}'; break
            if op in(0x20,0x21,0x22,0x23,0x24,0x25,0x26,0x27,0x28) : nv+=1; continue
            if nv: s+=f' [{nv}v]'; nv=0
            if ring: s+=f' {op:02x}('+','.join('%x'%x if x<0x80000000 else '-%x'%(0x100000000-x) for x in v)+')'
            else: s+=f' {op:02x}'
        print('   ',s[:1200] if ring else s[:300], f'[{nv}v]')
