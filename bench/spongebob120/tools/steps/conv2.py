# conv2.py state old_reserve codes|orig out: a state moved to codes that take less of the heap (or to the original)
import sys; sys.path.insert(0,"bench/spongebob120/tools/steps"); from st import *
def rd(p):
    W=[];g=None
    for l in open(p):
        l=l.split()
        if len(l)!=2 or l[0][0]=="#": continue
        a,v=int(l[0],16),int(l[1],16)
        if a>>28==5: g=(a&0xFFFFFFF,v)
        elif a>>28==0: W.append((a,v,g))
    return W
def conv2(st,oldres,codes,out,old="out/sb/v8old.txt"):
    mm=M("spongebob120",refresh=2,arm9=4,sav="",state=st,codes=None); clean=M("spongebob120",refresh=1,arm9=4,sav="",state="orig_state-0",codes=None).ram.copy().view("<u4")
    mm=M("spongebob120",refresh=2,arm9=4,sav="",state=st,codes=None); done=[0]
    oldend=0x23E0000-oldres; new=[] if codes=="orig" else rd(codes); base=0x23E0000 if codes=="orig" else [v for a,v,g in new if g and g[0]==0x23FFDA0][0] and [g[1] for a,v,g in new if g and g[0]==0x23FFDA0][0]
    O=rd(old); h=0x21847c0
    def f(pc,r):
        if done[0]: return
        for a,v,g in O:
            if a<0x2180000: mm.w(a,int(clean[(a-0x2000000)>>2]))
        assert mm.r(oldend-4)==0, hex(mm.r(oldend-4))
        for a in range(oldend,0x23E0000,4): mm.w(a,0)
        mm.w(oldend-4,base-oldend); mm.w(base-4,0); mm.w(h+0x14,mm.r(h+0x14)+base-oldend); mm.w(0x23FFDA0,base)
        for a,v,g in new:
            if not(g and g[0]>=0x23C5000 and g[0]<0x23E0000): mm.w(a,v)
        mm.dtcm[0x16A8:0x16AC].view("<u4")[0]=0x01FFF158; mm.itcm[0x32A0:0x32A4].view("<u4")[0]=0xE5901054; done[0]=1
    cb=CALLBACK(f); wm.exec_on(0x2000834); L.wm_cb(C.cast(cb,C.c_void_p)); mm.f(0,n=4); wm.hooks_off(); wm.events(); mm.save(out); print(st,"->",out,done,hex(base),hex(mm.r(h+0x14)))
if __name__=="__main__": conv2(sys.argv[1],int(sys.argv[2],16),sys.argv[3],sys.argv[4])
