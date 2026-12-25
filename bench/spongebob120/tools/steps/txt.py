# letters on their way: each time the text of the lower screen grows, in VBlanks of 1/60
import sys; sys.path.insert(0,"bench/spongebob120/tools/steps"); from st import *
st=sys.argv[1]
for new in (0,1):
    mm=load(st,new); last=None; T=[]; ink=[]
    for i in range(240*mm.fr):
        mm.f(0,n=1); p=mm.screens()[1]
        g=(p&255).astype(int); reg=g[100:190] if st=="dlg" else g[20:180]; h=int((reg<90).sum()) if st=="story" else hash(p[140:190,:200].tobytes())
        if h!=last: T.append(round(i/mm.fr,1)); last=h; ink.append(h if st=="story" else 0)
    d=np.diff(T); print(st,new,"changes",len(T),"gaps",list(d[:40]), ink[-1])
