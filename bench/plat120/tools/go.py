"""go.py name state keys secs [name state keys secs ...]: overworld, original against codes. Player's path (position and jump offset), different
pictures in the busiest half second, how unevenly 3D things move (second difference of each texture's middle, px)"""
from lk import *
lab={l.split()[1]:int(l.split()[0],16) for l in open("labels")}

CODES=os.environ.get("CODES",S+"/c.txt")
def fsys(m):
    a=m.r(0x02101D20+0xC); return m.r(a+0x1C) if a and m.r(a+4)==0x0203CCCD else 0
def path(m):
    f=fsys(m); av=m.r(f+0x3C) if f else 0; ob=m.r(av+0x30) if av else 0
    return tuple(np.int32(np.uint32(m.r(ob+0x70+4*i)))/65536 for i in range(9)) if ob else (0.,)*9
def run(cf,st,ks,secs,c):
    m=M(*cf,st,c); g=keyfn(ks); R=[]; PG=[]; b=np.zeros((2048,5),"<i4")
    m.f(n=4*cf[0]); t0=m.t
    while m.t-t0<secs:
        m.f(*g(m.t-t0)); n=L.wm_polys(m.p,b.ctypes.data,2048); q=b[:n]; d={}
        for tx in np.unique(q[:,0]): 
            v=q[q[:,0]==tx]; d[int(tx)]=(len(v),v[:,3].mean()/256,v[:,4].mean()/256)
        R.append((m.t-t0,path(m),m.now,m.scr(),(m.r(fsys(m)+0x10) if fsys(m) else 1)!=0)); PG.append(d)
    return R,PG,m
def uneven(PG,k=1):
    a=[]
    for x,y,z in zip(PG,PG[k:],PG[2*k:]):
        for t in x:
            if t in y and t in z and x[t][0]==y[t][0]==z[t][0]:
                mv=max(abs(z[t][1]-x[t][1]),abs(z[t][2]-x[t][2]))
                if 0<mv<24: a.append(max(abs(z[t][i]-2*y[t][i]+x[t][i]) for i in(1,2)))
    return "%.2f/%.2f"%(np.percentile(a,50),np.percentile(a,99)) if a else "-"
def busiest(R,n):
    d=[int((a[3][0]!=b[3][0]).any()) for a,b in zip(R,R[1:])]; w=n//2; return 2*max(sum(d[i:i+w]) for i in range(max(1,len(d)-w)))
def last(R): return max([b[0] for a,b in zip(R,R[1:]) if a[1]!=b[1]] or [0])
if __name__=="__main__":
    A=sys.argv[1:]
    for i in range(0,len(A),4):
        nm,st,ks,secs=A[i],A[i+1],A[i+2],float(A[i+3]); o,po,_=run((1,4),st,ks,secs,None); c,pc,mc=run((2,4),st,ks,secs,CODES)
        to=[x[0] for x in o]; tc=np.array([x[0] for x in c]); Pc=np.array([x[1] for x in c]); Po=np.array([x[1] for x in o])
        best=min((max(np.abs(Pc[np.clip(np.searchsorted(tc,np.array(to)+d),0,len(tc)-1)]-Po).max(1)),abs(d),d) for d in np.arange(-10,11)/120)
        end=lambda R:tuple(round(float(x),2) for x in np.array(R[-1][1][:3])-np.array(R[0][1][:3]))
        print(nm,"| moves",end(o),end(c),"| last move %.2f %.2f s"%(last(o),last(c)),"| highest hop %.2f %.2f"%(np.abs(Po[:,3:]).max(),np.abs(Pc[:,3:]).max()),"| worst gap %.3f tiles at %+d ms"%(best[0],1000*best[2]),"| pictures/s",busiest(o,60),busiest(c,120),"| uneven px (120: each, orig: each step)",uneven(po,2),uneven(pc),"| at 120 %d%%"%(100*np.mean([x[2]==2 for x in c])),"| in event %.0f%%"%(100*np.mean([x[4] for x in c])),flush=True)
        n=8; sheet([R[int(j)][3] for R in (o,c) for j in np.linspace(0,len(R)-1,n)],"o/go_%s.png"%nm,n)
