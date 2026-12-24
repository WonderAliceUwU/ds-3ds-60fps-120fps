from wm import *
import sys,struct
# the 3D commands of one step, as they enter the library. a7.py state [frames before]
NAME={0:'NOP',0x10:'MODE',0x11:'PUSH',0x12:'POP',0x13:'STORE',0x14:'RESTORE',0x15:'IDENT',0x16:'LOAD44',0x17:'LOAD43',0x18:'MUL44',0x19:'MUL43',0x1a:'MUL33',0x1b:'SCALE',0x1c:'TRANS',0x20:'COLOR',0x21:'NORMAL',0x22:'TEX',0x23:'V16',0x24:'V10',0x25:'VXY',0x26:'VXZ',0x27:'VYZ',0x28:'VDIFF',0x29:'POLYATTR',0x2a:'TEXIMG',0x2b:'PLTT',0x30:'DIF',0x31:'SPE',0x32:'LVEC',0x33:'LCOL',0x34:'SHIN',0x40:'BEGIN',0x41:'END',0x50:'SWAP',0x60:'VIEWPORT',0x70:'BOX'}
m=M(1,1,sys.argv[1]); m.f(n=int(sys.argv[2]) if len(sys.argv)>2 else 3)
out=[]
def rd(a,n):
    return [m.sp(a+4*i) if a>>16==0x27E else m.r(a+4*i) for i in range(n)]
@C.CFUNCTYPE(None,C.c_uint32,P)
def cb(pc,r):
    R=arr(r,64,"<u4"); a=[int(x) for x in R[:16]]
    if pc==0x1ff93d8: out.append(('op',a[14],a[0],rd(a[1],a[2]),a[13]))
    elif pc==0x1ff9328: out.append(('dl',a[14],a[0],a[1],a[13]))
    else: out.append((hex(pc),a[14],a[0],a[1],a[13]))
X=[0x1ff93d8,0x1ff9328,0x202683c,0x1ffbc50,0x20290e4]
exec_on(*X); L.wm_cb(C.cast(cb,P)); m.f(n=2)
if __name__=="__main__":
    k=[i for i,x in enumerate(out) if x[0]=='0x202683c']; o=out[k[0]+1:k[1]+1]; print(len(o))
    for x in o:
        if x[0]=='op':
            c=[(x[2]>>s)&255 for s in(0,8,16,24)]
            print('op lr %08X'%x[1],'+'.join(NAME.get(q,hex(q)) for q in c if q),[ (v-(1<<32) if v>>31 else v) for v in x[3]][:16])
        else: print(x[0],'lr %08X'%x[1],hex(x[2]),x[3])
