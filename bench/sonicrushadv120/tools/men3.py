src=open("sra/men.py").read(); import sys; st,N_,sd=sys.argv[1:4]
sys.argv=["x",st,N_,"r"+sd]; exec(src[:src.index("o,io,no=run(None)")]); f=SM; O={}
for a in(1,2,4):
    def SM(st,rf,_,c,a=a): return f(st,1,a,None)
    O[a]=run(None)[0]
for a in(1,2,4):
    def SM(st,rf,_,c,a=a): return f(st,0,a,CO)
    O["c%d"%a]=run(CO)[0]
SM=f
def cmp(x,y):
    ks=[i for i in O[x] if i in O[y] and i>2]; b=[i for i in ks if (O[x][i]!=O[y][i]).any()]
    return "%s-%s: %d%s"%(x,y,len(b),b[:2])
print(st,"seed",sd,"|",*[cmp(x,y) for x,y in((1,2),(2,4),(1,4),("c1",1),("c2",2),("c4",4),("c1","c2"),("c2","c4"))],sep="  ",flush=True)
