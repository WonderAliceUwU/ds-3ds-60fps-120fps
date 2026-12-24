import sys; from pic import *; from routes import *
p=pic(*R[sys.argv[1]],os.environ.get("V","120")); t=p["t"]; T=int(t[-1])+1
for s in (0,1): print(s,[int(((p["h"][1:,s]!=p["h"][:-1,s])&(t[1:]>=i)&(t[1:]<i+1)).sum()) for i in range(T)])
