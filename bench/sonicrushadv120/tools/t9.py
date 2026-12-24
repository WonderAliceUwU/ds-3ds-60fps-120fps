exec(open("sra/t2.py").read().split("if __name__")[0]); K=keys(SEED)
for c in(None,CO):
    m=SM("z29",refresh=0 if c else 1,codes=c); c0=m.r(CNT); n=0; print("ours" if c else "orig")
    while n<131: m.f(K[n]); n=m.r(CNT)-c0
    # who writes those words, and where they come from: also as data in memory
    mem_on(0x2000000,0x2400000,1); mem_on(0x4000400,0x4000600,1); L.wm_evclr(); m.f(K[n]); m.f(K[n]); ev=m.events(); mem_off()
    S_=[(i,e) for i,e in enumerate(ev) if e["val"]==0x151110]
    for i,e in S_[:4]:
        for q in ev[max(0,i-2):i+5]: print("  ",hex(q["pc"]),hex(q["lr"]),hex(q["addr"]),hex(q["val"]),"sp",hex(q["sp"]))
        print()
