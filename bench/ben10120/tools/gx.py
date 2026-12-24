from wm import *
import sys
m=M(1,1); m.load(sys.argv[1]); m.f(sys.argv[2],n=int(sys.argv[3]))
mem_on(0x04000400,0x04000600,1); m.f(sys.argv[2]); m.events(); m.f(sys.argv[2]); e=m.events()
last=None
for x in e:
    if 0x20e2600<=x['pc']<0x20e2700: continue
    kk=(hex(x['pc']),hex(x['lr'])) if x['addr']<0x4000440 else (hex(x['pc']),hex(x['lr']),hex(x['addr']))
    if kk!=last:
        if last: print(*last,len(v),*v[:14])
        last=kk; v=[]
    v.append(f"{x['val']:x}")
print(*last,len(v),*v[:14])
