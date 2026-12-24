# real pictures against the original's, and RAM after each step. python t2.py state seed steps
exec(open("sra/st.py").read())
import random,collections
CO=os.environ.get("CODES","<repo>/games/sonicrushadv120/codes.txt")
CNT=0x213d1bc; N=int(os.environ.get("N","300")); SEED=int(os.environ.get("SEED","1"))
def keys(seed):
    R=random.Random(seed); o=[]; 
    while len(o)<N+60:
        o+=[R.choice(["RIGHT","RIGHT","RIGHT","RIGHT+A","RIGHT+B","LEFT","RIGHT+R","RIGHT+X","DOWN","UP","A",0])]*R.randint(4,40)
    return o
DT=0x23B2000
def run(st,codes,a9=4,halves=None):
    """per step number: RAM when it is over (at its VBlank) and its picture; halves gets the pictures in between"""
    m=SM(st,refresh=0 if codes else 1,arm9=a9,codes=codes); K=keys(SEED); pic={}; ram={}; c0=m.r(CNT); last=None; n=0
    while n<N:
        m.f(K[n]); s=m.scr(); n=m.r(CNT)-c0; VB=m.r(0x27ffc3c)
        rec=codes and m.r(DT+8)
        if last is not None: pic[last]=s; last=None
        elif halves is not None: halves[n]=s
        if not rec or VB==m.r(DT+0x20)-1: ram[n]=m.ram.copy(); last=n
    if codes and halves is not None: a=dict(pic); b=dict(halves); pic=b; halves.clear(); halves.update(a)
    return pic,ram
if __name__=="__main__":
    for st in sys.argv[1:]:
        h={}
        o,ro=run(st,None,int(os.environ.get("A0","4"))); p,rp=run(st,CO,int(os.environ.get("A9","4")),h)
        ks=sorted(set(o)&set(p)); dif={i:int((o[i]!=p[i]).sum()) for i in ks}; dif={i:v for i,v in dif.items() if i>2}; bad=[i for i in dif if dif[i]]
        L_=collections.Counter(); first={}
        LOG=[(0x2133ac8,0x2133c40),(0x2139454,0x2139640),(0x2134474,0x2139400),(0x2190000,0x23a9000)]
        for i in ks[::3]:
            if i not in ro or i not in rp: continue
            for g in np.flatnonzero((ro[i].view("<u4")!=rp[i].view("<u4")))*4+0x2000000:
                g=int(g)
                if 0x23a9000<=g<0x23e0000 or i<0: continue
                b_=g&~0x3f; L_[b_]+=1; first.setdefault(b_,i)
        print(st,"steps",len(ks),"of",N,"halves",len(h),"real pictures different",len(bad),"max px",max(dif.values()),bad[:8],"| RAM outside 0213D-0214E:",sum(not 0x213d000<=a<0x214f000 and a>0x2112000 for a in L_),"blocks",len(L_),[(hex(a),v,first[a]) for a,v in sorted(L_.items()) if not 0x213d000<=a<0x214f000 and a>=int(os.environ.get("LO","2112000"),16)][:int(os.environ.get("TOP","60"))],flush=True)
