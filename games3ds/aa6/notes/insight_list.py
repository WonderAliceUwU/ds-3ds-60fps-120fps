"""The list of revised insights (uSpiritAssertionChangeGUI), forced open: when do its rows and its marker arrive? Original, patch and
120 without the patch.

    python games3ds/aa6/notes/insight_list.py ROW     needs the state out/aa6/k/assertion.st.xz (mkat.py)

The object's address is that of the state. Prints (VBlank, state function, step, +0x48c, places of the row and the marker, height)."""
import os
import sys

sys.path.insert(0, "games3ds/aa6/notes")
from aa6 import *
import aa6
ROW=int(sys.argv[1])
def one(fps,ips):
    aa6.IPS=ips
    g=AA6(f"asr{fps}{os.getpid()}",fps=fps);g.load("out/aa6/k/assertion.st.xz",fps)
    o=0x867F2C0; last=None; t=0;n=0;path=0;seen=[]
    print([g.read(o+0x278+66*i,"u8") for i in range(8)]); g.write(o+0x278,0,1); g.write(o+0x278+66,0,1); g.write(o+0x278+66*ROW,2,1)
    out=[]
    for v in range(620):
        g.go(1)
        fn=g.read(o+0x21c);st=g.read(o+4);k=(hex(fn),st,g.read(o+0x48c))
        if k!=last:
            out.append((v,)+k+(round(g.read(o+0x208,'f32'),2),round(g.read(o+0x20c,'f32'),2),round(g.read(g.read(o+0x4bc)+0x9c,'f32'),1))); last=k
    print(fps,ips and 'patch',*out,sep="\n  ",flush=True)
P=[]
for a in ((30,""),(120,aa6.IPS),(120,"none")):
    p=os.fork()
    if not p:
        one(*a);os._exit(0)
for _ in range(3): os.wait()
