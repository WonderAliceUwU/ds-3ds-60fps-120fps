# conv.py state newcodes out: the caves of a state changed for others at the top of a step, outside them
import sys; sys.path.insert(0,"out/sb"); from st import *
def conv(st,codes,out):
    mm=M("spongebob120",refresh=2,arm9=4,sav="",state=st,codes=None); done=[0]
    W=[]; sk=False
    for l in open(codes):
        l=l.split()
        if len(l)!=2 or l[0][0]=="#": continue
        a,v=int(l[0],16),int(l[1],16)
        if a>>28==5: sk=(a&0xFFFFFFF)==0x23C5000
        elif a>>28==0 and not sk: W.append((a,v))
    def f(pc,r):
        if done[0]: return
        for a,v in W: mm.w(a,v)
        mm.itcm[0x32A0:0x32A4].view("<u4")[0]=0xE5901054; done[0]=1       # FORCE again: 01FFB2A0
    cb=CALLBACK(f); wm.exec_on(0x2000834); L.wm_cb(C.cast(cb,C.c_void_p)); mm.f(0,n=4); wm.hooks_off(); wm.events(); mm.f(0,n=4); mm.save(out); print(st,"->",out,done,hex(int(mm.itcm[0x32A0:0x32A4].view("<u4")[0])))
if __name__=="__main__": conv(*sys.argv[1:4])
