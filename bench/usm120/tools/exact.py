"""exact.py SCENE... : heap at the same instant (before the buttons of step N+1 are read), original x1 against new x4 x2 x1"""
import sys
from lat import *; sys.path.insert(0,'tools')
from asm import assemble
NS=[int(x) for x in os.environ.get('NS','25,60,95,130,165,200').split(',')]
def freeze(n,base,tag):
    w=assemble(0x020A2F80,f"ldr r1,=0x0213CF4C;ldr r1,[r1];ldr r2,={n+G0};cmp r1,r2;ldrlo r12,=0x02026DA8;bxlo r12;mrs r1,cpsr;orr r1,r1,#0x80;msr cpsr_c,r1;1: b 1b;.ltorg")
    t=open(base).read() if base else ''
    t+="\n"+"\n".join(f"{a:08X} {v:08X}" for a,v in w)+f"\n02000D2C {assemble(0x02000D2C,'bl 0x020A2F80')[0][1]:08X}\n"
    p=f"{h.OUT}/fz_{tag}.txt"; open(p,'w').write(t); return p
def one(j):
    N,n,base,a,ref=j; st,secs,keys,*_=h.SCENES[N]; tag=f"ex{os.getpid()}{N}{n}{a}{ref}"; c=freeze(n,base,tag); T=n/60+.6
    env=dict(os.environ,REFRESH=ref,ARM9X=a,REP='99')
    h.subprocess.run([h.HOST,h.ROM,'--secs',str(T+.1),'--out',f"{h.OUT}/{tag}",'--state-in',h.state(st),'--gkeys',keys,'--codes',c,'--dump',str(T)],env=env,capture_output=True)
    f=h.glob.glob(f"{h.OUT}/{tag}_*.ram")[0]; r=np.fromfile(f,'<u4')[:0x100000]; os.remove(f); os.remove(c); return r
import glob; h.glob=glob
S0={}
def g0(st):
    t=h.subprocess.run([h.HOST,h.ROM,'--secs','0.05','--state-in',h.state(st),'--watch','0213CF4C'],env=dict(os.environ,REFRESH='1',ARM9X='1'),capture_output=True,text=True).stdout
    return int([l for l in t.splitlines() if l.startswith('W ')][0].split()[3])
V=[('new x4',os.environ.get('NEW','out/new.txt'),'4','0'),('new x2',os.environ.get('NEW','out/new.txt'),'2','0'),('new x1',os.environ.get('NEW','out/new.txt'),'1','0'),('orig x4',None,'4','1')]
if __name__=='__main__':
    for N in sys.argv[1:]:
        G0=g0(h.SCENES[N][0])
        js=[(N,n,None,'1','1') for n in NS]+[(N,n,b,a,r) for _,b,a,r in V for n in NS]
        with T(2) as p: R=list(p.map(one,js))
        k=len(NS); a,b=0x160000//4,0x3C0000//4
        for i,(name,*_) in enumerate(V,1):
            c=[]; 
            for q in range(k):
                d=np.nonzero(R[q][a:b]!=R[i*k+q][a:b])[0]; c.append(len(d))
                if len(d) and 'S' in os.environ: print(NS[q],[f"{0x2160000+4*x:X}:{R[q][a+x]:X}/{R[i*k+q][a+x]:X}" for x in d[:14]])
            print(f"{N:6s} {name:8s} steps {NS} words that differ {c}",flush=True)
