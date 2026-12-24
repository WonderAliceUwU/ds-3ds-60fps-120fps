# diff.py STATE STEPS SEED [FROM TO]: words that differ, with values, by step; heap blocks named by size and first word
from exact import *
st,n,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); lo,hi=(int(x) for x in sys.argv[4:6]) if len(sys.argv)>5 else(0,8)
keys=script(seed,n); LIM=0x3c2000//4; ref=[]
run(st,keys,1,1,None,lambda i,m:ref.append(m.ram.view('<u4')[:LIM].copy()))
noise=np.zeros(LIM,bool)
def c4(i,m):
    if i<len(ref): noise.__ior__(m.ram.view('<u4')[:LIM]!=ref[i])
run(st,keys,1,4,None,c4)
seen=set()
def cp(i,m):
    if i>=len(ref) or not lo<=i<hi: return
    w=m.ram.view('<u4')[:LIM]; d=np.nonzero((w!=ref[i])&~noise)[0]
    out=[]
    for a in d:
        A=int(a)*4+0x2000000
        if A in seen or 0x2000e00<=A<0x2001000: continue
        seen.add(A); out.append(f"{A:x}:{ref[i][a]:x}>{w[a]:x}")
    print("step",i,len(d),"new",len(out)," ".join(out[:70]))
run(st,keys,2,4,CO,cp)
