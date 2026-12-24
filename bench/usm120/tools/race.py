import sys;sys.path.insert(0,'out')
import ramcmp as r,subprocess,os
from concurrent.futures import ThreadPoolExecutor as T
K="18:10:900,48:1:6,69:1:6,90:1:6"
def go(j):
    v,a,secs=j
    c=[r.HOST,r.R+"/roms/Ultimate Spiderman.nds","--secs",secs,"--gkeys",K,"--out",r.R+f"/out/usm/race{v}{a}","--save",r.R+"/out/usm/w.sav","--state-in",f"{r.R}/out/usm/L2.mln","--watch","2246D84,2246D88,213CF4C"]
    if v in 'xd':c+=["--codes",r.R+('/out/d.txt' if v=='d' else '/out/c.txt')]
    t=subprocess.run(c,env=dict(os.environ,REFRESH='1' if v=='o' else '0',ARM9X=a,REP=secs),capture_output=True,text=True).stdout
    d={};n=0;hit=[];seen=set()
    for l in t.splitlines():
        if l.startswith('W '):
            p=l.split();d[p[2]]=int(p[3])
            if p[2]=='02246D84' and int(p[3])>=40000 or p[2]=='02246D88' and int(p[3])>=40000: hit.append((float(p[1]),d.get('0213CF4C'),int(p[3])))
    return v,a,secs,'steps',t.count('213CF4C'),len(hit),hit[:6]
with T(4) as p:
    for q in p.map(go,[('x','4','60'),('d','4','60'),('o','4','60')]): print(*q)
