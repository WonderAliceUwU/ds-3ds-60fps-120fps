# scenes outside the stages: keys by step number; per 60 steps: rate, new pictures, real pictures equal to the original's. men.py state|- steps script
exec(open("sra/st.py").read()); import random
CO="<repo>/games/sonicrushadv120/codes.txt"
CNT=0x213d1bc; D=0x23b2000
st,N,sc=sys.argv[1],int(sys.argv[2]),sys.argv[3]; st=None if st=="-" else st
def inp(n):
    if sc.startswith("r"): 
        q=random.Random(int(sc[1:])*1000+n//24); kk=q.choice(["A","B","UP","DOWN","LEFT","RIGHT","START","T","T"]); on=n%24<5
        return (0,(q.randrange(10,246),q.randrange(10,182))) if on and kk=="T" else (kk if on and kk!="T" else 0,None)
    seq=["START","A","A","T","A"]; kk=seq[(n//48)%5]; on=n%48<9
    return (kk if on and kk!="T" else 0,(128,96) if on and kk=="T" else None)
def run(c):
    m=SM(st,0 if c else 1,4 if c else 2,c); c0=m.r(CNT); pic={}; info={}; last=None; n=0; q=None; new={}; fr=0
    while n<N and fr<N*3:
        a,b=inp(n); m.f(a,touch=b); fr+=1; s=m.scr(); n=(m.r(CNT)-c0)&0xffffffff
        w=n//60; new.setdefault(w,[0,0,0]); new[w][0]+=1; new[w][1]+=q is not None and bool((s!=q).any()); new[w][2]+=m.now==2; q=s
        rec=c and m.r(D+8) and m.r(D+4)==2; atreal=rec and m.r(0x27ffc3c)==m.r(D+0x20)-1
        if last is not None: pic.setdefault(last,s); last=None
        if atreal: pic[n]=s
        elif not rec: last=n
        if atreal or not rec: info[n]=(m.r(0x213d1a0),m.r(0x213d1b8),hex(m.r(0x2152960)),m.r(0x4000000)&7,m.rh(0x4000304)>>2&3)
    return pic,info,new
o,io,no=run(None); p,ip,np_=run(CO)
for w in sorted(np_):
    ks=[i for i in range(w*60+1,w*60+60) if i in o and i in p]; eq=sum((o[i]==p[i]).all() for i in ks); a,b,c=np_[w]
    bad=[(i,int((o[i]!=p[i]).sum())) for i in ks if (o[i]!=p[i]).any()][:3]
    print("%4d"%(w*60),"frames %3d new %3d at120 %3d | original new %2d | equal %d/%d"%(a,b,c,no.get(w,[0,0])[1],eq,len(ks)),io.get(w*60+30),bad)
