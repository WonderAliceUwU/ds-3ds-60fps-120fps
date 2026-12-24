from wm import *
import random,sys,re,collections
SITES={}
for l in open("ports.txt"):
    q=l.split()
    if "streq" in l and "pc" not in l and re.search(r"-0x\d+$",l.strip()):continue
    SITES.setdefault(int(q[1],16),[]).append((q[0],q[2]))
def rk(r,boss):
    return KEY["RIGHT"]*(r.random()<.8)|KEY["LEFT"]*(r.random()<.15)|r.choice([0,KEY["B"],KEY["Y"],KEY["Y"],KEY["DOWN"],KEY["A"],KEY["R"],KEY["UP"]])
if __name__=="__main__":
  for st in sys.argv[1:]:
    m=M(state=st);r=random.Random(5);exec_off();L.wm_evclr()
    ov1=m.r(0x22C64AC) # overlay check
    exec_on(*SITES); L.wm_evclr()
    ch=[0,0];sw=0;pw=None;p=m.scr();lag0=m.lag();mx=0;key=0;c=collections.Counter()
    for i in range(1500):
        if i%20==0:key=rk(r,0)
        m.f(key); q=m.scr()
        for s in(0,1):ch[s]+=bool((q[s]!=p[s]).any())
        p=q;w=m.rh(0x4000304)>>15
        sw+=pw is not None and w!=pw;pw=w
    e=m.events();c=collections.Counter(int(x) for x in e['pc'])
    print(st,"img/s",[round(x/25,1) for x in ch],"swaps",sw,"lag",m.lag()-lag0,"sites"," ".join(f"{a:07X}:{n/1500:.1f}" for a,n in sorted(c.items()) if not 0x2004180<=a<0x20044a4 and a!=0x2000C30 and a!=0x2025348))
