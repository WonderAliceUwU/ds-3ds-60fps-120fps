from rooms import *
import collections
VT=[0x2133368,0x21338c4,0x21340e8,0x21338e4,0x2133c18,0x2134128]
def mk(q):
    st,T=q; m=M(1,4,st); P=m.r(0x02145C5C); g=P+0x18; g0=m.r(g); o=[]; nx=0
    for n in range(9000):
        t=m.r(g)-g0; m.w(P+0x84,0x7000)
        if nx<len(T) and t>=T[nx]: m.save(f'mu_{st}_{T[nx]}'); o.append(f'mu_{st}_{T[nx]}'); nx+=1
        if nx==len(T): break
        m.f(0)
    return o
def go(q):
    st,v=q; F={'o':1,'60':2,'120':4}[v]; m=M(0 if F==4 else 1,4,st,None if F==1 else R+('wos/codes.txt' if F==2 else 'wos120/codes.txt')); P=m.r(0x02145C5C); g=P+0x18; g0=m.r(g); hp=P+0x84; m.w(hp,0x7000); hits=0; dmg=0; C=collections.Counter(); S_={}
    w=m.ram.view('<u4'); t=0
    while t<200:
        for _ in range(60):
            b=m.r(g); m.f(0); x=s32(m.r(hp))
            if x!=0x7000: hits+=1; dmg+=x-0x7000; m.w(hp,0x7000)
            if m.r(g)!=b: break
        else: break
        t=(m.r(g)-g0)/F; z=w[0x200000//4:0x300000//4]
        for vt in VT:
            for j in np.nonzero(z==vt)[0]:
                s=m.r(0x2200000+4*int(j)+0x14)
                if S_.get(int(j))!=s: S_[int(j)]=s; C[(hex(vt)[-4:],s)]+=1
    return st.rsplit('_',1)[0],v,t,hits,dmg,C
if __name__=='__main__':
    B=sys.argv[1].split(','); T=list(range(20,420,40)); A={}
    with Pool(9,maxtasksperchild=1) as p:
        sts=sum(p.map(mk,[(b,T) for b in B]),[])
        for st,v,t,h,d,C in p.imap_unordered(go,[(s,v) for s in sts for v in('o','60','120')]):
            e=A.setdefault((st,v),[0,0,0,0,collections.Counter()]); e[0]+=1; e[1]+=t; e[2]+=h; e[3]+=d; e[4]+=C
    for b in B: print(b,*[f"| {v} n{A['mu_'+b,v][0]} hits/400 {400*A['mu_'+b,v][2]/A['mu_'+b,v][1]:.2f} dmg {400*A['mu_'+b,v][3]/A['mu_'+b,v][1]:.0f}" for v in('o','60','120')])
    X={v:sum((A['mu_'+b,v][4] for b in B),collections.Counter()) for v in('o','60','120')}; Y={v:[sum(A['mu_'+b,v][i] for b in B) for i in(1,2,3)] for v in X}
    print('all',{v:(round(400*y[1]/y[0],2),round(400*y[2]/y[0])) for v,y in Y.items()})
    for s in sorted(set().union(*X.values())): print(*s,[X[v][s] for v in('o','60','120')],end='; ')
    print()
