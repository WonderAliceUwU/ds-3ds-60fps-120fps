# follow STREAM_HALF by hand: marks, where the commands stop being the same, matrices that turn too much
exec(open("sra/exact.py").read().split('if __name__')[0])
import ctypes
NP=[0]*256
for a,n in {0x10:1,0x12:1,0x13:1,0x14:1,0x16:16,0x17:12,0x18:16,0x19:12,0x1a:9,0x1b:3,0x1c:3,0x20:1,0x21:1,0x22:1,0x23:2,0x24:1,0x25:1,0x26:1,0x27:1,0x28:1,0x29:1,0x2a:1,0x2b:1,0x30:1,0x31:1,0x32:1,0x33:1,0x34:32,0x40:1,0x50:1,0x60:1,0x70:3,0x71:2,0x72:1}.items(): NP[a]=n
def parse(m,s):
    R=m.ram.view("<u4"); o=(s-0x2000000)//4; W=int(R[o]); nm=int(R[o+1]); mk=[(int(R[o+4+2*i]),int(R[o+5+2*i])) for i in range(nm)]
    w=[int(x) for x in R[o+0x500:o+0x500+W]]; out=[]
    for i,(ky,p) in enumerate(mk):
        e=mk[i+1][1] if i+1<nm else W; q=[]
        while p<e:
            c=w[p]; p+=1
            if c==0xFE: q.append((c,(w[p],w[p+1]))); p+=2; continue
            for j in range(4):
                b=c>>8*j&255
                if not b: break
                q.append((b,tuple(w[p:p+NP[b]]))); p+=NP[b]
        out.append((ky,q))
    return out
def ax(v,r): v=[s32(x) for x in v]; n=4 if r==16 else 3; return [v[i*n:i*n+3] for i in range(3)]
def rep(st,seed,lo,hi,verbose=1):
    m=SM(st,2,4,GD+"codes.txt"); r=random.Random(seed); C_=collections.Counter()
    for i in range(hi):
        if i%40==0: key=rk(r,0)
        m.f(key)
        if i<lo or m.r(0x27ffc3c)!=m.r(D+4*FI('SV'))-1: continue
        a,b=parse(m,m.r(D+4*FI('CUR'))),parse(m,m.r(D+4*FI('PREV')))
        ka,kb=[x[0] for x in a],[x[0] for x in b]; line=[]
        for n,(ky,q) in enumerate(a):
            if ka.count(ky)!=kb.count(ky): line.append((hex(ky),len(q),"count",ka.count(ky),kb.count(ky))); C_["count"]+=1; continue
            z=[y for x,y in b if x==ky][ka[:n].count(ky)]; j=0
            while j<min(len(q),len(z)) and q[j][0]==z[j][0]: j+=1
            t=[]
            for u in range(j):
                if NP[q[u][0]] in(9,12,16) and q[u][0]<0x20:
                    if any(max(sum(e*e for e in x),sum(e*e for e in y))>2*sum(e*f for e,f in zip(x,y)) for x,y in zip(ax(q[u][1],len(q[u][1])),ax(z[u][1],len(z[u][1])))): t.append((u,hex(q[u][0])))
            if j<len(q): C_["cmd"]+=1
            C_["turn"]+=bool(t); C_["ok"]+=j==len(q) and not t
            line.append((hex(ky),len(q),"differ at",j,[(hex(x[0]),[hex(e) for e in x[1][:4]]) for x in q[j:j+1]],[(hex(x[0]),[hex(e) for e in x[1][:4]]) for x in z[j:j+1]],"turned",t[:6],len(t)))
        if verbose: print(i,*line,sep="\n    ")
    return C_
if __name__=="__main__": print(rep(sys.argv[1],3,int(sys.argv[2]),int(sys.argv[3])))
