from wm import *
import sys
CO=S+"/../../../games/ben10120/codes.txt"
m=M(2,4,state=sys.argv[1],codes=CO); q=k(sys.argv[2]); ob=int(sys.argv[3],16)
for i in range(6):
    m.f(q,n=2 if i else 60); w=m.ram.view('<u4')[(0x3c4400)//4:]
    for j in range(512):
        e=w[0x100+j*8:0x108+j*8]
        if e[0]==ob: print("step",m.r(0x23c440c),"node",j,[hex(x) for x in e],"cut",m.r(0x23c441c),"camd",hex(m.r(0x23c4420)),"back",hex(m.r(0x23c4428)))
