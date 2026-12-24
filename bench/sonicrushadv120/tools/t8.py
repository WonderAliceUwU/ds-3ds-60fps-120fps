import numpy as np
o,p=np.load("sra/t6.npy",allow_pickle=True); f=lambda q:[x[1] for x in q if x[0]<0x4000440]
A,B=f(o[1]),f(p[4]); j=0; pos=[]
for i,v in enumerate(A[:127]): j=B.index(v,j)+1; pos.append(j-1)
print("A",[hex(x) for x in A[95:175]]); print("pos",pos[90:]); print("B",[hex(x) for x in B[pos[95]:pos[95]+30]])
for pat in ("0x151110","0x171012"):
    print(pat,[i for i,v in enumerate(B) if v==int(pat,16)])
k=pos[-1]; print("B after",[hex(x) for x in B[k-4:k+60]])
