from wm import *
import sys
# 3D words, lists, models per step; small/dynamic lists. words.py state frames
def rd(m,a): return m.sp(a) if a>>16==0x27E else m.r(a)
def run(st,n,inp=None):
    m=M(1,1,st); s=dict(w=0,dl=0,dlw=0,small=0,mod=0,bb=0); mx=dict(s); big=set(); odd=set(); steps=[0]
    @C.CFUNCTYPE(None,C.c_uint32,P)
    def cb(pc,r):
        a=arr(r,64,"<u4")
        if pc==0x1ff93d8: s['w']+=int(a[2])+1
        elif pc==0x1ff9328:
            s['dl']+=1; b=int(a[1]); s['dlw']+=b//4
            if b<0x100: s['small']+=1; s['w']+=b//4
            else: s['w']+=3
            if not 0x02000000<=int(a[0])<0x02400000: odd.add((hex(int(a[0])),b,hex(int(a[14]))))
        elif pc==0x2029174: s['mod']+=1
        elif pc in(0x1ffbc5c,0x1ffbee0): s['bb']+=1; s['w']+=40
        else:
            steps[0]+=1
            for k in s: mx[k]=max(mx[k],s[k]); s[k]=0
    exec_off(); exec_on(0x1ff93d8,0x1ff9328,0x2029174,0x1ffbc5c,0x1ffbee0,0x202683c); L.wm_cb(C.cast(cb,P)); m._cb=cb
    for i in range(n):
        k,t=inp(i) if inp else (0,None); m.f(k,t)
    print(st,n,'frames',steps[0],'steps max',mx,'odd',list(odd)[:6])
    L.wm_cb(None); return m
def swipe(i):
    return 0,((128,max(165-(i-20)*8,5)) if 20<=i<36 else None)
if __name__=="__main__":
    st=sys.argv[1]; run(st,int(sys.argv[2]),swipe if st=="throw" else None)
