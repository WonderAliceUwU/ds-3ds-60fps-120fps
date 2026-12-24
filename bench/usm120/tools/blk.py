import sys; sys.path.insert(0,'out'); from trk import *
from concurrent.futures import ThreadPoolExecutor as T
def mot(a,b,y,x,B=24,R=14):
    p=a[y:y+B,x:x+B]; best=None
    for dy in range(-R,R+1):
        for dx in range(-R,R+1):
            q=b[y+dy:y+dy+B,x+dx:x+dx+B]
            if q.shape!=p.shape: continue
            s=np.abs(p-q).mean()
            if best is None or s<best[0]-1e-9: best=(s,dy,dx)
    return best
def go(a):
    nm,st,k,t=a; I=shots('bk'+nm,st,k,t,60); I=[x[:192].astype(np.int16) for x in I]
    ch=[(np.abs(x-y).mean()) for x,y in zip(I,I[1:])]
    # phase: whole pictures are those where the step's counter... try both, keep the better
    out=[]
    for ph in (0,1):
        bad=n=0; ex=[]
        for i in range(ph,56,6):
            A,H,C=I[i],I[i+1],I[i+2]
            for y in range(20,150,32):
                for x in range(16,220,32):
                    if A[y:y+24,x:x+24].std()<18: continue
                    m=mot(A,C,y,x)
                    if m[0]>6 or max(abs(m[1]),abs(m[2]))<3 or max(abs(m[1]),abs(m[2]))>12: continue
                    q=mot(A,H,y,x)
                    if q[0]>8: continue
                    n+=1; e=max(abs(2*q[1]-m[1]),abs(2*q[2]-m[2]))
                    if e>2: bad+=1; ex.append((i,y,x,m[1:],q[1:]))
        out.append((bad,n,ex[:6]))
    return nm,min(ch),out
J=[('walk','suburb','0:10:4',2.0),('jump','suburb','0:10:4,1:2:.3,1.6:2:.6',1.7),('china','chinatown','0:10:4',2),('foot','football','0:20:4',1.5),('park','park','0:10:4,1.5:2:.3',1.6),('turn','suburb','0:10:1.9,1.9:20:3',2.1)]
with T(4) as p:
    for r in p.map(go,J): print(r[0],'min change',round(float(r[1]),2)); [print('   phase',i,x) for i,x in enumerate(r[2])]
