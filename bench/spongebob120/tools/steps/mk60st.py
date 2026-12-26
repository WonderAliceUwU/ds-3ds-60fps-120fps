# mk60st.py state...: from each state X, n6X with the 60 fps codes in memory and o6X with the original's, for SB60=1.
# X: a state of the original with 128 KB less of heap (tools/heap.txt), or un1-un4: saved with the 120 fps codes, first played
# for a moment at 60 Hz, where those codes give the physics back their step of 1/30
import sys; sys.path.insert(0,"bench/spongebob120/tools/steps"); from conv2 import *
for st in sys.argv[1:]:
    res,old,s=0x20000,"out/sb/v8old.txt",st
    if st.startswith("un"):
        mm=M("spongebob120",refresh=1,arm9=4,sav="",state=st,codes="games/spongebob120/codes.txt"); mm.f(0,n=16); s="tm"+st; mm.save(s); res,old=0x1000,"games/spongebob120/codes.txt"
    conv2(s,res,"games/spongebob60/codes.txt","n6"+st,old); conv2(s,res,"orig","o6"+st,old)
