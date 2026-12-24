from tour import *
for n in ("map","box","name","shop","entry"):
    st,seq=SC[n]; m=M(1,1,st); bad=0; t=0
    for k_,tc,s in seq:
        m.f(k_,tc,s); bad+=bool(m.ram[0x3C4000:0x3E0000].any()); t+=1
    print(G,n,"samples",t,"not zero",bad,flush=True)
