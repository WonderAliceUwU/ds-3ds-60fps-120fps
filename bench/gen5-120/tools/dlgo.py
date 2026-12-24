# talk to somebody / read a sign: from each state press A in place after facing 4 ways; report where text moves; compare with the original
from ab import *
c=S+"/%s_old.txt"%G
st,q=sys.argv[1],sys.argv[2]; p=S+"/../%s120/%s.mln"%(G,st)
seq=[]
for w in q.split():
    k_,n=w.split(":"); seq.append((0 if k_=="-" else k_,None,int(n)))
_,a=run(p,seq,4,None,1,0); m,b=run(p,seq,4,c,2,0)
for s in(0,1):
    A=[z[s].tobytes() for z in a]; B=[z[s].tobytes() for z in b]; sb=set(B)
    print(st,s,"missing",sum(x not in sb for x in A),"/",len(A),"changes",sum(x!=y for x,y in zip(A,A[1:])),"->",sum(x!=y for x,y in zip(B,B[1:])))
sheet(b[::max(1,len(b)//15)],"see_%s.png"%G,16)
