"""sweep.py i n files...: one-refresh flashes on both screens in 4 s of walking about, codes; the original's count too"""
from go import *
i0,n=int(sys.argv[1]),int(sys.argv[2]); K="0.3:DOWN:.6 1:LEFT:.6 1.7:UP:.6 2.4:RIGHT:.6 3:A:.1"
def fl(R,s,step):
    G=[(r[3][s]>>8&255).astype("i2") for r in R[::step]]; o=[]
    for i in range(1,len(G)-1):
        a=(abs(G[i]-G[i-1])>24).sum(); b=(abs(G[i]-G[i+1])>24).sum()
        if min(a,b)>60 and (abs(G[i-1]-G[i+1])>24).sum()<min(a,b)*.4: o.append(i)
    return o
for j,f in enumerate(sys.argv[3:]):
    if j%n!=i0: continue
    try: R,PG,m=run((2,4),f,K,4,CODES)
    except AssertionError: continue
    q=[fl(R,0,1),fl(R,1,1)]
    if len(q[0])+len(q[1])>1:
        O,_,_=run((1,4),f,K,4,None); w=[fl(O,0,1),fl(O,1,1)]; print(os.path.basename(f),"codes",[len(x) for x in q],[round(R[x[0]][0],2) if x else None for x in q],"original",[len(x) for x in w],flush=True)
print("done",i0)
