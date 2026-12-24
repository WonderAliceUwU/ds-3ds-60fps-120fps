"""power.py refresh arm9 codes(0/1) name : from power on: film, title, name, first talk. Steps, pictures and new ones per second; sheet"""
from run1 import *
import collections
R,A,co,name=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; m=M(R,A,None,C_ if co else None); T=0;ims=[];p=None;exec_on(0x0202ECA4,0x020564A0);nx=0;row=[];c=[0,0,0]
def act(t):
    if t<6: return 0,None
    x=t%1.0
    if 14<t<15 and x<.08: return 0,(47,125)            # W
    if 15<t<16 and x<.08: return 0,(228,143)           # enter
    if x<.08: return ('START' if t<12 else 'A'),None
    return 0,None
while T<40:
    k_,t=act(T); m.f(k_,t); T+=1/59.83/m.now; q=m.scr(); c[0]+=1
    if p is not None: c[1]+=(q[0]!=p[0]).any(); c[2]+=(q[1]!=p[1]).any()
    p=q
    if T>=nx:
        nx+=2; ims.append(q); e=m.events(); s=e[e['pc']==0x0202ECA4]; row.append((int(T),len(s),int(sum(s['r1'])),len(e)-len(s),*map(int,c))); c=[0,0,0]
print(name,'t, steps, sum dt, draws, refreshes, new up, new low (per 2 s)'); print(row); sheet(ims,f'o/pw_{name}.png',10); m.save('p_'+name)
