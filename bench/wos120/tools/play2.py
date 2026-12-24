"""play2.py state script n: play, the codes before this stage against the new ones: upper screen picture by picture, G, hero x and y"""
from lib import *
import sys
def run(c,st,sc,n):
    m=M(0,4,st,c); H=[]; G_=[]; mm=0
    for q,t in seq(sc,n):
        t1=m.t+1/59.8261
        while m.t<t1-1e-4: m.f(q,t); H.append(hash(m.scr()[0].tobytes())); G_.append((m.r(0x0237069C),m.r(0x022A4EE4),m.r(0x022A4EE8))); mm+=m.now==2
    return H,G_,mm
st,sc,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); a=run(S+'/old120.txt',st,sc,n); b=run(C_,st,sc,n)
k_=min(len(a[0]),len(b[0])); print(st,sc[:40],'pictures',len(a[0]),len(b[0]),'upper different',sum(x!=y for x,y in zip(a[0],b[0])),'G/x/y different',sum(x!=y for x,y in zip(a[1],b[1])),'last',a[1][-1],b[1][-1],'at 120',a[2],b[2])
