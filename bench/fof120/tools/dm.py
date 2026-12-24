import sys; from wm import *
def go(c,hz):
    m=M(0 if c else 1,4 if c else 1,'extras',c); 
    while m.t<3.2: m.f('B' if .5<=m.t<.6 else 0)
    return m.ram.view('<u4').copy()
A=go(None,1);A2=go('base120.txt',4);B=go(sys.argv[1],4)
i=np.where((A==A2)&(A!=B))[0]; i=i[(i*4+0x2000000>=0x2100000)]
print(len(i)); 
g=np.split(i,np.where(np.diff(i)>8)[0]+1); print(len(g))
for q in g[:60]: print(hex(0x2000000+4*q[0]),len(q),[(hex(A[k]),hex(B[k])) for k in q[:4]])
