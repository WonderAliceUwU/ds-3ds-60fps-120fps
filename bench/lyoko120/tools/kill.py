from state import *
def shot(kill,st,n,box,q=0,keys=0,pre=()):
    m=M(1,4,st); 
    for a,b in pre: m.f(a,None,b)
    def cb(*a):
        if kill: m.w(kill+0x14,m.r(kill+0x14)&~255)
    f=C.CFUNCTYPE(None,C.c_uint32)(cb); exec_on(0x020564A0); L.wm_cb(f); m.f(keys,None,n); L.wm_cb(None); exec_off(); m.events()
    x0,y0,x1,y1=box; return m.scr()[q][y0:y1,x0:x1].copy(),m
if __name__=="__main__":
    box=(140,66,160,92); base,m=shot(0,'y103',5,box)
    for e,t in [(e,t) for s,e,t in els(m) if t in(1,4) and m.r(e+0x14)&255]:
        s,_=shot(e,'y103',5,box); d=int((s!=base).sum())
        if d: print(hex(e),t,d,[hex(v&0xffffffff) for v in words(m,e,34).tolist()])
