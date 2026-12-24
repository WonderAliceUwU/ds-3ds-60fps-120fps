src=open("sra/men.py").read(); import sys; sys.argv=["x","-","480","boot"]; exec(src[:src.index("o,io,no=run(None)")])
def orig(a):
    global SM; f=SM; 
    def SM(st,rf,_,c): return f(st,1,a,None)
    r=run(None); SM=f; return r[0]
A,B,C1=orig(1),orig(2),orig(4); P=run(CO)[0]
rg=range(300,476); d=lambda x,y:[i for i in rg if i in x and i in y and (x[i]!=y[i]).any()]
print("orig x1/x2",len(d(A,B)),"x2/x4",len(d(B,C1)),"x1/x4",len(d(A,C1)),"| codes x4 vs orig x2",len(d(P,B)),"vs x4",len(d(P,C1)),"vs x1",len(d(P,A)))
# same pictures only shifted?
u=[i for i in d(P,B)]; print(u); print("same as a neighbour of the original:",[next((k_ for k_ in range(-12,13) if i+k_ in B and (P[i]==B[i+k_]).all()),None) for i in u])
