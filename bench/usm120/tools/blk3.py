import sys; sys.path.insert(0,'out'); import numpy as np
from trk import *; from concurrent.futures import ThreadPoolExecutor as T
def mot(a,b,y,x,B=24,R=13):
    p=a[y:y+B,x:x+B]; S=np.full((2*R+1,2*R+1),99.)
    for dy in range(-R,R+1):
        for dx in range(-R,R+1):
            if y+dy<0 or x+dx<0: continue
            q=b[y+dy:y+dy+B,x+dx:x+dx+B]
            if q.shape==p.shape: S[dy+R,dx+R]=np.abs(p-q).mean()
    i=np.unravel_index(S.argmin(),S.shape); s=S[i]; T2=S.copy(); T2[max(0,i[0]-2):i[0]+3,max(0,i[1]-2):i[1]+3]=99
    return s,i[0]-R,i[1]-R,T2.min()
def go(a):
    st,sd,t=a; I=[x.astype(np.int16) for x in shots(f'b2{st}{sd}',st,('0:10:9,1.2:2:.3,1.8:2:.5,2.6:2:.3','0:20:9,1.3:2:.4,2.4:2:.6','0:40:9,1.6:2:.3,2.2:2:.4,2.9:50:3')[sd],t,48)]
    bad=n=0; ex=[]
    for i in range(0,45,5):
        A,H,C=I[i],I[i+1],I[i+2]
        if (H==A).all() and (H==C).all(): continue
        for y in range(16,160,32):
            for x in range(16,220,32):
                if A[y:y+24,x:x+24].std()<15: continue
                m=mot(A,C,y,x)
                if m[0]>7 or m[3]<1.5*m[0]+4 or not 3<=max(abs(m[1]),abs(m[2]))<12: continue
                q=mot(A,H,y,x)
                if q[0]>9 or q[3]<1.3*q[0]+3: continue
                n+=1; e=max(abs(2*q[1]-m[1]),abs(2*q[2]-m[2]))
                if e>2: bad+=1; ex.append((i,y,x,tuple(map(int,m[1:3])),tuple(map(int,q[1:3]))))
    return a,bad,n,ex[:5]
L=[(s,sd,t) for s in('suburb','park','chinatown','football') for sd in (0,1,2) for t in (1.2,2.2,3.2)]
with T(4) as p:
    for r in p.map(go,L): print(r)
