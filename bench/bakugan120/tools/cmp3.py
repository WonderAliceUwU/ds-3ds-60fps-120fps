import sys
A=sys.argv[:]; sys.argv=['cmp',A[1],A[2],A[3]]
from cmp import *
# cmp3.py state script steps: words that differ with the codes and never between the original at x1, x2, x4
N=int(A[3]); o=[run('heap.txt',1,k)[0] for k in(1,2,4)]
free=np.zeros(0x37E000//4,bool)
for i in range(N):
    q=[x[i].view('<u4') for x in o]; free|=(q[0]!=q[1])|(q[1]!=q[2])
del o[0]; del o[1]
b,kb,m=run(CODES,2,4); d={}
for i in range(N):
    for x in np.nonzero((o[0][i].view('<u4')!=b[i].view('<u4'))&~free)[0]: d.setdefault(int(x)*4+0x2000000,[]).append(i)
code=(0x2026c94,0x20290c0,0x2020ab4,0x2021128,0x20211b8,0x2021224,0x2021350,0x20253a4,0x202683c,0x2029174)
g=[(a,v) for a,v in d.items() if a not in code]; mus=sum(0x0228EDC0<=a<0x02297764 for a,_ in g); g=[(a,v) for a,v in g if not 0x0228EDC0<=a<0x02297764]; print('music buffer (left out):',mus)
print(A[1:],'steps',N,'pictures',kb,'timing words',int(free.sum()),'| only with the codes:',len(g))
for a,v in g[:20]:
    i=v[0]; print('   %08X first %d in %d steps  %08X %08X'%(a,i,len(v),o[0][i].view('<u4')[(a-0x2000000)//4],b[i].view('<u4')[(a-0x2000000)//4]))
