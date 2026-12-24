from wm import *
import sys
R=int(sys.argv[2]) if len(sys.argv)>2 else 1; A=int(sys.argv[3]) if len(sys.argv)>3 else 1
m=M(R,A); m.load(sys.argv[1]); keys=sys.argv[4] if len(sys.argv)>4 else "RIGHT"
buf=np.zeros(200,"<i4"); prev=None; ch=["",""]; xs=[]; L0=m.lag()
for i in range(120*1):
    m.f(keys); s=m.scr()
    if prev is not None:
        for j in(0,1): ch[j]+="#" if (s[j]!=prev[j]).any() else "."
    prev=s; L.wm_regs2d(m.p,buf.ctypes.data)
    xs.append([hex(int(buf[0])&0xffffffff)]+[int(x)for x in buf[5:13]]); 
print(ch[0]);print(ch[1]); print("lag",m.lag()-L0, "refresh",m.now)
for x in xs[60:72]: print(*x)
print([hex(int(x)&0xffffffff) for x in buf[:35]])
