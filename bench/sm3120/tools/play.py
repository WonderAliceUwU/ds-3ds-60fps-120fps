"""play.py state script n: gameplay pictures, old 120 codes against new ones, bit by bit"""
from lib import *
import sys
def run(c,st,sc,n):
    m=M(0,4,st,c); m.f(0,None,8); H=[]; hz=[]
    for q,t in seq(sc,n):
        t1=m.t+1/59.8261
        while m.t<t1-1e-4: m.f(q,t); H.append(hash(m.scr().tobytes())); hz.append(m.now)
    return H,hz,m.r(S_),m.r(0x0225B570)
st,sc,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); a=run(S+'/old120.txt',st,sc,n); b=run(C_,st,sc,n)
print(st,'pictures',len(a[0]),len(b[0]),'different',sum(x!=y for x,y in zip(a[0],b[0])),'at 120',a[1].count(2),b[1].count(2),'steps',a[2],b[2],'x',a[3],b[3])
