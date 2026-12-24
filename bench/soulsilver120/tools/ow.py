"""free overworld: where the player is, original / codes before / codes now"""
from lk import *
FS=lambda m:m.r(m.r(0x0211186C)+0x1C)
def pos(m):   # the player's object: FieldSystem +0x40 avatar, +0x30 object: position at +0x70
    a=m.r(FS(m)+0x40); return a
for st,ks,secs in (("grass","0.2:DOWN+B:1.2 1.6:LEFT+B:1 2.8:UP+B:1.5",5),("v1","0.1:LEFT+B:0.7 0.9:UP+B:3",4.5),("boot60","0.2:B:.1 0.6:LEFT:.5 1.3:RIGHT:1 2.5:DOWN:.9",4)):
    g=keyfn(ks); r=[]
    for tag,cf,c in (("orig",(1,4),None),("before",(2,4),S+"/old.txt"),("now",(2,4),S+"/c.txt")):
        m=M(*cf,st,c); d=n=k=0; l=None; last=0
        while m.t<secs:
            m.f(*g(m.t)); s=m.scr()[0]; k+=m.now==2; n+=1
            if l is not None and (s!=l).any(): d+=1; last=m.t
            l=s
        r.append((tag,d,"at 120: %d%%"%(100*k/n),l))
    print(st,[x[:3] for x in r],"end picture: before-orig",int((r[1][3]!=r[0][3]).sum()),"now-orig",int((r[2][3]!=r[0][3]).sum()),flush=True)
