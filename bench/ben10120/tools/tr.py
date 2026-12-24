# tr.py STATE KEYS: writes of translate/loadmatrix commands of one step with the camera, original values by picture
from wm import *
import sys
CO=S+"/../../../games/ben10120/codes.txt"
m=M(2,4,state=sys.argv[1],codes=CO); q=k(sys.argv[2]); m.f(q,n=61)
mem_on(0x04000440,0x04000474,1); m.f(q); m.events(); 
for j in range(2):
    m.f(q); e=m.events(); print("frame",j,"MODE",m.r(0x23c4408),"cam",hex(m.r(0x21d8b0c)),hex(m.r(0x21d8b18)))
    i=0;c=0
    while i<len(e):
        a=int(e['addr'][i]); 
        if a in(0x4000470,0x4000460,0x4000458,0x400045c,0x4000454):
            v=[]; j0=i
            while i<len(e) and int(e['addr'][i])==a and e['pc'][i]-e['pc'][j0]<64: v.append(int(np.int32(e['val'][i]))); i+=1
            if c<14: print("  l",e['line'][j0],hex(a),hex(e['pc'][j0]),hex(e['lr'][j0]),v[-4:] if len(v)>4 else v)
            c+=1
        else: i+=1
