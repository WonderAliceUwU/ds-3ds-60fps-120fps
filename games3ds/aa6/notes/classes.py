"""Class -> vtable, from the getDTI method (slot 4) of each vtable. Run it once: writes out/aa6/classes.json, {name: [MtDTI, vtable,
[methods]]}, which speeds.py, series.py, states.py and places.py read. Needs out/aa6/title.st (state on the title) and code.bin."""
import sys,struct,json,numpy as np;sys.path.insert(0,"games3ds/aa6/notes")
from aa6 import *
g=AA6("cls");g.load("out/aa6/title.st");T=g.types();g.close()
c=open("out/aa6/code.bin","rb").read();w=np.frombuffer(c,"<u4");B=0x100000
dt={v:k for k,v in T.items()}
get={}
for i in np.flatnonzero(w[:(0x5DB0C4-B)//4-2]==0xE12FFF1E):
    i=int(i);p=int(w[i-1])
    if p&0xFFFFF000==0xE59F0000:
        t=(p&0xFFF)//4+i-1+2
        if t<len(w) and int(w[t]) in dt: get[(i-1)*4+B]=dt[int(w[t])]
out={}
ro=w[(0x5DC000-B)//4:(0x650000-B)//4]
for i,x in enumerate(ro):
    if int(x) in get:
        vt=0x5DC000+4*(i-4); s=[]
        k=(vt-B)//4
        for j in range(60):
            v=int(w[k+j])
            if j>5 and not(0x100000<=v<0x5DB0C4 and v%4==0): 
                if j>12: break
            s.append(v)
        out.setdefault(get[int(x)],[T[get[int(x)]],vt,s])
json.dump(out,open("out/aa6/classes.json","w"))
print(len(T),len(get),len(out)); print({k:hex(v[1]) for k,v in list(out.items())[:5]})
