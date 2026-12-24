"""spr.py state script j0 j1 element(hex) : a sprite's fields at every drawing"""
from half import *
s,sc,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); E=[int(x,16) for x in sys.argv[5:]]
lab=[int(l.split()[0],16) for l in os.popen(S+'/repo/.venv/bin/python '+S+'/repo/games/lyoko120/notes/build_codes.py --labels') if l.split()[1]=='ORIG'][0]
m=M(2,4,s,C_); m.f(0,None,4); j=0; import ctypes as C
def cb(*x):
    if a<=j<=b:
        for e in E:
            v=m.r(e+0x10); print(j,'half' if m.r(D+20) else 'real',hex(e),'img',hex(m.r(e+0x40)&0xffff),hex(m.r(e+0x44)&0xffff),'pos',np.int32(int(m.r(e+0x6c))-(int(m.r(e+0x6c))>>31<<32))/4096,'seq',hex(m.r(v+0x7c)),'frame',hex(m.r(v+0x64)),'t',hex(m.r(v+0xa8)),'sc',hex(m.r(v+0xa0)),'vis',m.r(e+0x14)&255)
f=C.CFUNCTYPE(None,C.c_uint32)(cb); exec_on(lab); L.wm_cb(f)
for ks,t in seq(s,sc):
    for i in range(2): m.f(ks,t); j+=1
    if j>b: break
