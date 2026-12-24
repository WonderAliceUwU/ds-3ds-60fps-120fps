from pix import *
from PIL import Image
def g(j):
    v,n=j; f=S+f"te{n}.raw"; host(v,1.9,"--state-in",S+"m_class.mln","--keysfile",S+"touch.keys","--clip","0.98:1.16,1.60:1.85","--clipout",f); a=np.fromfile(f,D); os.remove(f); return a["t"],a["p"][:,:192]
Q=each(g,[("original",0),("120",1),("original x1",2),("120 x2",3)],4); im=lambda p:np.stack([p>>16&255,p>>8&255,p&255],-1).astype("u1")
A=Q[0]
for n,q in zip(("120","original x1","120 x2"),Q[1:]):
    r=[]
    for t,x in zip(*A):
        d=[int((x!=y).sum()) for y in q[1]]; k=int(np.argmin(d)); r.append((round(t,3),round(q[0][k]-t,3),d[k]))
    print(n,r)
i=next(i for i,t in enumerate(A[0]) if t>1.06); j=[int(np.argmin(abs(Q[1][0]-t))) for t in A[0][i-2:i+4]]
j2=[i+12,i+13,i+14]
Image.fromarray(np.vstack([np.hstack([im(A[1][k]) for k in range(i-2,i+4)]),np.hstack([im(Q[1][1][k]) for k in j]),np.hstack([im(Q[1][1][k+1]) for k in j])])).save(S+"te.png")
