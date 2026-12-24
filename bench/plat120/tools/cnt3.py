"""cnt3.py state keys secs : counters of the engine"""
from lk import *
st,ks,secs=sys.argv[1],sys.argv[2],float(sys.argv[3]); lab={l.split()[1]:int(l.split()[0],16) for l in open("labels")}
m=M(2,4,st,S+"/c.txt"); g=keyfn(ks)
while m.t<secs: m.f(*g(m.t))
T=lab["T"]; D=lab["D"]; print("T",[m.r(T+4*i) for i in range(17)],"D",[m.r(D+4*i) for i in range(13)])
