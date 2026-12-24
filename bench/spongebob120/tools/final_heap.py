from wm import *
import sys
# biggest blocks of the heap that hold only zeros or were never touched: fill is not possible, so compare two far moments
for st in sys.argv[1:]:
    m=M(1,2,st); r=m.ram.view('<u4'); z=(r==0); z[0x3C0000//4:]=False; z[:0x180000//4]=False
    d=np.diff(np.concatenate([[0],z.astype(int),[0]])); a=np.where(d==1)[0]; b=np.where(d==-1)[0]; q=np.argsort(a-b)[:3]
    print(st,[(hex(0x2000000+int(a[i])*4),int(b[i]-a[i])*4//1024) for i in q],"KB")
