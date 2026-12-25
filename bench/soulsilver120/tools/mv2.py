"""mv2.py state keys secs ...: events: share of refreshes with a new picture, original's rate, unevenness, whether the end is the same"""
from go import *
A=sys.argv[1:]
for i in range(0,len(A),3):
    st,ks,secs=A[i],A[i+1],float(A[i+2]); r=[]
    for cf,c in (((1,4),None),((2,4),S+"/c0.txt"),((2,4),CODES)):
        R,PG,m=run(cf,st,ks,secs,c); d=[int((a[3][0]!=b[3][0]).any()) for a,b in zip(R,R[1:])]; w=cf[0]*15
        ob=[m.r(0x22a2050+0x12c*k_+q) for k_ in range(16) for q in (0x70,0x74,0x78)]
        r.append((sum(d),4*max(sum(d[j:j+w]) for j in range(len(d)-w)),uneven(PG,3-cf[0]),ob,R[-1][3],np.mean([x[4] for x in R])))
    print(os.path.basename(st),"different",[x[0] for x in r],"busiest quarter/s",[x[1] for x in r],"uneven",[x[2] for x in r],"same places",r[0][3]==r[2][3],"last picture px",int((r[0][4]!=r[2][4]).sum()),"in event %.0f%%"%(100*r[2][5]),flush=True)
