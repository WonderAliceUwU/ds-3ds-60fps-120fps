# a lit picture between two dark ones (either screen), original against codes, along random play from a state
import sys;sys.path.insert(0,'tools')
from bench120 import *
S='<temp>/'
class A: arm9=4;codes=None;secs=60
g=Game('mkds120'); st,seed=sys.argv[1],int(sys.argv[2]); seq=chance(seed,5400) if seed else script("_*20 A*6 _*120 A*6 _*300 A*6 _*180 A*6 _*900 START*6 _*60 DOWN*6 _*20 DOWN*6 _*20 A*6 _*300")
for n,c in (('orig',False),('old',S+'old.txt'),('new',None)):
    A.codes=c or None; m=machine(g,n!='orig',st,A); r=m.cfg[0]; L_=[]
    for y in play(m,seq):
        q=y.screens(); L_.append([float((wm.rgb(q[s][::8,::8])).mean()) for s in(0,1)])
    L_=np.array(L_); out=[]
    for s in(0,1):
        for i in range(2,len(L_)-2):
            a,b,c_=L_[i-1:i+2,s]
            if (b-a>4 and b-c_>4) or (a-b>4 and c_-b>4): out.append((round(i/r/60,2),s,round(a),round(b),round(c_)))
    print(st,seed,n,out[:8],len(out))
