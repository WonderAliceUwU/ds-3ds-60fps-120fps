"""gone.py state keys secs: pictures where something shows or goes for one refresh: far from both neighbours, which are near each other"""
from go import *
R,PG,m=run((2,4),sys.argv[1],sys.argv[2],float(sys.argv[3]),CODES); G=[(r[3][0]>>8&255).astype("i2") for r in R]; n=0
for i in range(1,len(G)-1):
    a=(abs(G[i]-G[i-1])>24).sum(); b=(abs(G[i]-G[i+1])>24).sum(); c=(abs(G[i-1]-G[i+1])>24).sum()
    if min(a,b)>150 and c<min(a,b)*.4: n+=1; print(i,round(R[i][0],2),a,b,c) if n<12 else 0
print(sys.argv[1],"one-refresh flashes",n,"of",len(G))
