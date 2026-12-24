import sys; sys.path.insert(0,'out')
from g import host
from concurrent.futures import ThreadPoolExecutor as T
C="<repo>/out/c.txt"
def go(jobs):
    def f(j):
        n,st,secs,keys=j[:4]; sh=",".join(f"{0.6+(secs-0.8)*i/23:.2f}" for i in range(24))
        o={"in":st,"codes":C,"r":"0","a":"4"}
        if len(j)>4:o["out"]=j[4]
        return n,host(n,secs,keys,sh,**o)[-420:-200]
    with T(4) as p:
        for r in p.map(f,jobs): print(r)
