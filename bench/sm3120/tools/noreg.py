"""60 Hz display (REFRESH 1): the 120 codes must give the pictures of the 60 codes in the menus"""
from lib import *
import sys
st,sc,n=sys.argv[1],sys.argv[2],int(sys.argv[3])
def run(c,a9):
    m=M(1,a9,None if st=='-' else st,c); m.f(0,None,4); o=[]
    for q,t in seq(sc,n): m.f(q,t); o.append(hash(m.scr().tobytes()))
    return o,m.r(S_)
a=run(S+'/repo/games/sm3/codes.txt',2); b=run(C_,2); u=lambda x:[p for i,p in enumerate(x) if i==0 or x[i-1]!=p]
ua,ub=u(a[0]),u(b[0]); s=set(ub); print(st,sc[:36],'steps',a[1],b[1],'pictures',len(ua),len(ub),'of the 60 ones missing',sum(x not in s for x in ua))
