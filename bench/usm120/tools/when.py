"""which step the spawn happens at (watch 2119910) with different start VBlank counts / configs"""
import sys;sys.path.insert(0,'out')
import ramcmp as r,subprocess,os
K="18:10:900,48:1:6,69:1:6,90:1:6"
for v,a,rf in (('o','1','1'),('o','4','1'),('o','4','2')):
    c=[r.HOST,r.R+"/roms/Ultimate Spiderman.nds","--secs","5","--gkeys",K,"--out",r.R+"/out/usm/ww","--save",r.R+"/out/usm/w.sav","--state-in",f"{r.R}/out/usm/L2.mln","--watch","2119910,213CF4C,2145C24"]
    t=subprocess.run(c,env=dict(os.environ,REFRESH=rf,ARM9X=a,REP="5"),capture_output=True,text=True).stdout
    d={};g0=None
    for l in t.splitlines():
        if l.startswith('W '):
            p=l.split()
            d[p[2]]=int(p[3])
            if p[2]=='0213CF4C' and g0 is None: g0=d[p[2]]
            if p[2]=='02119910' and d[p[2]]!=1: print(v,a,rf,p[1],d['0213CF4C']-g0,hex(d['02145C24']));break
