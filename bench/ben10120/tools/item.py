from exact import *
keys=script(4,520)
for R,co in((1,None),(2,CO)):
    m=M(R,1 if R==1 else 4,state="b1_9",codes=co); cnt=[0]
    @C.CFUNCTYPE(None,U,C.POINTER(U))
    def cb(pc,r):
        if pc&~1==0x204027c: cnt[0]+=1; return
        if not 499<=cnt[0]<=506: return
        if pc==0x205a1f0 and r[4]==0x2351440: print(R,"cnt",cnt[0],"MODE",m.r(0x23c4408) if R==2 else "-","place",hex(m.sp(r[1])),hex(m.sp(r[1]+4)),"item has",hex(m.r(0x2351650)),"flag",m.r(0x2351440+0x158)&255, "hero",hex(m.r(0x23514b0)))
    exec_on(0x204027c,0x205a1cc,0x205a1f0); L.wm_cb(cb)
    while cnt[0]<=506: m.f(keys[max(cnt[0]-1,0)])
    exec_off()
