import sys; A=sys.argv[1:]; sys.argv[1:]=[]
from glb import *
n,i0=A[0],int(A[1]); st,seq=SC[n]; b=go(st,seq,c,2,0); o=go(st,seq,None,1,0)
g=[z[1] for z in b[i0-4:i0+12]]
def d(p,q): return round(100*float((np.abs((p>>8&255).astype(int)-(q>>8&255).astype(int))>24).mean()),1)
print("120:",[d(p,q) for p,q in zip(g,g[1:])]); k=[z[1] for z in o[i0//2-8:i0//2+14]]; print("orig:",[d(p,q) for p,q in zip(k,k[1:])])
sheet([[z] for z in g]+[[z] for z in k[4:20]],"see_%s.png"%G,8)
