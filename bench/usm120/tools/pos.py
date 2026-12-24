import sys; sys.path.insert(0,'out'); from io_ import *
from b2j import J
from concurrent.futures import ThreadPoolExecutor as T
W={'pau':[(1.0,1.45),(2.45,2.8)],'opt':[(6.7,7.0),(15.4,15.8),(16.0,16.5),(16.5,16.9),(22.6,22.9)]}
def go(a):
    n,c=a; s,sec,k=J[n]; e=max(w[1] for w in W[n])+.2
    return n,c,rec(f'po{n}{c}',e,*(['--state-in',h.state(s)] if s else []),'--keys',k,arm9='0' if c else '2',codes='out/new.txt' if c else None)
def xy(e):
    x=(e[...,0]>>16&511).astype(int); y=(e[...,0]&255).astype(int); return np.where(x>255,x-512,x),np.where(y>191,y-256,y)
