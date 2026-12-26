"""Open lower screens by writing their number (table in GAME.md).   ui.py STATE 16,18,... [save]   screenshots in out/aa4/ui*, states out/aa4/ui<number>.st"""
import sys; sys.path.insert(0,"games3ds/aa4/notes")
from aa4 import AA4
import os
st=sys.argv[1]; U=0x3E7704
g=AA4("ui"+st+sys.argv[2])
for k in sys.argv[2].split(","):
    g.load(f"out/aa4/{st}.st"); i=g.read(U+0xB45,"u8"); e=U+i*188
    b0=g.read_bytes(e,12).hex()
    if k!="-":
        v=[int(x) for x in k.split(".")]; g.write(e,v[0],1) ; [g.write(e+j,v[j] if j<len(v) else 0,1) for j in range(1,4)]
    try:
        g.go(8); s=[g.read_bytes(e,8).hex()]; g.go(60); s.append(g.read_bytes(U+g.read(U+0xB45,"u8")*188,8).hex()); g.shot(f"u{k}",2); (len(sys.argv)>3 and g.save_state(f"out/aa4/ui{v[0]}.st"))
        print("UI",st,k,"index",i,b0,s,flush=True)
    except Exception as x: print("UI",k,"stopped",x,flush=True); break
os._exit(0)
