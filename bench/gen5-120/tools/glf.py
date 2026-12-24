# flashes: a picture unlike both neighbours while the neighbours are alike (120 codes; software and OpenGL)
import sys; NM=sys.argv[1:]; sys.argv[1:]=[]
from glb import *
def fl(p,s):
    g=[(z[s]>>8&255).astype(np.int16) for z in p]; o=[]
    for i in range(1,len(g)-1):
        n=(np.abs(g[i-1]-g[i+1])>24).mean(); m=min((np.abs(g[i]-g[i-1])>24).mean(),(np.abs(g[i]-g[i+1])>24).mean())
        if m>2*n+.01: o.append((i,round(100*m,1),round(100*n,1)))
    return o
for n in NM:
    st,seq=SC[n]; st="title120" if n=="title" else st
    for gl in(0,1):
        p=go(st,seq,c,2,gl); r=[fl(p,s) for s in(0,1)]; print(G,n,"scale "+GLS if gl else "software",*[(len(x),x[:5]) for x in r],flush=True)
