# geometry port writes made during a recorded step by anyone but the caves
exec(open("sra/t2.py").read().split("if __name__")[0]); import collections
for st in sys.argv[1:]:
    C_=collections.Counter()
    for seed in(1,2):
        SEED=seed; K=keys(seed)
        m=SM(st,refresh=0,codes=CO); c0=m.r(CNT); n=0; m.f(0,n=4); L.wm_evclr(); mem_on(0x4000400,0x4000600,1)
        while n<200:
            m.f(K[n]); n=m.r(CNT)-c0; e=m.events()
            pc=e["pc"][(e["pc"]<0x23b0000)]; 
            for x,k_ in zip(*np.unique(pc,return_counts=True)): C_[int(x)]+=int(k_)
        mem_off()
    print(st,{hex(a):v for a,v in sorted(C_.items()) if not 0x20e1900<=a<0x20e1b40},flush=True)
