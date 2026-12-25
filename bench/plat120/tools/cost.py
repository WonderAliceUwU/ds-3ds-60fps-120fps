"""events: late pictures, pictures not ready in time, steps, scanlines of one drawing, at ARM9 x4 x2 x1"""
from go import *
for st in ("st/ev_trainer_0","st/ev_climb_2","st/ev_slides_1","st/ev_odd5_2","r206","jubilife"):
    o=M(1,4,S+("/"+st if "/" in st else "/../"+st)+".mln"); 
    for a9 in (4,2,1):
        m=M(2,a9,S+("/"+st if "/" in st else "/../"+st)+".mln",CODES); g=keyfn("1:A:.1 2.2:A:.1 3.4:A:.1"); m.f(n=8); T=lab["T"]; c0=[m.r(T+4*k_) for k_ in range(17,21)]; s0=m.r(T); t0=m.t; exec_on(lab["field_again"]); exec_on(0x021D16E2); q=[]; hz=[]
        ok=0
        while m.t-t0<5:
            m.f(*g(m.t-t0)); hz.append(m.now)
        e=m.events(); a=None
        for x in e:
            if x["pc"]==lab["field_again"]: a=x["line"]
            elif a is not None: q.append((int(x["line"])-int(a))%263); a=None
        exec_off(); print(st,"x%d"%a9,"steps/s %.1f"%((m.r(T)-s0)/5),"drawn",[m.r(T+4*k_)-c for k_,c in zip(range(17,21),c0)],"late",m.r(lab["D"]+48),"lines of a picture max",max(q or [0]),"mean %.0f"%np.mean(q or [0]),"at 120 %.0f%%"%(100*np.mean([h==2 for h in hz])),flush=True)
