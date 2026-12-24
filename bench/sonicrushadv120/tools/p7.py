exec(open("sra/p4.py").read().split('if __name__=="__main__"')[0])
import hashlib
st,seed,N=sys.argv[1],3,int(sys.argv[2]); m=SM(st,0,4,GD+"codes.txt"); r=random.Random(seed); h=None
for i in range(N):
    if i%40==0: key=rk(r,0)
    m.f(key)
    if i<N-6: continue
    half=m.r(0x27ffc3c)==m.r(D+4*FI('SV'))-1
    a=parse(m,m.r(D+4*FI('CUR'))); b=parse(m,m.r(D+4*FI('PREV')))
    out=[]
    for n,(ky,q) in enumerate(a):
        z=[y for x,y in b if x==ky]; z=z[0] if z else []
        dl=[(x[1][0],x[1][1]) for x in q if x[0]==0xFE]
        out.append((hex(ky),"cmds",len(q),"params changed",sum(x!=y for x,y in zip(q,z)),"mats",sum(NP[x[0]]>=9 for x in q),"lists",len(dl),"list words",sum(l for _,l in dl),"hash",hashlib.md5(b"".join(m.ram[p-0x2000000:p-0x2000000+4*l].tobytes() for p,l in dl if p<0x2400000)).hexdigest()[:6],"ram?",sum(p>=0x2400000 for p,l in dl)))
    print(i,"HALF" if half else "real",*out,sep="\n   ")
