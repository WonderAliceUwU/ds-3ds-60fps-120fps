# sh2.py STATE N OUT KEYS: N pictures in a row at 120 as a sheet
from exact import *
m=M(2,4,state=sys.argv[1],codes=CO); q=k(sys.argv[4]) if len(sys.argv)>4 else 0; m.f(q,n=80); o=[]
for i in range(int(sys.argv[2])): m.f(q); o.append(m.scr())
sheet(o,sys.argv[3],6)
