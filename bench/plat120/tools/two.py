"""two.py state keys t n: originals (top) and codes from time t, n refreshes of 60 / 2n of 120"""
from lk import *
st,keys,t,n=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]); g=keyfn(keys); A=[];B=[]
o=M(1,4,st)
while len(A)<n:
    o.f(*g(o.t)); 
    if o.t>=t: A.append(o.scr())
p=M(2,4,st,S+"/c.txt")
while len(B)<2*n:
    p.f(*g(p.t))
    if p.t>=t: B.append(p.scr())
R=[]
for i in range(n): R+=[A[i]]
E=[np.zeros_like(A[0])]*((-n)%8)
sheet(R+E+B,"o/two.png",8)
