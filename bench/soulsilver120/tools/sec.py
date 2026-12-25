"""sec.py state keys secs [from]: different pictures (upper screen) by half second: original, before, now; which half seconds are at 120"""
from go import *
st,ks,secs=sys.argv[1],sys.argv[2],float(sys.argv[3])
for n,cf,c in (("orig",(1,4),None),("before",(2,4),S+"/c0.txt"),("now",(2,4),CODES)):
    R,PG,m=run(cf,st,ks,secs,c); w=30*cf[0]; d=[int((a[3][0]!=b[3][0]).any()) for a,b in zip(R,R[1:])]; print("%-7s"%n,[sum(d[i:i+w]) for i in range(0,len(d),w)],"late",m.r(lab["D"]+48) if c else "")
