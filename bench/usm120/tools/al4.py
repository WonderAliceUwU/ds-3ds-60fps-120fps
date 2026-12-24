import sys
src=open('out/al.py').read().split("js=[")[0]; exec(src)
js=[('o4',None,'4'),('o2',None,'2'),('d4','out/d.txt','4'),('old','out/old.txt','4'),('new','out/new.txt','4')]
with T(2) as p: R=list(p.map(g,js))
P=lambda r,d:min(((a,b) for a in (d,d+1,d+2) if a in R[0] for b in (d,d+1,d+2) if b in r),key=lambda q:(R[0][q[0]]!=r[q[1]]).sum())
for (t,_,_),r in list(zip(js,R))[1:]:
    print(N,f'{t:5s}',[int((R[0][P(r,d)[0]]!=r[P(r,d)[1]]).sum()) for d in dumps],flush=True)
r=R[4]
for d in map(int,sys.argv[2].split(',')):
    a,b=P(r,d); i=np.nonzero(R[0][a]!=r[b])[0]; print(d,a,b,[f"{0x2160000+4*k:X}:{R[0][a][k]:X}/{r[b][k]:X}" for k in i[::max(1,len(i)//24)]])
