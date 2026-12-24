import os; os.environ["WM"]=os.path.dirname(os.path.abspath(__file__))+"/hw/b/libwm.dylib"
from wm import *
import sys
C2=S+"/repo/games/spongebob120/codes.txt"
L.wm_wide.argtypes=[P,C.c_int]; L.wm_wide.restype=None
st=sys.argv[1]; ims=[]
for cd in ("heap.txt",C2):
    m=M(*((1,4) if cd=="heap.txt" else (2,4)),st,cd); L.wm_wide(m.p,342); r=2 if cd==C2 else 1
    for ks,n in ((0,30),("RIGHT",40),("UP",60),("LEFT",60),("DOWN",50)):
        m.f(ks,None,n*r); ims.append(m.scr())
sheet(ims,f"o/w_{st}.png",5)
