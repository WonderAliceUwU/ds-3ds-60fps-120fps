from wm import *
import sys
st,keys,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); R=int(sys.argv[4]) if len(sys.argv)>4 else 2; A=int(sys.argv[5]) if len(sys.argv)>5 else 4
m=M(R,A,state=st,codes=S+"/../../../games/ben10120/codes.txt")
ims=[];prev=None;ch="";h=0
for i in range(n):
    m.f(keys); s=m.scr()
    if prev is not None: ch+="#" if (s[0]!=prev[0]).any() else "."
    prev=s
    if i>=n-8: ims.append(s)
print("refresh",m.now,"flag",hex(m.r(0x02000e0c)),"fields",[hex(m.r(0x23c4400+4*i)) for i in range(16)]); print(ch[-120:])
sheet(ims,S+"/o/try.png",8)
