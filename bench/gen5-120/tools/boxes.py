from tour import *
import collections
for n in sys.argv[1:]:
    st,seq=SC[n]; _,b=run(st,seq,4,S+"/%s_all.txt"%G,2,0)
    for e in(0,1):
        C_=collections.Counter(); ex={}
        for i in range(2,len(b)-1):
            if (b[i][e]!=b[i+1][e]).any() and not (b[i][e]!=b[i-1][e]).any():
                ys,xs=np.nonzero(b[i][e]!=b[i+1][e]); k=(int(xs.min())//16*16,int(ys.min())//16*16,int(xs.max())//16*16+16,int(ys.max())//16*16+16); C_[k]+=1; ex.setdefault(k,[]).append(i)
        print(G,n,e,[(k,v,ex[k][:3]) for k,v in C_.most_common(6)],flush=True)
