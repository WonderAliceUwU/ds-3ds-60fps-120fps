# exact picture matches around slides of the character screen: missing runs with times
from pic import *; from routes import *
def runs(o,p,s=0):
    H={}
    for x in p: H.setdefault(int(x["st"]),set()).add(int(x["h"][s]))
    b=[i for i,x in enumerate(o) if not any(int(x["h"][s]) in H.get(int(x["st"])+d,()) for d in(-2,-1,0,1,2,3))]; r=[]
    for i in b:
        if r and i==r[-1][1]+1: r[-1][1]=i
        else: r.append([i,i])
    return [(round(float(o["t"][a]),2),round(float(o["t"][c]),2),c-a+1) for a,c in r]
J={"out by B":(M,"1 B .1"),"out by A":(M,"1 A .1"),"out and in":(M,"1 B .1, 3 A .1"),"class to char":(C,"1 A .1")}
VS=["original","120","original x1","120 auto"]
with ThreadPoolExecutor(4) as ex: Q=dict(zip([(n,v) for n in J for v in VS],ex.map(lambda a:pic(J[a[0]][0],J[a[0]][1],5,a[1]),[(n,v) for n in J for v in VS])))
for n in J:
    for v in VS[1:]: print(n,v,runs(Q[n,"original"],Q[n,v]),"steps",int(Q[n,"original"]["st"][-1]),int(Q[n,v]["st"][-1]))
