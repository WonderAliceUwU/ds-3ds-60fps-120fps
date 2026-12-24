"""jump2.py level[:spawn] ... : door of the outdoor area made to lead to another level. Without arguments: names and numbers of the levels.
The door's entry: list at [023AF960]+0xC.., 0x18 bytes {from, trigger, level, spawn point (hash h*33+c), quest, silent}."""
import sys,re; av=sys.argv[1:]; sys.argv=["x","town","4","370"]; exec(open("mk.py").read().split("sm=lambda")[0])
def cs(a): 
    if not 0x2000000<=a<0x2400000: return ""
    b=m.ram[a-0x2000000:a-0x2000000+48].tobytes().split(b"\0")[0]; return b.decode() if len(b)>2 and all(32<=c<127 for c in b) else ""
m=M(1,2,"town","heap.txt"); ids={}; todo=[m.r(0x20fbd5c)]; seen=set()
while todo:
    n=todo.pop()
    if n in seen or not 0x2000000<=n<0x2400000: continue
    seen.add(n)
    for i in range(5):
        v=m.r(n+4*i)
        if i==4 and 0x2000000<=v<0x2400000:
            x=cs(m.r(v))
            if x: ids[x]=m.r(v+4)
        elif i<4 and len(seen)<400: todo.append(v)
if not av: print(ids); sys.exit()
S=[g.group().decode("utf-16le") for g in re.finditer(rb"(?:[ -~]\0){3,}",open("o/conn.bin","rb").read())][10:]
def hsh(s):
    h=0
    for c in s.encode(): h=(h*33+c)&0xffffffff
    return h
for a in av:
    lev,_,sp=a.partition(":")
    lid=ids[lev]; m=M(1,2,"town","heap.txt"); p=0x23af960; e=[x for x in range(m.r(p+12),m.r(p+16),24) if m.r(x+8)==0x23][0]
    L=m.ram
    m.w(e+8,lid); m.w(e+12,hsh(sp)); m.w(e+16,0); r="no load"; lo=[1<<30]*2; F=(0x206cee0,0x206cee4,0x206c244,0x206c248); old=[m.r(x) for x in F]
    for x,v in zip(F,(0xE3A00000,0xE12FFF1E,0xE3A00001,0xE12FFF1E)): m.w(x,v)
    for ks,t in K:
        l=m.r(0x217116C); c=0
        while m.r(0x217116C)==l and c<900: m.f(ks,t); c+=1; lo=[min(x,y) for x,y in zip(lo,(m.r(0x21847d8),m.r(0x21847dc)))]
        if c>25: r="loaded" if c<900 else "stopped"; break
    for x,v in zip(F,old): m.w(x,v)
    m.f(0,None,140); print(lev,r,"during the load: smallest biggest-block/total KB",[x//1024 for x in lo],"after",m.r(0x21847d8)//1024,m.r(0x21847dc)//1024)
