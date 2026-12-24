"""align.py state script : like state.py, but for scripts with loads: every original step's objects are looked for among the
codes' steps near it, in order; prints the runs of equal offset and the steps with no equal"""
from state import *
s,sc=sys.argv[1:3]; a=rec(1,s,sc,None); b=rec(2,s,sc,C_)
eq=lambda x,y:x.keys()==y.keys() and all(len(x[k_])==len(y[k_]) and (x[k_]==y[k_]).all() for k_ in x)
runs=[];none=[];o=None
for i in range(len(a)):
    c=[d for d in ([o] if o is not None else [])+list(range(-5,6)) if 0<=i+d<len(b) and eq(a[i],b[i+d])]
    if not c: none.append(i); continue
    if c[0]!=o: o=c[0]; runs.append((i,o))
print(s,'steps',len(a),len(b),'offsets (from step, offset)',runs,'no equal',none[:20],len(none))
