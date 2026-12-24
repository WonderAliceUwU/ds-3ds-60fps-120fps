"""tour.py state script n every codes(o|c) name [save]: contact sheet, and per slice: new pictures up/low, pictures at 120"""
from lib import *
import sys
st,sc,n,ev,cod,name=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]=='c',sys.argv[6]
m=M(0 if cod else 1,4,None if st=='-' else st,C_ if cod else None); ims=[];p=None;ch=[0,0];hz=0;out=[]
for i,(q,t) in enumerate(seq(sc,n)):
    t1=m.t+1/59.8261
    while m.t<t1-1e-4:
        m.f(q,t); a=m.scr(); hz+=m.now==2
        if p is not None: ch=[ch[e]+int((a[e]!=p[e]).any()) for e in(0,1)]
        p=a
    if i%ev==ev-1: ims.append(p); out.append((i+1,*ch,hz)); ch=[0,0];hz=0
sheet(ims,f'o/tour_{name}.png',8); print(*out,sep=' ')
if len(sys.argv)>7: m.save(sys.argv[7])
