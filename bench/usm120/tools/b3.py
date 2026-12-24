import sys; sys.path.insert(0,'out'); from io_ import *
from b2j import J
from concurrent.futures import ThreadPoolExecutor as T
def go(a):
    s,sec,k=J['lev']; return a,rec('lv'+a,9,'--state-in',h.state(s),'--keys',k,arm9=a)
with T(2) as p:
    for a,d in p.map(go,('2','4')): print('#### x',a); summary(d)
