"""drag.py ref a9 codes : drag of the POW, start (ms after the item is born) x duration -> result"""
import sys; from pow import *
cfg=(int(sys.argv[1]),int(sys.argv[2])); codes=sys.argv[3]
def go(s,D,x1=190):
    m=M(*cfg,'powA',None if codes=='-' else codes); b=None
    while m.t<6:
        q=items(m)
        if q and b is None: b=m.t
        if q and q[0][2] in(0,1): return q[0][2],round(m.t-b,2)
        t=m.t-(b if b is not None else 1e9); tc=None
        if s<=t<s+D+.1: tc=(int(79+(x1-79)*min(1,(t-s)/D)),97)
        m.f(0,tc)
    return 9,0
print(sys.argv[1:]); 
Ds=(1.0,1.1,1.2,1.3,1.4,1.5,1.6,1.8,2.0)
print('      '+' '.join('%5.1f'%d for d in Ds))
for s in (.5,.55,.6,.65,.7,.75,.8,.84):
    print('%.2f  '%s+' '.join('%5s'%('OK' if (r:=go(s,D))[0]==0 else '%.2f'%r[1]) for D in Ds))
