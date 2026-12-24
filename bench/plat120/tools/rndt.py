"""rndt.py seeds...: random touches (and some keys) in each menu; count of touches the game saw, and the end, against the original"""
from lk import *; import random
def run(st,cf,seed,secs,co,mode):
    m=M(*cf,st,S+"/c.txt" if co else None); r=random.Random(seed*77+hash_(st)); keys=[]; t=.3
    while t<secs:
        x="%d,%d"%(r.randrange(4,252),r.randrange(4,188)) if mode=="t" or r.random()<.6 else r.choice(["A","B","UP","DOWN","LEFT","RIGHT"])
        keys.append(f"{t:.2f}:{x}:.12"); t+=r.choice([.4,.6,.9])
    g=keyfn(" ".join(keys)); exec_on(0x02000DF8); n=0; last=0; pos=[]
    while m.t<secs:
        m.f(*g(m.t)); 
        for e in m.events():
            v=m.rh(0x021BF67C+0x62)
            if v and not last: n+=1; pos.append(m.r(0x021BF67C+0x5C))
            last=v
    exec_off(); m.f(n=60*cf[0]); return m,n,pos,len(keys)
def hash_(s): return sum(map(ord,s))
if __name__=="__main__":
    lab={l.split()[1]:int(l.split()[0],16) for l in open("labels")}
    for st in ("bag","party","card","opt","dex","summ","badges8","twinleaf","bm0"):
        for sd in map(int,sys.argv[1:]):
            a,na,pa,k_=run(st,(1,4),sd,8,0,"t"); b,nb,pb,_=run(st,(2,4),sd,8,1,"t"); sa=a.scr(); d=1<<30
            for i in range(120): b.f(); d=min(d,int((b.scr()!=sa).sum())) 
            print(st,sd,"touches",k_,"seen",na,nb,"same places",sum(x==y for x,y in zip(pa,pb)),"end: pixels different",d,"late",b.r(lab["D"]+48),flush=True)
