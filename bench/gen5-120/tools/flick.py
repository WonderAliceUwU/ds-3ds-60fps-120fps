# do consecutive 120 Hz pictures move evenly? mean difference to the previous picture, title
from ab import *
c=codefile(); m,b=run("title120",[(0,None,60)],int(sys.argv[1]) if len(sys.argv)>1 else 4,c,2,20)
g=[(x[1]>>8&255).astype(int) for x in b]
print([round(float(np.abs(p-q).mean()),2) for p,q in zip(g[60:],g[61:])][:40])
print("turns",m.r(0x023CE018),"A",m.r(0x023CE014))
