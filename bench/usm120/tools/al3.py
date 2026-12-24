import sys
src=open('out/al.py').read().split("js=[")[0]; exec(src)
js=[('o4',None,'4'),('new','out/new.txt','4'),('new2','out/new.txt','2'),('new1','out/new.txt','1')]
with T(2) as p: R=list(p.map(g,js))
for (t,_,_),r in list(zip(js,R))[1:]:
    print(N,f'{t:5s}',[min([int((R[0][a]!=r[b]).sum()) for a in (d,d+1,d+2) if a in R[0] for b in (d,d+1,d+2) if b in r] or [-1]) for d in dumps],flush=True)
