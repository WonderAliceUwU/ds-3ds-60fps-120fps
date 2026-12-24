# wrs.py STATE ADDR STEPS: writers by step (pc lr val), original / x4 / 120
from exact import *
a=int(sys.argv[2],16); n=int(sys.argv[3])
for R,A,co in((1,1,None),(2,4,CO)):
    m=M(R,A,state=sys.argv[1],codes=co); mem_on(a,a+4,1); L.wm_evclr(); print("R",R)
    for i in range(n*R):
        m.f(0); 
        for x in m.events(): print("  f",i/R,"l",x['line'],hex(x['pc']),"lr",hex(x['lr']),hex(x['val']),"r0",hex(x['r0']),"r1",hex(x['r1']))
    mem_off()
