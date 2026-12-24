"""long.py state seed secs: random keys at 120, looks for hangs, for a rate stuck at 60 and for anything written over the free memory"""
from lk import *; import random
st,seed,secs=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); r=random.Random(seed); m=M(2,4,st,S+"/c.txt"); lab={l.split()[1]:int(l.split()[0],16) for l in open("labels")}
D,T=lab["D"],lab["T"]; key=""; xy=None; until=0; last=None; same=0; worst=0; n60=0; n=0; code=m.ram[0x3D8000:0x3DA000].copy() if 0 else None; h0=0; stall=0; ims=[]
while m.t<secs:
    if m.t>=until:
        key=r.choice(["A","A","B","B","UP","DOWN","LEFT","RIGHT","X","","LEFT+B","RIGHT+B","UP+B","DOWN+B","T","T","T"]); xy=(r.randrange(4,252),r.randrange(4,188)) if key=="T" else None; key="" if key=="T" else key; until=m.t+r.choice([.1,.1,.3,.8])
    m.f(key,xy); n+=1; n60+=m.now==1
    if n==5: code=m.ram[0x3D8000:lab["CODEEND"]&0x3FFFFF].copy()
    if n%30==0:
        s=m.scr(); same=0 if last is None or (s!=last).any() else same+30; last=s; worst=max(worst,same)
        if n%(int(secs*120)//16//30*30)==0: ims.append(s)
print(st,seed,"%.0f s"%m.t,"longest still picture %.1f s"%(worst/120),"refreshes at 60: %.1f%%"%(100*n60/n),"shown",m.r(D+44),"late",m.r(D+48),"code intact",bool((code==m.ram[0x3D8000:lab["CODEEND"]&0x3FFFFF]).all()),flush=True)
sheet(ims,f"o/long_{st}{seed}.png",8)
