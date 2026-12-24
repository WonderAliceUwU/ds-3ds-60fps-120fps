from wm import *
import sys
# lat.py : from a touch (put down between two pictures) to the first picture that changes because of it. Runs with and without the touch.
def run(ref,arm,codes,at,touch,st,tp,n=30):
    m=M(ref,arm,st,codes); m.f(n=60*ref); out=[]
    for i in range(n):
        on=touch and i>=at; m.f(0,tp if on else None); out.append(m.scr())
    return out
for st,tp in(('h_t2',(128,150)),('h_city',(200,150)),('h_turn',(238,48))):
    for nm,ref,arm,cd in(('original 60',1,1,'heap.txt'),('codes 120',2,4,CODES)):
        r=[]
        for at in range(4,4+2*ref):
            a=run(ref,arm,cd,at,0,st,tp); b=run(ref,arm,cd,at,1,st,tp)
            d=[i for i in range(len(a)) if (a[i]!=b[i]).any()]; r.append((d[0]-at+1) if d else None)
        print(st,nm,'refreshes to the first change',r,'ms',[None if x is None else round(x*1000/60/ref,1) for x in r])
