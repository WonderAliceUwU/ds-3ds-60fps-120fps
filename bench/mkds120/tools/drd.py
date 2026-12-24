import sys,os; sys.path.insert(0,"games/mkds120/notes")
from own import *; from scenes import *
def go(c):
    host("original",24,"--state-in",state(c if c in MODES else "gp "+c),"--keysfile",f"{S}keys_{c}.txt","--dbg","02062284,0203A37C","--dbgout",f"{S}d_{c}.txt","--dump","23.9","--out",f"{S}d_{c}",env={"NULL3D":"1"})
    os.replace(f"{S}d_{c}_023.9.ram",f"{S}d_{c}.ram")
each(go,sys.argv[1:],4)
