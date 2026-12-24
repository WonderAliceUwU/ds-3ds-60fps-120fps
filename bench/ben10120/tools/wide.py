# wide.py: the emulator's own widescreen (3D 342 wide, 2D 256 in the middle): 3D squeezed into 256 by the core, put back 342 wide with the 2D in the middle
from exact import *
L.wm_view.argtypes=[C.c_void_p,C.c_int]; out=[]
for st in("n2","b1_3","b2_5","b2_2","title","map"):
    m=M(2,4,state=st,codes=CO); m.f(k("RIGHT"),n=60); m.save("w_tmp"); r=[]
    for w in(256,342):
        q=M(2,4,state="w_tmp",codes=CO); L.wm_view(q.p,w); q.f(k("RIGHT"),n=12); r.append(q.scr())
    out.append(np.concatenate(r)) if 0 else out.append(np.concatenate([r[0][0],r[1][0],r[0][1],r[1][1]]))
a=np.concatenate(out,1); from PIL import Image
Image.fromarray(np.stack([a>>16&255,a>>8&255,a&255],-1).astype("u1")).save(S+"/o/wide.png")
