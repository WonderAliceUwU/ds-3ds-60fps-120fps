import sys;sys.path.insert(0,'out')
import ramcmp as r,subprocess,os
st,K,secs,W=sys.argv[1:5]; n=int(sys.argv[5]) if len(sys.argv)>5 else 14
for v,a in (('o','1'),('x','4')):
    c=[r.HOST,r.R+"/roms/Ultimate Spiderman.nds","--secs",secs,"--gkeys",K,"--out",r.R+"/out/usm/ww","--save",r.R+"/out/usm/w.sav","--state-in",f"{r.R}/out/usm/{st}.mln","--watch",W+",213CF4C"]
    if v=='x':c+=["--codes",r.R+'/out/c.txt']
    t=subprocess.run(c,env=dict(os.environ,REFRESH='1' if v=='o' else '0',ARM9X=a,REP=secs),capture_output=True,text=True).stdout
    g0=None;g=0;last={};out={}
    ev=[l.split() for l in t.splitlines() if l.startswith('W ')]
    i=0
    while i<len(ev):
        T=ev[i][1];grp=[]
        while i<len(ev) and ev[i][1]==T: grp.append(ev[i]);i+=1
        for e in grp:
            if e[2].endswith('213CF4C'):
                g=int(e[3]); g0=g if g0 is None else g0
        for e in grp:
            if not e[2].endswith('213CF4C') and last.get(e[2])!=e[3]: last[e[2]]=e[3]; out.setdefault(e[2],[]).append((g-g0,hex(int(e[3])&0xffffffff)))
    print(v); [print('  ',k,len(q),q[:n]) for k,q in out.items()]
