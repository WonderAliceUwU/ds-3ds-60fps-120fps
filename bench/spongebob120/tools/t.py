"""t.py state "script by steps" [skip]: original (60 Hz) against patch (120 Hz), step by step: RAM, real pictures, evenness."""
import sys; from wm import *
C=os.environ.get("CODES120","repo/games/spongebob120/codes.txt"); LIM=0x17116C; D=0x3C4000
def script(sc):
    K=[]
    for it in sc.split():
        it,_,c=it.partition("*"); t=None;ks=0
        if it.startswith("t:"): t=tuple(map(int,it[2:].split(",")))
        elif it!="_": ks=k(it)
        K+= [(ks,t)]*int(c or 1)
    return K
def run(m,K,late):
    """yields (step, pictures of the step in order, ram) ; ram taken at the start of the frame in which the step ends"""
    g=lambda i:K[min(max(i,0),len(K)-1)]
    lim=lambda:int(m.ram[LIM:LIM+4].view("<u4")[0])
    l0=lim(); s=0; pics=[]; prev=l0; first=True; ram=None
    while s<len(K):
        i=s-1 if (first and late) else s
        ram=m.ram.copy(); vr=m.pal.copy()
        m.f(*g(i)); pics.append(m.scr()); l=lim(); first=False
        if l!=prev:
            yield s,pics,ram; s+=1; pics=[]; prev=l; first=True
def groups(d):
    a=np.flatnonzero(d)*4
    if not len(a): return []
    c=np.split(a,np.flatnonzero(np.diff(a)>32)+1); return [(0x2000000+int(x[0]),0x2000000+int(x[-1])+4,len(x)) for x in c]
if __name__=="__main__":
    st=sys.argv[1]; K=script(sys.argv[2]); skip=int(sys.argv[3]) if len(sys.argv)>3 else 8
    o=M(1,4,st,"heap.txt"); p=M(2,4,st,C); bad=0; ev=[]; nd=[]; acc=None; lastr=None; ims=[]; cnt=[];firstbad=None
    for (s,po,ro),(s2,pp,rp) in zip(run(o,K,0),run(p,K,1)):
        if s<skip: continue
        d=ro.view("<u4")!=rp.view("<u4"); d[0x3C0000//4:0x3E0000//4]=0
        n=int(d.sum()); nd.append(n)
        if n>400 and firstbad is None: firstbad=s; print("first big difference: step",s,groups(d)[:30])
        acc=d.astype("u4") if acc is None else acc+d
        # the real picture of the step before is shown in the first frame of this one
        a=(po[0]!=pp[0]).any(axis=(1,2)); px=int((po[0]!=pp[0]).sum())
        bad+=a.any()
        cnt.append(len(pp))
        if a.any() and len(ims)<6: ims+=[po[0],pp[0]]; print("real picture differs, step",s,px)
        seq=pp; ev.append([[int((x[q]!=y[q]).sum()) for x,y in zip(seq,seq[1:])] for q in(0,1)])
    print("steps",len(nd),"real pictures different",int(bad),"frames per step",{c:cnt.count(c) for c in set(cnt)})
    print("ram words different per step",nd[:5],nd[len(nd)//2],nd[-3:])
    print("always different:",[(hex(a),hex(b),n) for a,b,n in groups(acc>len(nd)*.5)][:40])
    print("changed px between frames of a step (top, bottom):"); 
    for e in ev[::max(1,len(ev)//10)]: print("  ",e)
    print("D",[int(x) for x in p.ram[D:D+72].view("<u4")])
    if ims: sheet(ims,"o/t.png",6)
