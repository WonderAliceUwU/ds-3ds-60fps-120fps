from wm import *
import sys
CODES=S+"/repo/games/spongebob120/codes.txt"
def run(ref,arm,cd,at,on,st,key,tp,n):
    m=M(ref,arm,None,cd); m.load(st); m.f(0,None,40*ref); out=[]
    for i in range(n):
        h=on and i>=at; m.f(key if h else 0,tp if h else None); out.append(m.scr())
    return out
st,key,tp=sys.argv[1],sys.argv[2],None
if key.startswith("T"): tp=tuple(int(x) for x in key[1:].split(",")); key="0"
kk=k(key) if key!="0" else 0
for nm,ref,arm,cd in(("original 60",1,2,"heap.txt"),("codes 120",2,4,CODES)):
    n=22*ref; a=run(ref,arm,cd,0,0,st,kk,tp,n); r=[]
    for at in range(4*ref,4*ref+2*ref):
        b=run(ref,arm,cd,at,1,st,kk,tp,n)
        d=[i for i in range(n) if (a[i]!=b[i]).any()]; r.append((d[0]-at+1)*1000/60/ref if d else None)
    q=[x for x in r if x is not None]; print(st,sys.argv[2],nm,[x and round(x,1) for x in r],"mean",round(sum(q)/len(q),1) if q else None)
