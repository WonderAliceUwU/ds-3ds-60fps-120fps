import sys; sys.argv=[sys.argv[0]]+sys.argv[1:]
src=open('out/al.py').read().split("js=[")[0]; exec(src)
js=[('o',None,'1'),('o2',None,'2'),('o4',None,'4'),('d4','out/d.txt','4'),('old','out/old.txt','4'),('new','out/new.txt','4'),('new2','out/new.txt','2')]
with T(4) as p: R=list(p.map(g,js))
for (t,_,_),r in list(zip(js,R))[1:]:
    print(N,f'{t:7s}',[min(int((R[0][a]!=r[b]).sum()) for a in (d,d+1,d+2) if a in R[0] for b in (d,d+1,d+2) if b in r) for d in dumps])
r=R[5]
for d in (100,140,180,200,220):
    a,b=min(((a,b) for a in (d,d+1,d+2) for b in (d,d+1,d+2)),key=lambda q:(R[0][q[0]]!=r[q[1]]).sum()); i=np.nonzero(R[0][a]!=r[b])[0]
    print(d,a,b,[f"{0x2160000+4*k:X}:{R[0][a][k]:X}/{r[b][k]:X}" for k in i[:22]])
