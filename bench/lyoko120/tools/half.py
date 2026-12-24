"""half.py "state:script" ...: does every original picture appear at 120 (in order), and what is odd in the ones half way:
flash = pixels where both neighbours agree and the middle does not. Prints the worst and saves them in o/half_<state>.png"""
from same import *
def go2(a):
    s,_,sc=a.partition(":"); m,o,_=run(1,4,s,sc,None,0); m2,p,_=run(2,4,s,sc,C_,0)
    j=0;miss=[]
    last=0
    for i in range(6,len(o)-4):
        ok=[j for j in range(max(last,2*i-8),min(len(p),2*i+8)) if (o[i]==p[j]).all()]
        if ok: last=ok[0]
        else: miss.append(i)
    P=np.array(p); same=(P[2:]==P[:-2])&(P[1:-1]!=P[:-2]); f=same.sum((2,3)); mv=(P[2:]!=P[:-2]).sum((2,3))
    nw=(P[1:]!=P[:-1]).any((2,3)).sum(0)
    w=[np.argsort(-f[:,q])[:6].tolist() for q in(0,1)]
    print(s,sc,'\n   steps',len(o),'original pictures missing',len(miss),miss[:10],'new pictures',nw,'of',len(P)-1,'\n   flash worst up',[(k_+1,int(f[k_,0]),int(mv[k_,0])) for k_ in w[0]],'low',[(k_+1,int(f[k_,1]),int(mv[k_,1])) for k_ in w[1]])
    sh=[]
    for q in(0,1):
        for k_ in w[q][:2]: sh+=[p[k_],p[k_+1],p[k_+2]]
    sheet(sh,f'o/half_{s}.png',6)
if __name__=="__main__":
    for a in sys.argv[1:]: go2(a)
