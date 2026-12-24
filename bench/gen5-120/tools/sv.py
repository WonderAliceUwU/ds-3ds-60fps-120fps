from tour import *
c=S+"/%s_all.txt"%G; seq=X+touch(60,140,120)+tap("A",200)+tap("A",1100)+tap("B",200)
_,a=run("field",seq,1,None,1,0); m,b=run("field",seq,2,c,2,0)
for s in(0,1):
    sb=set(z[s].tobytes() for z in b); print(G,"save: last picture of the original present",a[-1][s].tobytes() in sb)
def dur(x,r): 
    q=[z[1].tobytes() for z in x]; return [round(i/r) for i in range(1,len(q)) if q[i]!=q[i-1]][-1]
print("last change at step",dur(a,1),dur(b,2)); sheet(b[::len(b)//15],"see_%s.png"%G,16)
