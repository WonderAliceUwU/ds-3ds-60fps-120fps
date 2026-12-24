import sys; src=open("mk.py").read().split("sm=lambda")[0]; sys.argv=["x","lvKelpForest","31","118"]; exec(src)
LB={l.split()[1]:int(l.split()[0],16)-0x2000000 for l in open('o/labels')}; BZ=(LB['OUT']-LB['B'])//2
m=M(2,4,st,C); P=[]; A=[]
for s,pp,ro in run(m,K,1):
    if 108<=s<=114:
        A+=pp; c=int(ro[D+16]); b=ro[LB['B']+c*BZ:][:16+52*3]
        print(s,"n",b[:16].view('<u4').tolist(),"cam",b[20:16+52].view('<i4').tolist())
x=[a[0] for a in A]
from PIL import Image
i=12; g=lambda a:np.stack([a>>16&255,a>>8&255,a&255],-1).astype(int)
for i in range(1,len(x)-1): print(i,[int((np.abs(g(x[i])-g(x[i+1])).max(2)>12).sum())])
j=max(range(1,len(x)-1),key=lambda i:min((x[i]!=x[i-1]).sum(),(x[i]!=x[i+1]).sum())); print("odd",j)
o=np.concatenate([g(x[j-1]),g(x[j]),g(x[j+1]),np.minimum(255,np.abs(g(x[j])-g(x[j+1]))*4)],1); Image.fromarray(o.astype("u1")).resize((2048,384),0).save("o/vb.png")
