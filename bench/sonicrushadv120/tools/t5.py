# variants of the codes: which one makes the real pictures equal? t5.py state variant
import sys,os
st,v=sys.argv[1:3]; sys.argv=["x"]
exec(open("sra/t2.py").read().split("if __name__")[0]); N=240
SITE={"model":0x2083C94,"trail":0x2030A3C,"draw":0x208067C}
L0=open(CO).read().split("\n")
if v in SITE: L0=[l for l in L0 if not l.startswith("%08X "%SITE[v])]
open("sra/v_%s.txt"%v,"w").write("\n".join(L0))
h={}; o,_=run(st,None); p,_=run(st,"sra/v_%s.txt"%v,4,h)
d={i:int((o[i]!=p[i]).sum()) for i in o if i in p and i>2}
b=[i for i in d if d[i]]; print(st,v,"different",len(b),b[:12],[d[i] for i in b[:12]])
