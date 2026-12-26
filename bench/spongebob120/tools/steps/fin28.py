# final codes, everything automatic: 28 areas, 8 s of random play each; and doors taken from the state before one
import sys; sys.path.insert(0,"bench/spongebob120/tools/steps"); from st import *; import random
for st in sys.argv[1:]:
    mm=M("spongebob120",refresh=0,arm9=0,sav="",state="n6"+st if SIX else st,codes=CODES); R=random.Random(9); s=0; last=0; seen=set(); low=999; k="_"; w=0
    for t in range(480):
        if t%25==0: k=R.choice(["RIGHT","LEFT","RIGHT+B","LEFT+B","UP","DOWN","Y","A","B"])
        for _ in range(2 if mm.now==2 else 1): mm.f(k,n=1); c=mm.r(0x217116C); s+=c!=last; w+=c!=last; last=c; seen.add(hash(mm.screens().tobytes()))
        if t%60==59: low=min(low,w); w=0
    print(st.ljust(24),f"{s/8:.0f} steps {len(seen)/8:.0f} pictures, worst second {low}",flush=True)
