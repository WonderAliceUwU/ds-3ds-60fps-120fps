import sys; A=sys.argv[1:]; sys.argv[1:]=[]
from glb import *
n=A[0]; st,seq=SC[n]; b=go(st,seq,c,2,0); ims=[]
for a in A[1:]:
    i,s=(int(v) for v in a.split(",")); 
    ims+=[[b[j][s]] for j in range(i-3,i+5)]
    q=[z[s] for z in b[i-3:i+5]]; print(a,[int((x!=y).sum()) for x,y in zip(q,q[1:])],"tasks")
    d=np.nonzero(b[i][s]!=b[i-1][s]); print("  box",d[1].min(),d[0].min(),d[1].max(),d[0].max())
sheet(ims,"see_%s.png"%G,8)
