#!/bin/sh
# function that holds each address
cd <repo>
out/ben10120/t/py - "$@" <<'Q'
import sys,os,bisect
f=sorted(int(x[:-2],16) for x in os.listdir('out/ben10ram/ghidra/fn'))
for a in sys.argv[1:]: print(a,'%08X'%f[bisect.bisect_right(f,int(a,16))-1])
Q
