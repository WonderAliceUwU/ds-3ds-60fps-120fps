import sys; sys.path.insert(0,'out'); import os; os.environ['ST']='str55'
from w6 import *
t=h.host('ctl',.05,'--state-in',h.state(st),'--watch',h.STEPS); first=int(next(l for l in t.splitlines() if l.startswith('W ')).split()[3])
J=[(250,None,'2'),(250,None,'4'),(250,None,'1'),(320,None,'2'),(320,None,'4'),(320,'out/new.txt','2')]
with T(4) as p: r=list(p.map(lambda j:S.heap(st,VV['r1'],first,*j),J))
print('orig 250: x4 vs x2',(r[0]!=r[1]).sum(),'x1 vs x2',(r[0]!=r[2]).sum(),'320 orig x4 vs x2',(r[3]!=r[4]).sum(),'new x2',(r[3]!=r[5]).sum())
