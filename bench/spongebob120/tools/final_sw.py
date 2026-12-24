from wm import *
import sys
C=S+"/repo/games/spongebob120/codes.txt"; D=0x3C4000
# switch 120 -> 60 -> 120 inside one run, and states saved at one rate loaded at the other
d=lambda m:[int(x) for x in m.ram[D:D+68].view('<u4')][0:17]
def go(m,steps_f,lab):
    s0=m.r(0x217116C); a=m.scr(); new=0; sh=d(m)[14]
    for i in range(steps_f):
        m.f(k("RIGHT") if i//40%2 else k("LEFT")); b=m.scr(); new+=(a!=b).any(); a=b
    print(st,lab,"vblanks of game",m.r(0x217116C)-s0,"in",steps_f,"refreshes; new pictures",new,"in-between",d(m)[14]-sh,"hz",d(m)[0],"lag")
for st in sys.argv[1:]:
    m=M(2,4,st,C); go(m,240,"120"); m.cfg=(1,2); go(m,120,"now 60"); m.save(f"sw60_{st}"); m.cfg=(2,4); go(m,240,"back to 120"); m.save(f"sw120_{st}")
    n=M(1,2,f"sw120_{st}",C); go(n,120,"120 state at 60")
    n=M(2,4,f"sw60_{st}",C); go(n,240,"60 state at 120")
    n=M(1,2,f"sw60_{st}",None); go(n,120,"60 state, codes off")
    n=M(1,2,f"sw120_{st}",None); go(n,120,"120 state, codes off")
