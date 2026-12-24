import sys; av=int(sys.argv[1]); sys.argv=["x"]; 
src=open("jump.py").read().split("if len(sys.argv)<2")[0]; exec(src); room=next(t for t in T if "Shady" in t[1])
sys.argv=["x","town","4","370"]; exec(open("mk.py").read().split("sm=lambda")[0])
m=M(1,2,"town","heap.txt"); m.w(room[0]+4,T[av][2]); m.w(room[0]+8,T[av][3])
for ks,t in K:
    l=m.r(0x217116C); c=0
    while m.r(0x217116C)==l and c<60:
        m.f(ks,t); c+=1
        if c==20: exec_on(0x2043214)
    if c>=60: break
e=m.events(); print(len(e)); print([[hex(x) for x in (q["pc"],q["lr"],q["r0"],q["r1"],q["r2"])] for q in e[-3:]])
